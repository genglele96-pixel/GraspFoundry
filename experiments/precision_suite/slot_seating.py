"""Seat a vertically driven key in a custom pocket with a lateral estimate error."""

from collections import deque
from math import cos, radians

import numpy as np
from sapien import physx, render as sapien_render

from .rig import Pose, Rig


TOOL_HALF_SIZE = (0.010, 0.014, 0.018)
KEY_HALF_SIZE = (0.003, 0.0045, 0.010)
KEY_LOCAL_POSITION = (0.004, 0.0165, -0.005)
CLEARANCE = 0.0013
FLOOR_Z = 0.018
RIM_Z = 0.050
ENTRY_Z = RIM_Z + TOOL_HALF_SIZE[2]
SEATED_Z = FLOOR_Z + TOOL_HALF_SIZE[2]
SUCCESS_Z = SEATED_Z + 0.0008
INSERT_TARGET_Z = SEATED_Z - 0.0007
TRANSFER_Z = ENTRY_Z + 0.007
START_Z = ENTRY_Z + 0.019
COMMAND_STEP = 0.0017
SEARCH_DISPLACEMENTS = (0.0, -0.002, 0.002, -0.004, 0.004, -0.006, 0.006, -0.008, 0.008)
STALL_SAMPLES = 7
STALL_PROGRESS = 0.0006
STALL_FORCE_N = 0.8


