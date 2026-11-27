"""Push a miniature latch along a rail until its detent engages."""

from math import sqrt

import numpy as np
import sapien

from .rig import Pose, Rig


_TOOL_X_START = -0.040
_TOOL_X_END = 0.025
_TOOL_Z = 0.025
_STEP_M = 0.0014
_MISS_X = -0.011
_CONTACT_N = 0.12
_SEARCH_M = (0.0, -0.004, 0.004, -0.008, 0.008)
_POCKET_X = -0.009


class Task:
    title = "Slider latch"
    offset_label = "Lateral position error"
    offset_unit = "mm"
    default_offsets = (0, 2, 4, 6, 8)
    default_budget = 260
    control_hz = Rig.control_hz

    def __init__(self, *, seed: int, offset: float, render: bool = False):
        rng = np.random.default_rng(seed)
        self._lane_y = rng.uniform(-0.002, 0.002)
        self._travel = rng.uniform(0.034, 0.038)
        direction = rng.choice((-1, 1))
        self._estimate_y = self._lane_y + direction * offset / 1000
        self._target_x = _TOOL_X_START
        self._target_y = self._estimate_y
        self._phase = "push"
        self._candidate = 0
        self._engaged = False
        self.rig = Rig(
            Pose([self._target_x, self._target_y, _TOOL_Z]),
            (0.003, 0.0018, 0.003),
            render=render,
            camera_eye=(0.105, -0.115, 0.100),
            camera_target=(0.015, 0.0, 0.014),
        )
        self._latch, self._detent = self._build_latch(render)

    def _build_latch(self, render):
        rig = self.rig
        rig.box("Fixture bed", (0.060, 0.029, 0.003), Pose([0.009, 0, 0.003]), (0.19, 0.27, 0.32))
        for side in (-1, 1):
            rail_pose = Pose([0.022, self._lane_y + side * 0.011, 0.011])
            rig.box("Guide rail", (0.043, 0.0015, 0.005), rail_pose, (0.42, 0.48, 0.53))
        pin_x = self._travel + _POCKET_X
        rig.box(
            "Detent support",
            (0.0022, 0.0014, 0.012),
            Pose([pin_x, self._lane_y + 0.013, 0.018]),
            (0.53, 0.57, 0.58),
        )
        rig.box(
            "Detent bridge",
            (0.0022, 0.008, 0.0015),
            Pose([pin_x, self._lane_y + 0.006, 0.031]),
            (0.53, 0.57, 0.58),
        )

        slider = rig.scene.create_articulation_builder()
        slider.set_initial_pose(Pose([0.0, self._lane_y, 0.014]))
        carriage = slider.create_link_builder(slider.create_link_builder())
        carriage.set_name("Latch carriage")
        carriage.set_joint_properties("prismatic", (0.0, self._travel), Pose(), Pose(), damping=0.45)
        # Split the top surface to leave a physical pocket for the pin.
        carriage_boxes = (
            (-0.01525, 0.0, 0.0, (0.00375, 0.008, 0.003), (0.93, 0.46, 0.17)),
            (0.01275, 0.0, 0.0, (0.01925, 0.008, 0.003), (0.93, 0.46, 0.17)),
            (_POCKET_X, -0.0055, 0.0, (0.0025, 0.0025, 0.003), (0.93, 0.46, 0.17)),
            (_POCKET_X, 0.0055, 0.0, (0.0025, 0.0025, 0.003), (0.93, 0.46, 0.17)),
            (-0.0155, 0.0, 0.008, (0.0025, 0.0022, 0.006), (1.0, 0.68, 0.20)),
        )
        for x, y, z, half_size, color in carriage_boxes:
            local = Pose([x, y, z])
            carriage.add_box_collision(pose=local, half_size=half_size)
            if render:
                carriage.add_box_visual(pose=local, half_size=half_size, material=color)
        carriage.set_mass_and_inertia(0.026, Pose(), [1e-6, 3e-6, 3e-6])
        latch = slider.build(fix_root_link=True)
        latch.qpos = [0.0]
        latch.active_joints[0].set_friction(0.03)

        pin_builder = rig.scene.create_articulation_builder()
        pin_builder.set_initial_pose(Pose([pin_x, self._lane_y, 0.0188]))
        pin = pin_builder.create_link_builder(pin_builder.create_link_builder())
        pin.set_name("Spring detent")
        downward = Pose(q=[sqrt(0.5), 0, sqrt(0.5), 0])
        pin.set_joint_properties("prismatic", (0.0, 0.0038), downward, downward)
        pin.add_sphere_collision(radius=0.0015)
        if render:
            pin.add_sphere_visual(radius=0.0015, material=(0.94, 0.81, 0.29))
            pin.add_box_visual(
                pose=Pose([0, 0, 0.004]), half_size=(0.001, 0.001, 0.004),
                material=(0.94, 0.81, 0.29),
            )
        pin.set_mass_and_inertia(0.004, Pose(), [2e-8] * 3)
        detent = pin_builder.build(fix_root_link=True)
        detent.qpos = [0.0]
        detent_joint = detent.active_joints[0]
        detent_joint.set_drive_property(175, 0.18, 0.35)
        detent_joint.set_drive_target(0.0032)

        # Use a contact margin small enough to resolve the tab and pocket.
        for entity in rig.scene.entities:
            body = entity.find_component_by_type(sapien.physx.PhysxRigidBaseComponent)
            if body is not None:
                for shape in body.collision_shapes:
                    shape.contact_offset = 0.0004
        return latch, detent

    def initial_state(self) -> np.ndarray:
        pose = self.rig.tool.pose
        return np.array([
            *pose.p, *pose.q, self._lane_y, self._travel, self._estimate_y,
            *self._latch.qpos, *self._latch.qvel, *self._detent.qpos, *self._detent.qvel,
        ])

    def observe(self) -> dict:
        travel = float(self._latch.qpos[0])
        seated = self._detent.qpos[0] > 0.0024
        return {
            "success": bool(travel >= self._travel - 0.001 and seated),
            "progress": float(np.clip(travel / self._travel, 0, 1)),
            "force_n": self.rig.force_n,
            "phase": self._phase,
        }

    def step(self, method: str) -> dict:
        if method not in {"baseline", "feedback"}:
            raise ValueError(f"Unknown slider controller {method!r}")
        if method == "feedback":
            self._update_search()
        if self._phase == "push":
            self._target_x = min(_TOOL_X_END, self._target_x + _STEP_M)
        elif self._phase == "retreat":
            self._target_x = max(_TOOL_X_START, self._target_x - _STEP_M)
        else:
            self._target_y += np.clip(self._shift_y - self._target_y, -_STEP_M, _STEP_M)
        self.rig.advance(Pose([self._target_x, self._target_y, _TOOL_Z]))
        return self.observe()

    def _update_search(self):
        x, y, _ = self.rig.tool.pose.p
        if self._phase == "push":
            self._engaged |= self.rig.force_n >= _CONTACT_N
            if not self._engaged and x >= _MISS_X and self._candidate + 1 < len(_SEARCH_M):
                self._phase = "retreat"
        elif self._phase == "retreat" and x <= _TOOL_X_START + 0.001:
            self._candidate += 1
            self._shift_y = self._estimate_y + _SEARCH_M[self._candidate]
            self._phase = "shift"
        elif self._phase == "shift" and abs(y - self._shift_y) < 0.0005:
            self._engaged = False
            self._phase = "push"

    def render_rgb(self) -> np.ndarray:
        return self.rig.render_rgb()

    def close(self):
        self._latch = self._detent = None
        self.rig.close()
