"""CPU simulation adapter for the post-grasp PegInsertionSide experiment.

The grasp and pre-insertion sequence is adapted from the Apache-2.0-licensed
ManiSkill 3.0.1 Panda example at a4a4f927:
https://github.com/mani-skill/ManiSkill/blob/a4a4f927/mani_skill/examples/motionplanning/panda/solutions/peg_insertion_side.py
"""

from dataclasses import dataclass

import gymnasium as gym
import numpy as np
import sapien
from mani_skill.examples.motionplanning.base_motionplanner.utils import (
    compute_grasp_info_by_obb,
    get_actor_obb,
)
from mani_skill.examples.motionplanning.panda.motionplanner import (
    PandaArmMotionPlanningSolver,
)


@dataclass(frozen=True)
class Observation:
    """TCP feedback and the peg-box force magnitude from the last PhysX substep."""

    tcp_mm: np.ndarray
    force_n: float
    success: bool
    grasped: bool


class _RecordActions(gym.Wrapper):
    def __init__(self, env, actions):
        super().__init__(env)
        self.actions = actions

    def step(self, action):
        self.actions.append(np.array(action, copy=True))
        return self.env.step(action)


class InsertionEnv:
    """All insertion methods start from the same replayable control prefix.

    Targets are absolute millimetre coordinates relative to the post-prefix
    TCP. Axes follow the estimated hole frame, with +X pointing into the hole.
    The TCP orientation is held at its measured post-prefix orientation.
    """

    def __init__(self, render: bool = False):
        self._render_enabled = render
        # The experiment applies its own control budget after the shared prefix.
        self._env = gym.make(
            "PegInsertionSide-v1",
            sim_backend="physx_cpu",
            render_backend="cpu" if render else "none",
            render_mode="rgb_array" if render else None,
            human_render_camera_configs={"shader_pack": "minimal"},
            obs_mode="none",
            control_mode="pd_joint_pos",
            reward_mode="none",
        ).unwrapped
        self.control_hz = self._env.control_freq
        self.depth_mm = 0.0
        self.sim_steps = 0
        self.preparation_failure: str | None = None
        self._seed: int | None = None
        self._prefix_actions: list[np.ndarray] = []

    def __enter__(self):
        return self

    def __exit__(self, *exc_details):
        self._env.close()

    @property
    def prefix_steps(self) -> int:
        return len(self._prefix_actions)

    def prepare(self, seed: int, offset_mm: tuple[float, float]) -> bool:
        """Plan and save the common prefix with a fixed lateral pose-estimate error."""
        dy, dz = np.asarray(offset_mm, dtype=float) / 1000.0
        if not np.isfinite([dy, dz]).all():
            raise ValueError("The lateral position error must be finite")

        self._seed = None
        self.depth_mm = 0.0
        self.sim_steps = 0
        self.preparation_failure = None
        self._prefix_actions.clear()
        env = self._env
        env.reset(seed=seed)
        estimated_goal = env.goal_pose.sp * sapien.Pose([0.0, dy, dz])
        peg_half_length = env.peg_half_sizes[0, 0].item()
        recorder = _RecordActions(env, self._prefix_actions)
        planner = PandaArmMotionPlanningSolver(
            recorder,
            vis=False,
            base_pose=env.agent.robot.pose,
            visualize_target_grasp_pose=False,
            print_env_info=False,
            joint_vel_limits=0.75,
            joint_acc_limits=0.75,
        )
        try:
            failure = self._plan_prefix(planner, estimated_goal, peg_half_length)
        finally:
            planner.close()
        if failure is not None:
            self.preparation_failure = failure
            return False

        tcp = env.agent.tcp.pose.sp
        self._origin_m = tcp.p.copy()
        self._orientation = tcp.q.copy()
        self._frame_rotation = estimated_goal.to_transformation_matrix()[:3, :3]
        self._start_state = self._start_signature()
        self.depth_mm = (peg_half_length + 0.020) * 1000.0
        self._setup_ik()
        self._seed = seed
        return True

    def _plan_prefix(self, planner, estimated_goal, peg_half_length) -> str | None:
        env = self._env
        initial_peg = env.peg.pose.sp
        approach = np.array([0.0, 0.0, -1.0])
        target_closing = env.agent.tcp.pose.to_transformation_matrix()[0, :3, 1].numpy()
        grasp = compute_grasp_info_by_obb(
            get_actor_obb(env.peg),
            approaching=approach,
            target_closing=target_closing,
            depth=0.025,
        )
        grasp_pose = env.agent.build_grasp_pose(approach, grasp["closing"], grasp["center"])
        grasp_pose = grasp_pose * sapien.Pose([-max(0.05, peg_half_length / 2 + 0.01), 0, 0])
        reach_pose = grasp_pose * sapien.Pose([0, 0, -0.05])
        if planner.move_to_pose_with_screw(reach_pose) == -1:
            return "reach_plan_failed"
        if planner.move_to_pose_with_screw(grasp_pose) == -1:
            return "grasp_plan_failed"
        planner.close_gripper()
        if not env.agent.is_grasping(env.peg).item():
            return "grasp_not_established"

        insert_pose = estimated_goal * initial_peg.inv() * grasp_pose
        approach_offset = sapien.Pose([-0.01 - peg_half_length, 0, 0])
        pre_insert_pose = insert_pose * approach_offset
        if planner.move_to_pose_with_screw(pre_insert_pose) == -1:
            return "pre_insert_plan_failed"

        for _ in range(3):
            correction = estimated_goal * approach_offset * env.peg.pose.sp.inv()
            pre_insert_pose = correction * pre_insert_pose
            if planner.move_to_pose_with_screw(pre_insert_pose) == -1:
                return "alignment_plan_failed"
        if not env.agent.is_grasping(env.peg).item():
            return "grasp_lost_during_alignment"
        if env.evaluate()["success"].item():
            return "success_during_preparation"
        return None

    def _setup_ik(self):
        agent = self._env.agent
        robot = agent.robot
        self._ik = robot.create_pinocchio_model()
        self._tcp_link_index = next(
            index for index, link in enumerate(robot.links) if link.name == agent.tcp.name
        )
        joint_names = [joint.name for joint in robot.active_joints]
        self._arm_indices = np.array([joint_names.index(name) for name in agent.arm_joint_names])
        self._arm_mask = np.zeros(len(joint_names), dtype=np.int32)
        self._arm_mask[self._arm_indices] = 1
        self._arm_limits = robot.get_qlimits()[0, self._arm_indices].numpy()
        self._world_to_base = robot.pose.sp.inv()

    def _require_prepared(self):
        if self._seed is None:
            raise RuntimeError("A successful prepare() is required before insertion")

    def _start_signature(self) -> dict[str, np.ndarray]:
        agent = self._env.agent
        return {
            "TCP pose": agent.tcp.pose.raw_pose.numpy().copy(),
            "peg state": self._env.peg.get_state().numpy().copy(),
            "fixture pose": self._env.box.pose.raw_pose.numpy().copy(),
            "joint positions": agent.robot.get_qpos().numpy().copy(),
            "joint velocities": agent.robot.get_qvel().numpy().copy(),
        }

    def restart(self):
        """Restore the prepared state through a reset and the same prefix controls."""
        self._require_prepared()
        self._env.reset(seed=self._seed)
        for action in self._prefix_actions:
            self._env.step(action)
        for name, measured in self._start_signature().items():
            np.testing.assert_allclose(
                measured,
                self._start_state[name],
                rtol=0,
                atol=2e-5,
                err_msg=f"Replaying the preparation changed {name}",
            )
        self._setup_ik()
        self.sim_steps = 0

    def observe(self) -> Observation:
        self._require_prepared()
        env = self._env
        offset_m = env.agent.tcp.pose.sp.p - self._origin_m
        force = env.scene.get_pairwise_contact_forces(env.peg, env.box).numpy()[0]
        return Observation(
            tcp_mm=self._frame_rotation.T @ offset_m * 1000.0,
            force_n=float(np.linalg.norm(force)),
            success=bool(env.evaluate()["success"].item()),
            grasped=bool(env.agent.is_grasping(env.peg).item()),
        )

    def step(self, target_mm: np.ndarray) -> Observation | None:
        """Execute one joint-position PD step after solving IK for a TCP target."""
        self._require_prepared()
        target_mm = np.asarray(target_mm, dtype=float)
        if target_mm.shape != (3,) or not np.isfinite(target_mm).all():
            raise ValueError("A TCP target must have three finite coordinates in mm")

        position_m = self._origin_m + self._frame_rotation @ (target_mm / 1000.0)
        target = self._world_to_base * sapien.Pose(position_m, self._orientation)
        qpos, solved, _ = self._ik.compute_inverse_kinematics(
            self._tcp_link_index,
            target,
            initial_qpos=self._env.agent.robot.get_qpos().numpy()[0],
            active_qmask=self._arm_mask,
            max_iterations=100,
        )
        if not solved:
            return None
        arm_qpos = qpos[self._arm_indices]
        if not np.isfinite(arm_qpos).all() or np.any(
            (arm_qpos < self._arm_limits[:, 0]) | (arm_qpos > self._arm_limits[:, 1])
        ):
            return None
        self._env.step(np.append(arm_qpos, PandaArmMotionPlanningSolver.CLOSED))
        self.sim_steps += 1
        return self.observe()

    def render_rgb(self) -> np.ndarray:
        if not self._render_enabled:
            raise RuntimeError("Create InsertionEnv with render=True to capture frames")
        return self._env.render()[0].numpy()