class Task:
    title = "Keyed slot seating"
    offset_label = "Lateral slot estimate error"
    offset_unit = "mm"
    default_offsets = (0.0, 2.0, 4.0, 6.0)
    default_budget = 290

    def __init__(self, *, seed: int, offset: float, render: bool = False):
        rng = np.random.default_rng(seed)
        self._fixture_xy = rng.uniform(-0.009, 0.009, size=2)
        self._estimate_xy = self._fixture_xy.copy()
        self._estimate_xy[0] += rng.choice((-1, 1)) * offset / 1000.0
        self.rig = Rig(
            Pose([*self._estimate_xy, START_Z]),
            TOOL_HALF_SIZE,
            render=render,
            camera_eye=(0.14, 0.18, 0.17),
            camera_target=(0.0, 0.0, 0.046),
        )
        self._tool_body = self.rig.tool.find_component_by_type(physx.PhysxRigidDynamicComponent)
        self._build_slot()
        self._add_tool_shape(KEY_HALF_SIZE, KEY_LOCAL_POSITION, (0.95, 0.66, 0.22), render)
        self._add_tool_shape((0.017, 0.017, 0.004), (0.0, 0.0, 0.022), (0.92, 0.58, 0.12), render)

        pose = self.rig.tool.pose
        self._initial_state = np.array([*self._fixture_xy, FLOOR_Z, *self._estimate_xy, *pose.p, *pose.q])

        self._command = np.array([self._estimate_xy[0], START_Z])
        self._aim_x = float(self._estimate_xy[0])
        self._phase = "insert"
        self._search_index = 0
        self._depth_history = deque(maxlen=STALL_SAMPLES)

    def _build_slot(self) -> None:
        x, y = self._fixture_xy
        outer_x, outer_y = 0.049, 0.043
        inside_x = TOOL_HALF_SIZE[0] + CLEARANCE
        inside_y = TOOL_HALF_SIZE[1] + CLEARANCE
        key_left = KEY_LOCAL_POSITION[0] - KEY_HALF_SIZE[0] - CLEARANCE
        key_right = KEY_LOCAL_POSITION[0] + KEY_HALF_SIZE[0] + CLEARANCE
        key_front = KEY_LOCAL_POSITION[1] + KEY_HALF_SIZE[1] + CLEARANCE
        floor = self.rig.box(
            "slot floor", (outer_x, outer_y, FLOOR_Z / 2), Pose([x, y, FLOOR_Z / 2]), (0.14, 0.20, 0.25)
        )
        self._floor_body = floor.find_component_by_type(physx.PhysxRigidStaticComponent)

        # Three pieces on the positive-y face leave an asymmetric keyway between them.
        rails = (
            ("left rail", -outer_x, -inside_x, -outer_y, outer_y, (0.21, 0.35, 0.44)),
            ("right rail", inside_x, outer_x, -outer_y, outer_y, (0.21, 0.35, 0.44)),
            ("rear stop", -inside_x, inside_x, -outer_y, -inside_y, (0.24, 0.39, 0.46)),
            ("keyway left", -inside_x, key_left, inside_y, outer_y, (0.26, 0.46, 0.48)),
            ("keyway right", key_right, inside_x, inside_y, outer_y, (0.26, 0.46, 0.48)),
            ("keyway stop", key_left, key_right, key_front, outer_y, (0.26, 0.46, 0.48)),
        )
        for name, x0, x1, y0, y1, color in rails:
            half_size = ((x1 - x0) / 2, (y1 - y0) / 2, (RIM_Z - FLOOR_Z) / 2)
            pose = Pose([x + (x0 + x1) / 2, y + (y0 + y1) / 2, (RIM_Z + FLOOR_Z) / 2])
            self.rig.box(name, half_size, pose, color)

    def _add_tool_shape(self, half_size, position, color, render: bool) -> None:
        tool = self.rig.tool
        stem = self._tool_body.collision_shapes[0]
        shape = physx.PhysxCollisionShapeBox(half_size, stem.physical_material)
        shape.local_pose = Pose(position)
        shape.contact_offset = stem.contact_offset
        shape.rest_offset = stem.rest_offset
        shape.set_collision_groups(stem.get_collision_groups())
        self._tool_body.attach(shape)
        if render:
            material = sapien_render.RenderMaterial(base_color=[*color, 1.0], roughness=0.55)
            visual = sapien_render.RenderShapeBox(half_size, material)
            visual.local_pose = Pose(position)
            # SAPIEN requires shape attachment before the render body joins an entity.
            render_body = sapien_render.RenderBodyComponent()
            render_body.attach(visual)
            tool.add_component(render_body)

    @property
    def control_hz(self) -> int:
        return self.rig.control_hz

    def initial_state(self) -> np.ndarray:
        return self._initial_state.copy()

    def _has_floor_support(self) -> bool:
        return any(
            self._floor_body in contact.bodies
            and self._tool_body in contact.bodies
            and any(abs(point.impulse[2]) > 1e-6 for point in contact.points)
            for contact in self.rig.scene.get_contacts()
        )

    def observe(self) -> dict:
        pose = self.rig.tool.pose
        progress = float(np.clip((ENTRY_Z - pose.p[2]) / (ENTRY_Z - SUCCESS_Z), 0, 1))
        centered = np.max(np.abs(pose.p[:2] - self._fixture_xy)) <= CLEARANCE + 0.00025
        upright = abs(pose.q[0]) >= cos(radians(4) / 2)
        success = bool(progress == 1.0 and centered and upright and self._has_floor_support())
        return {
            "success": success,
            "progress": progress,
            "force_n": float(self.rig.force_n),
            "phase": "seated" if success else self._phase,
        }

    def _feedback_target(self) -> tuple[float, float]:
        position = self.rig.tool.pose.p
        if self._phase == "insert":
            self._depth_history.append(float(position[2]))
            blocked = (
                len(self._depth_history) == STALL_SAMPLES
                and position[2] > SUCCESS_Z
                and self._depth_history[0] - self._depth_history[-1] < STALL_PROGRESS
                and self.rig.force_n >= STALL_FORCE_N
            )
            if blocked and self._search_index + 1 < len(SEARCH_DISPLACEMENTS):
                self._phase = "retract"
                self._search_index += 1
        if self._phase == "retract" and position[2] >= TRANSFER_Z - 0.001:
            self._phase = "shift"
            self._aim_x = float(self._estimate_xy[0] + SEARCH_DISPLACEMENTS[self._search_index])
        if self._phase == "shift" and abs(position[0] - self._aim_x) <= 0.00065:
            self._phase = "insert"
            self._depth_history.clear()
        height = INSERT_TARGET_Z if self._phase == "insert" else TRANSFER_Z
        return self._aim_x, height

    def step(self, method: str) -> dict:
        if method == "baseline":
            target = (self._estimate_xy[0], INSERT_TARGET_Z)
        elif method == "feedback":
            target = self._feedback_target()
        else:
            raise ValueError(f"Unknown seating method {method!r}")
        delta = np.asarray(target) - self._command
        distance = np.linalg.norm(delta)
        if distance > COMMAND_STEP:
            delta *= COMMAND_STEP / distance
        self._command += delta
        self.rig.advance(Pose([self._command[0], self._estimate_xy[1], self._command[1]]))
        return self.observe()

    def render_rgb(self) -> np.ndarray:
        return self.rig.render_rgb()

    def close(self) -> None:
        self._floor_body = None
        self._tool_body = None
        self.rig.close()
