"""Simulate two Panda grasps of thin objects on a desk using CPU PhysX."""

import argparse
from contextlib import nullcontext
import json
from pathlib import Path

import imageio.v2 as imageio
import numpy as np
import sapien
import torch
from mani_skill.envs.sapien_env import BaseEnv
from mani_skill.sensors.camera import CameraConfig
from mani_skill.utils.sapien_utils import look_at
from mani_skill.utils.scene_builder.table import TableSceneBuilder


TASKS = ("card_extract", "module_to_tray")
OPEN, CLOSED = 1.0, -1.0
CARD_HALF_SIZE = (0.035, 0.005, 0.036)
MODULE_HALF_SIZE = (0.031, 0.018, 0.009)
TRAY_CENTER = np.array([-0.025, 0.135, 0.017])
ACCENT = (0.04, 0.42, 0.76)
CASE = (0.15, 0.19, 0.24)


class DesktopGraspEnv(BaseEnv):
    """An upright access card or a low-profile electronics module and a distractor."""

    def __init__(self, task, *, render=False):
        self.task = task
        super().__init__(
            robot_uids="panda",
            obs_mode="none",
            control_mode="pd_joint_pos",
            reward_mode="none",
            sim_backend="physx_cpu",
            render_backend="cpu" if render else "none",
            render_mode="rgb_array" if render else None,
            human_render_camera_configs={"shader_pack": "minimal"},
        )

    @property
    def _default_human_render_camera_configs(self):
        pose = look_at(eye=[0.43, -0.52, 0.44], target=[-0.21, 0.00, 0.12])
        return CameraConfig("overview", pose, 640, 480, 0.82, 0.01, 10)

    def _load_agent(self, options):
        super()._load_agent(options, sapien.Pose([-0.615, 0, 0]))

    def _add_box(self, builder, half_size, color, *, offset=(0, 0, 0), collision=True):
        pose = sapien.Pose(offset)
        if collision:
            builder.add_box_collision(pose=pose, half_size=half_size, density=650)
        if self.render_mode is not None:
            material = sapien.render.RenderMaterial(base_color=(*color, 1.0), roughness=0.75)
            builder.add_box_visual(pose=pose, half_size=half_size, material=material)

    def _fixture(self, name, center, parts):
        builder = self.scene.create_actor_builder()
        builder.initial_pose = sapien.Pose(center)
        for half_size, color, offset in parts:
            self._add_box(builder, half_size, color, offset=offset)
        return builder.build_static(name)

    def _part(self, name, center, color, *, card):
        builder = self.scene.create_actor_builder()
        builder.initial_pose = sapien.Pose(center)
        if card:
            self._add_box(builder, CARD_HALF_SIZE, color)
            self._add_box(
                builder, (0.011, 0.0004, 0.008), (0.77, 0.69, 0.35),
                offset=(0.012, -0.0053, 0.012), collision=False,
            )
            self._add_box(
                builder, (0.035, 0.0004, 0.003), (0.86, 0.91, 0.94),
                offset=(0, -0.0053, -0.017), collision=False,
            )
        else:
            self._add_box(builder, MODULE_HALF_SIZE, color)
            for x in (-0.018, 0, 0.018):
                self._add_box(
                    builder, (0.005, 0.011, 0.0005), CASE,
                    offset=(x, 0, 0.009), collision=False,
                )
        return builder.build(name)

    def _load_scene(self, options):
        self.table_scene = TableSceneBuilder(self, robot_init_qpos_noise=0)
        self.table_scene.build()
        card = self.task == "card_extract"
        height = 0.047 if card else 0.042
        self.source = np.array([-0.085, -0.07, height])
        self.other = np.array([-0.085, 0.07, height])
        for name, center in (("target", self.source), ("distractor", self.other)):
            x, y, _ = center
            if card:
                self._fixture(f"{name}_slot", [x, y, 0], [
                    ((0.048, 0.030, 0.005), CASE, (0, 0, 0.005)),
                    ((0.039, 0.006, 0.009), CASE, (0, -0.013, 0.019)),
                    ((0.039, 0.006, 0.009), CASE, (0, 0.013, 0.019)),
                ])
            else:
                self._fixture(f"{name}_stand", [x, y, 0.016], [
                    ((0.038, 0.010, 0.016), CASE, (0, 0, 0)),
                ])
        if not card:
            self._fixture("tray", TRAY_CENTER - [0, 0, 0.017], [
                ((0.059, 0.044, 0.004), (0.09, 0.24, 0.20), (0, 0, 0.004)),
                *(((0.059, 0.004, 0.004), CASE, (0, y, 0.012)) for y in (-0.042, 0.042)),
                *(((0.004, 0.037, 0.004), CASE, (x, 0, 0.012)) for x in (-0.055, 0.055)),
            ])
        self.target = self._part("blue_part", self.source, ACCENT, card=card)
        self.distractor = self._part("orange_part", self.other, (0.83, 0.26, 0.10), card=card)

    def _initialize_episode(self, env_idx, options):
        self.table_scene.initialize(env_idx)
        self.target_start = self.source.copy()
        self.target_start[0] += self._episode_rng.uniform(-0.005, 0.005)
        self.target.set_pose(sapien.Pose(self.target_start))
        self.distractor.set_pose(sapien.Pose(self.other))

    def evaluate(self):
        grasped = self.agent.is_grasping(self.target)
        position = self.target.pose.p
        lift = position[:, 2] - self.target_start[2]
        drift = torch.linalg.vector_norm(
            self.distractor.pose.p - torch.as_tensor(self.other, dtype=position.dtype), dim=1
        )
        upright = self.target.pose.to_transformation_matrix()[:, 2, 2] > 0.95
        in_tray = (
            (torch.abs(position[:, 0] - TRAY_CENTER[0]) <= 0.018)
            & (torch.abs(position[:, 1] - TRAY_CENTER[1]) <= 0.017)
            & (torch.abs(position[:, 2] - TRAY_CENTER[2]) <= 0.004)
        )
        if self.task == "card_extract":
            complete = grasped & (lift >= 0.085)
        else:
            complete = ~grasped & in_tray & self.target.is_static()
        return {
            "success": complete & upright & (drift < 0.012),
            "grasped": grasped,
            "lift": lift,
            "distractor_drift": drift,
        }


