"""Record one VLABench expert rollout and its simulator success conditions."""

import argparse
import json
import os
from pathlib import Path
import random
import sys


def _condition_snapshot(condition, physics):
    snapshot = {"type": type(condition).__name__, "met": bool(condition.is_met(physics))}
    children = getattr(condition, "conditions", getattr(condition, "condition_sets", None))
    if children is not None:
        snapshot["children"] = [_condition_snapshot(child, physics) for child in children]
    return snapshot


def _write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def record(args):
    # Set the asset path and renderer before importing dm_control.
    os.environ["VLABENCH_ROOT"] = str(args.checkout / "VLABench")
    os.environ.setdefault("MUJOCO_GL", "osmesa")
    sys.path.insert(0, str(args.checkout))
    import imageio.v2 as imageio
    import numpy as np
    from VLABench.envs import load_env
    import VLABench.robots
    import VLABench.tasks

    random.seed(args.seed)
    np.random.seed(args.seed)
    args.output_dir.mkdir(parents=True, exist_ok=False)
    env = load_env(args.task, robot="franka")
    try:
        if not 0 <= args.camera < env.physics.model.ncam:
            raise ValueError(f"Camera {args.camera} is absent from the scene")
        env.render_options.update(height=args.resolution, width=args.resolution)
        env.register_pcd_generator()
        full_observation = env.get_observation

        def render_frame():
            return env.render(camera_id=args.camera, **env.render_options)

        class VideoObservation(dict):
            def __missing__(self, key):
                # Keep the expert's original RGB-D planning data available on demand.
                value = full_observation()[key]
                self[key] = value
                return value

        def observe_for_video():
            return VideoObservation(rgb=render_frame())

        env.get_observation = observe_for_video
        conditions = env.task.conditions
        initial = _condition_snapshot(conditions, env.physics)
        if initial["met"]:
            raise RuntimeError("The task is already satisfied at reset")
        instruction = env.task.get_instruction()
        _write_json(args.output_dir / "episode_config.json", env.save())
        skills = env.get_expert_skill_sequence()
        if not skills:
            raise RuntimeError("VLABench returned no expert skills for this task")
        stages = []
        frames = 1
        with imageio.get_writer(
            args.output_dir / "demo.mp4", fps=10, codec="libx264", pixelformat="yuv420p",
        ) as video:
            video.append_data(render_frame())
            for skill in skills:
                outcome = skill(env)
                if outcome is None:
                    raise RuntimeError("VLABench expert did not produce a skill result")
                observations, _, stage_success, _ = outcome
                for observation in observations or ():
                    video.append_data(observation["rgb"])
                    frames += 1
                final = _condition_snapshot(conditions, env.physics)
                name = getattr(skill, "func", skill).__name__
                stages.append({"skill": name, "stage_success": bool(stage_success), "conditions": final})
                if final["met"]:
                    break
            terminal_frame = render_frame()
            for _ in range(10):
                video.append_data(terminal_frame)
                frames += 1
        result = {
            "task": args.task,
            "seed": args.seed,
            "instruction": instruction,
            "controller": "built_in_expert",
            "camera_id": args.camera,
            "resolution": args.resolution,
            "fps": 10,
            "frames": frames,
            "control_steps": env.timestep,
            "success": final["met"],
            "initial_conditions": initial,
            "final_conditions": final,
            "stages": stages,
        }
        _write_json(args.output_dir / "result.json", result)
        return result
    finally:
        env.close()
        env.physics.free()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", type=Path, required=True, help="VLABench repository directory")
    parser.add_argument("--task", required=True, help="Registered VLABench task ID")
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--resolution", type=int, default=432)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    args.checkout = args.checkout.resolve()
    if not (args.checkout / "VLABench" / "configs" / "task_config.json").is_file():
        parser.error("--checkout must point to a VLABench repository")
    if not 0 <= args.seed < 2**32:
        parser.error("--seed must be an unsigned 32-bit integer")
    if args.resolution < 16 or args.resolution % 16:
        parser.error("--resolution must be a positive multiple of 16")
    result = record(args)
    print(json.dumps({"task": result["task"], "seed": result["seed"], "success": result["success"]}))
    return 0 if result["success"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
