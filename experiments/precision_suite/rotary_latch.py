"""Contact-driven closing of a passive lever with a biased pivot estimate."""

import math

import numpy as np

from .rig import Pose, Rig


def _yaw(angle: float) -> list[float]:
    return [math.cos(angle / 2), 0.0, 0.0, math.sin(angle / 2)]


def _radial(angle: float) -> np.ndarray:
    return np.array([math.cos(angle), math.sin(angle)])


class Task:
    """Sweep the lever to its mechanical travel limit with a driven tool."""

    title = "Rotary latch"
    offset_label = "Radial pivot estimate error"
    offset_unit = "mm"
    default_offsets = (0.0, 6.0, 10.0, 14.0)
    default_budget = 220

    _height = 0.063
    _angular_step = 0.024
    _trial_offsets_mm = (0, -4, 4, -8, 8, -12, 12, -16, 16)

    def __init__(self, *, seed: int, offset: float, render: bool = False):
        rng = np.random.default_rng(seed)
        self._pivot = rng.uniform([-0.012, -0.012], [0.012, 0.012])
        self._start_angle = float(rng.uniform(-0.30, 0.00))
        self._travel = float(rng.uniform(0.67, 0.83))
        self._handle_radius = float(rng.uniform(0.062, 0.072))
        self._handle_half_width = float(rng.uniform(0.0055, 0.0085))
        self._damping = float(rng.uniform(0.075, 0.125))
        self._friction = float(rng.uniform(0.003, 0.009))
        self._stop_angle = self._start_angle + self._travel
        self._bias_axis = _radial(self._start_angle)
        self._estimated_pivot = self._pivot + self._bias_axis * (offset / 1000.0)
        park_xy = self._arc_point(self._pivot, self._start_angle, 0.044)
        self._park = Pose([*park_xy, self._height], _yaw(self._start_angle))
        self.rig = Rig(
            self._park,
            (0.004, 0.004, 0.007),
            render=render,
            camera_eye=(0.20, -0.22, 0.25),
            camera_target=(0.034, 0.0, 0.05),
        )
        self.control_hz = self.rig.control_hz
        self._build_fixture(render)
        self._trial = 0
        self._trial_tick = 0
        self._anchor = self._start_angle
        self._last_angle = self._start_angle
        self._stalled = 0
        self._phase = "approach"

    def _build_fixture(self, render: bool) -> None:
        self.rig.box(
            "latch base",
            (0.114, 0.098, 0.006),
            Pose([0.02, 0, 0.045]),
            (0.20, 0.24, 0.28),
        )
        witness = self._pivot + self._handle_radius * _radial(self._stop_angle)
        self.rig.box(
            "closed position marker",
            (0.009, 0.005, 0.001),
            Pose([*witness, 0.052], _yaw(self._stop_angle)),
            (0.35, 0.79, 0.70),
        )

        builder = self.rig.scene.create_articulation_builder()
        builder.set_initial_pose(Pose([*self._pivot, self._height]))
        mount = builder.create_link_builder()
        mount.set_name("fixed pivot")
        if render:
            mount.add_box_visual(half_size=(0.009, 0.009, 0.009), material=(0.28, 0.35, 0.43))
        lever = builder.create_link_builder(mount)
        lever.set_name("rotary lever")
        lever.set_joint_name("latch angle")
        # PhysX rotates about joint-local X. Both joint frames align X with world Z.
        vertical_axis = Pose(q=[math.sqrt(0.5), 0, -math.sqrt(0.5), 0])
        lever.set_joint_properties(
            "revolute",
            [[self._start_angle - 0.025, self._stop_angle]],
            vertical_axis,
            vertical_axis,
            damping=self._damping,
        )
        arm_inner = 0.007
        arm_outer = self._handle_radius - self._handle_half_width + 0.002
        arm_x = (arm_inner + arm_outer) / 2
        arm_half_length = (arm_outer - arm_inner) / 2
        handle_size = (self._handle_half_width, self._handle_half_width, 0.006)
        for x, size, color in (
            (arm_x, (arm_half_length, 0.0045, 0.0045), (0.87, 0.55, 0.18)),
            (self._handle_radius, handle_size, (0.99, 0.77, 0.30)),
        ):
            local_pose = Pose([x, 0, 0])
            lever.add_box_collision(local_pose, size)
            if render:
                lever.add_box_visual(local_pose, size, color)
        self._latch = builder.build(fix_root_link=True)
        self._latch.active_joints[0].set_friction(self._friction)
        self._latch.set_qpos([self._start_angle])

    def _arc_point(self, center: np.ndarray, angle: float, back: float) -> np.ndarray:
        radial = _radial(angle)
        tangent = np.array([-radial[1], radial[0]])
        return center + self._handle_radius * radial - back * tangent

    def initial_state(self) -> tuple[float, ...]:
        return (
            *map(float, self._pivot),
            self._start_angle,
            self._stop_angle,
            self._handle_radius,
            self._handle_half_width,
            self._damping,
            self._friction,
            *map(float, self._park.p),
            *map(float, self._estimated_pivot),
        )

    def _angle(self) -> float:
        return float(self._latch.get_qpos()[0])

    def observe(self) -> dict:
        angle = self._angle()
        return {
            "success": angle >= self._stop_angle - 0.012,
            "progress": float(np.clip((angle - self._start_angle) / self._travel, 0, 1)),
            "force_n": float(self.rig.force_n),
            "phase": self._phase,
        }

    def _target(self) -> Pose:
        lateral_correction = self._trial_offsets_mm[self._trial] / 1000
        center = self._estimated_pivot + self._bias_axis * lateral_correction
        if self._trial_tick < 7:
            self._phase = "retreat" if self._trial else "approach"
            angle, back = self._anchor, 0.038
        elif self._trial_tick < 15:
            self._phase = "recenter" if self._trial else "approach"
            angle, back = self._anchor, 0.012
        else:
            self._phase = "push"
            angle = min(
                self._anchor + (self._trial_tick - 15) * self._angular_step,
                self._stop_angle + 0.10,
            )
            back = 0.012
        xy = self._arc_point(center, angle, back)
        return Pose([*xy, self._height], _yaw(angle))

    def step(self, method: str) -> dict:
        if method not in ("baseline", "feedback"):
            raise ValueError(f"Unknown latch controller {method!r}")

        self.rig.advance(self._target())
        observation = self.observe()
        angle = self._angle()
        self._trial_tick += 1
        if method == "feedback" and self._phase == "push" and not observation["success"]:
            # Encoder progress separates useful contact from an obstructed push.
            self._stalled = 0 if angle - self._last_angle >= 0.004 else self._stalled + 1
            stall_limit = 6 if observation["force_n"] >= 2.0 else 9
            if self._stalled >= stall_limit and self._trial + 1 < len(self._trial_offsets_mm):
                self._trial += 1
                self._trial_tick = 0
                self._anchor = max(self._start_angle, angle)
                self._stalled = 0
        self._last_angle = angle
        return observation

    def render_rgb(self) -> np.ndarray:
        return self.rig.render_rgb()

    def close(self) -> None:
        self._latch = None
        self.rig.close()