class PandaWaypoints:
    """Use IK to follow Cartesian segments with real finger contact."""

    def __init__(self, env, video):
        self.env = env
        self.video = video
        self.steps = 0
        self.peak_lift = 0.0
        self.grasped = False
        agent = env.agent
        self.robot = agent.robot
        self.ik = self.robot.create_pinocchio_model()
        self.link = next(i for i, link in enumerate(self.robot.links) if link.name == agent.tcp.name)
        names = [joint.name for joint in self.robot.active_joints]
        self.arm = [names.index(name) for name in agent.arm_joint_names]
        self.mask = np.zeros(len(names), dtype=np.int32)
        self.mask[self.arm] = 1
        self.limits = self.robot.get_qlimits()[0, self.arm].numpy()
        self.base = self.robot.pose.sp.inv()
        self.position = agent.tcp.pose.sp.p.copy()
        self.orientation = agent.build_grasp_pose(
            np.array([0, 0, -1]), np.array([0, -1, 0]), self.position
        ).q
        self.solution = self.robot.get_qpos().numpy()[0].copy()
        if self.video is not None:
            self.video.append_data(env.render()[0].numpy())

    def _step(self, gripper):
        _, _, _, _, info = self.env.step(np.append(self.solution[self.arm], gripper))
        self.steps += 1
        self.peak_lift = max(self.peak_lift, info["lift"].item())
        self.grasped |= info["grasped"].item()
        if self.video is not None:
            self.video.append_data(self.env.render()[0].numpy())

    def hold(self, gripper, steps=10):
        for _ in range(steps):
            self._step(gripper)

    def go(self, position, gripper):
        start = self.position
        target = np.asarray(position)
        count = max(1, int(np.ceil(np.linalg.norm(target - start) / 0.006)))
        for tick in range(1, count + 1):
            point = start + (target - start) * (tick / count)
            solution, solved, _ = self.ik.compute_inverse_kinematics(
                self.link, self.base * sapien.Pose(point, self.orientation),
                initial_qpos=self.solution, active_qmask=self.mask, max_iterations=120,
            )
            joints = solution[self.arm]
            if not solved or not np.isfinite(joints).all() or np.any(
                (joints < self.limits[:, 0]) | (joints > self.limits[:, 1])
            ):
                raise RuntimeError(f"IK failed at {point.tolist()}")
            self.solution = solution
            self._step(gripper)
        self.position = target


def trial(env, seed, video_path=None):
    _, start = env.reset(seed=seed)
    if start["success"].item():
        raise RuntimeError("Task already satisfied at reset")
    writer = nullcontext()
    if video_path is not None:
        writer = imageio.get_writer(video_path, fps=env.control_freq, codec="libx264")
    with writer as video:
        arm = PandaWaypoints(env, video)
        pick = env.target_start.copy()
        pick[2] += 0.017 if env.task == "card_extract" else 0.001
        above_pick = pick + [0, 0, 0.13]
        arm.go(above_pick, OPEN)
        arm.go(pick, OPEN)
        arm.hold(OPEN, 6)
        arm.hold(CLOSED)
        arm.go(above_pick, CLOSED)
        if env.task == "module_to_tray":
            above_tray = TRAY_CENTER + [0, 0, 0.135]
            arm.go(above_tray, CLOSED)
            arm.go(TRAY_CENTER + [0, 0, 0.005], CLOSED)
            arm.hold(CLOSED, 6)
            arm.hold(OPEN)
            arm.go(above_tray, OPEN)
        arm.hold(CLOSED if env.task == "card_extract" else OPEN, 15)
    result = env.evaluate()
    return {
        "task": env.task, "seed": seed,
        "success": result["success"].item() and arm.grasped and arm.peak_lift >= 0.085,
        "steps": arm.steps, "peak_lift_mm": round(1000 * arm.peak_lift, 2),
        "distractor_drift_mm": round(1000 * result["distractor_drift"].item(), 2),
        "target_final_xyz_m": [round(float(x), 5) for x in env.target.pose.sp.p],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tasks", choices=TASKS, nargs="+", default=TASKS)
    parser.add_argument("--seeds", nargs="+", type=int, default=[20])
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    if len(set(args.tasks)) != len(args.tasks) or len(set(args.seeds)) != len(args.seeds):
        parser.error("Choose each task and seed only once")
    if any(seed < 0 or seed >= 2**32 for seed in args.seeds):
        parser.error("Seeds must be unsigned 32-bit integers")
    args.output_dir.mkdir(parents=True, exist_ok=False)
    results = []
    for task in args.tasks:
        env = DesktopGraspEnv(task, render=args.record)
        try:
            for seed in args.seeds:
                video = args.output_dir / f"{task}-{seed}.mp4" if args.record else None
                result = trial(env, seed, video)
                results.append(result)
                print(json.dumps(result), flush=True)
        finally:
            env.close()
    (args.output_dir / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    return 0 if all(row["success"] for row in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
