"""Record successful runs of the bundled ManiSkill solvers on a CPU renderer."""

import argparse
import json
import sys
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory

import gymnasium as gym
import h5py

from mani_skill.utils.wrappers.record import RecordEpisode


def reproduce_task(task_id, solve, robot, output, first_seed, attempts):
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise FileExistsError(output)

    robot_options = {"robot_uids": "xarm6_robotiq"} if robot == "xarm6" else {}
    with TemporaryDirectory(prefix=f".{task_id}-", dir=output.parent) as temporary:
        work = Path(temporary)
        env = gym.make(
            task_id,
            **robot_options,
            sim_backend="physx_cpu",
            render_backend="cpu",
            obs_mode="none",
            control_mode="pd_joint_pos",
            render_mode="rgb_array",
            human_render_camera_configs={
                "shader_pack": "minimal",
                "width": 512,
                "height": 512,
            },
        )
        try:
            recorded = RecordEpisode(
                env,
                output_dir=work,
                trajectory_name="trajectory",
                save_on_reset=False,
                video_fps=env.unwrapped.control_freq,
                source_type="motionplanning",
                source_desc=f"Official ManiSkill {robot} solution",
            )
            try:
                for seed in range(first_seed, first_seed + attempts):
                    result = solve(recorded, seed=seed, debug=False, vis=False)
                    info = env.unwrapped.get_info()
                    success = result is not None and result != -1 and bool(info["success"].item())
                    print(f"{robot}/{task_id} seed={seed} success={success}", flush=True)
                    recorded.flush_trajectory(save=success)
                    recorded.flush_video(name="demo", save=success)
                    if success:
                        break
                else:
                    raise RuntimeError(f"No successful episode in {attempts} attempts")
            finally:
                recorded.close()
        finally:
            env.close()

        metadata = json.loads((work / "trajectory.json").read_text())
        episode, = metadata["episodes"]
        with h5py.File(work / "trajectory.h5") as trajectory:
            steps = trajectory[f"traj_{episode['episode_id']}"]
            if not episode["success"] or not bool(steps["success"][-1]):
                raise RuntimeError("The recorded final step does not satisfy task success")
            n_actions = len(steps["actions"])
        if not (work / "demo.mp4").stat().st_size:
            raise RuntimeError("No video frames were recorded")
        work.rename(output)
        print(f"Saved {n_actions} actions to {output}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--robot", choices=("panda", "xarm6", "so100"), default="panda")
    parser.add_argument("--task", action="append", help="Run this task ID. Repeat to run several tasks.")
    parser.add_argument("--attempts", type=int, default=8)
    parser.add_argument("--start-seed", type=int)
    parser.add_argument("--output-dir", type=Path, required=True, help="Directory for new robot and task subdirectories.")
    args = parser.parse_args()
    if args.attempts < 1:
        parser.error("--attempts must be positive")

    module = import_module(f"mani_skill.examples.motionplanning.{args.robot}.run")
    tasks = args.task or list(module.MP_SOLUTIONS)
    unknown = set(tasks) - module.MP_SOLUTIONS.keys()
    if unknown:
        parser.error(f"No {args.robot} solution for {', '.join(sorted(unknown))}")
    seed = args.start_seed
    if seed is None:
        seed = 9 if args.robot == "so100" else 0
    failures = []
    for task in tasks:
        try:
            reproduce_task(task, module.MP_SOLUTIONS[task], args.robot, args.output_dir / args.robot / task, seed, args.attempts)
        except Exception as error:
            print(f"{args.robot}/{task}: {type(error).__name__}: {error}", file=sys.stderr, flush=True)
            failures.append(task)
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
