"""CPU PhysX rig with a compliant, drive-controlled Cartesian tool."""

import numpy as np
import sapien
from sapien import Pose
from transforms3d.quaternions import mat2quat


class Rig:
    control_hz = 40
    physics_hz = 240
    drive_limit = 12.0

    def __init__(
        self,
        tool_pose: Pose,
        tool_half_size: tuple[float, float, float],
        *,
        render: bool = False,
        camera_eye=(0.28, -0.30, 0.24),
        camera_target=(0.0, 0.0, 0.045),
    ):
        systems = [sapien.physx.PhysxCpuSystem()]
        if render:
            systems.append(sapien.render.RenderSystem(sapien.Device("cpu")))
        self.scene = sapien.Scene(systems)
        self.scene.set_timestep(1 / self.physics_hz)
        self._camera = None
        if render:
            self.scene.set_ambient_light([0.6, 0.6, 0.6])
            self.scene.add_directional_light([0.45, 0.7, -1], [2.4, 2.4, 2.4])
            self._camera = self.scene.add_camera("Overview", 512, 512, 0.85, 0.01, 4.0)
            eye = np.asarray(camera_eye, dtype=float)
            forward = np.asarray(camera_target, dtype=float) - eye
            forward /= np.linalg.norm(forward)
            left = np.cross([0, 0, 1], forward)
            left /= np.linalg.norm(left)
            up = np.cross(forward, left)
            self._camera.entity.pose = Pose(eye, mat2quat(np.column_stack((forward, left, up))))

        self.tool = self.box("Driven tool", tool_half_size, tool_pose, (0.24, 0.62, 0.92), dynamic=True)
        self._tool_body = self.tool.find_component_by_type(sapien.physx.PhysxRigidDynamicComponent)
        self._tool_body.disable_gravity = True
        self._tool_body.mass = 0.1
        self._tool_body.inertia = [0.00002] * 3
        self._drive = self.scene.create_drive(None, Pose(), self.tool, Pose())
        for set_drive in (
            self._drive.set_drive_property_x,
            self._drive.set_drive_property_y,
            self._drive.set_drive_property_z,
        ):
            set_drive(1600.0, 25.0, self.drive_limit)
        self._drive.set_drive_property_slerp(12.0, 0.22, 0.5)
        self._drive.set_drive_target(tool_pose)
        self.force_n = 0.0
        self.steps = 0

    def box(self, name, half_size, pose, color, *, dynamic=False, density=700.0):
        builder = self.scene.create_actor_builder()
        builder.initial_pose = pose
        builder.add_box_collision(half_size=half_size, density=density)
        if self._camera is not None:
            material = sapien.render.RenderMaterial(base_color=(*color, 1.0), roughness=0.85)
            builder.add_box_visual(half_size=half_size, material=material)
        return builder.build(name) if dynamic else builder.build_static(name)

    def advance(self, target_pose: Pose):
        """Command the drive and sample the peak net contact force this tick."""
        self._drive.set_drive_target(target_pose)
        self.force_n = 0.0
        for _ in range(self.physics_hz // self.control_hz):
            self.scene.step()
            impulse = np.zeros(3)
            for contact in self.scene.get_contacts():
                first, second = contact.bodies
                if first == self._tool_body:
                    for point in contact.points:
                        impulse += point.impulse
                elif second == self._tool_body:
                    for point in contact.points:
                        impulse -= point.impulse
            self.force_n = max(self.force_n, float(np.linalg.norm(impulse)) * self.physics_hz)
        self.steps += 1

    def render_rgb(self) -> np.ndarray:
        if self._camera is None:
            raise RuntimeError("Create a Rig with render=True to capture frames")
        self.scene.update_render()
        self._camera.take_picture()
        return (self._camera.get_picture("Color")[:, :, :3] * 255).clip(0, 255).astype(np.uint8)

    def close(self):
        self._camera = None
        self._drive = None
        self._tool_body = None
        self.tool = None
        self.scene = None
