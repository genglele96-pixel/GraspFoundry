"""Run paired CPU trials of three insertion policies under lateral hole error."""

import argparse
import csv
import json
from contextlib import nullcontext
from importlib.metadata import version
from pathlib import Path

import imageio.v2 as imageio
import numpy as np

from .policies import make_policy
from .report import write_report
from .sim import InsertionEnv


METHODS = ("direct", "fixed_search", "contact_recovery")
TRIAL_FIELDS = (
    "seed", "offset_mm", "bias_y_mm", "bias_z_mm", "prefix_steps", "method",
    "status", "success", "steps", "peak_force_n", "attempts", "recoveries",
    "force_recoveries", "initial_failure", "preparation_failure",
)
STEP_FIELDS = (
    "seed", "offset_mm", "method", "step", "phase", "attempt", "target_x_mm",
    "target_y_mm", "target_z_mm", "tcp_x_mm", "tcp_y_mm", "tcp_z_mm",
    "force_n", "grasped", "success",
)


def bias_components(seed, magnitude_mm):
    rng = np.random.default_rng(np.random.SeedSequence([20261128, seed]))
    direction = rng.uniform(0, 2 * np.pi)
    return magnitude_mm * float(np.cos(direction)), magnitude_mm * float(np.sin(direction))


def record_step(writer, scenario, method, step, phase, attempt, observation, target=None):
    target_coordinates = target if target is not None else (None, None, None)
    writer.writerow(dict(
        seed=scenario["seed"],
        offset_mm=scenario["offset_mm"],
        method=method,
        step=step,
        phase=phase,
        attempt=attempt,
        **{f"tcp_{axis}_mm": value for axis, value in zip("xyz", observation.tcp_mm)},
        **{f"target_{axis}_mm": value for axis, value in zip("xyz", target_coordinates)},
        force_n=observation.force_n,
        grasped=observation.grasped,
        success=observation.success,
    ))


def evaluate(sim, args, scenario, method, steps_writer):
    policy = make_policy(method, sim.depth_mm, force_threshold_n=args.force_threshold_n)
    observation = sim.observe()
    peak_force = observation.force_n
    status = "budget_exhausted"
    missed_grasp_steps = 0
    record_step(steps_writer, scenario, method, 0, "start", 0, observation)

    video_writer = nullcontext()
    if args.record:
        directory = args.output_dir / "videos"
        directory.mkdir(exist_ok=True)
        name = f"seed-{scenario['seed']}-offset-{scenario['offset_mm']:g}mm-{method}.mp4"
        video_writer = imageio.get_writer(directory / name, fps=sim.control_hz, quality=7)
    with video_writer as video:
        if video is not None:
            video.append_data(sim.render_rgb())
        while not observation.success and sim.sim_steps < args.budget:
            target = policy.next_target(observation.tcp_mm, observation.force_n)
            next_observation = sim.step(target)
            if next_observation is None:
                status = "ik_failure"
                break
            observation = next_observation
            peak_force = max(peak_force, observation.force_n)
            record_step(
                steps_writer, scenario, method, sim.sim_steps, policy.phase,
                policy.attempt, observation, target,
            )
            if video is not None:
                video.append_data(sim.render_rgb())
            missed_grasp_steps = 0 if observation.grasped else missed_grasp_steps + 1
            if missed_grasp_steps >= 3:
                status = "lost_grasp"
                break

    return dict(
        **scenario,
        method=method,
        status="success" if observation.success else status,
        success=observation.success,
        steps=sim.sim_steps,
        peak_force_n=peak_force,
        attempts=policy.attempt if sim.sim_steps else 0,
        recoveries=policy.recoveries,
        force_recoveries=policy.force_recoveries,
        initial_failure=False,
        preparation_failure=None,
    )


def run(args):
    args.output_dir.mkdir(parents=True, exist_ok=False)
    metadata = dict(
        task="PegInsertionSide-v1",
        simulation_backend="physx_cpu",
        seeds=args.seeds,
        offsets_mm=args.offsets,
        budget_insert_steps=args.budget,
        force_threshold_n=args.force_threshold_n,
        methods=METHODS,
        versions={name: version(name) for name in ("mani_skill", "sapien", "mplib", "numpy")},
    )
    (args.output_dir / "config.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")

    rows = []
    with (
        InsertionEnv(render=args.record) as sim,
        (args.output_dir / "trials.csv").open("w", newline="", encoding="utf-8") as trial_file,
        (args.output_dir / "steps.csv").open("w", newline="", encoding="utf-8") as step_file,
    ):
        trials_writer = csv.DictWriter(trial_file, fieldnames=TRIAL_FIELDS, lineterminator="\n")
        steps_writer = csv.DictWriter(step_file, fieldnames=STEP_FIELDS, lineterminator="\n")
        trials_writer.writeheader()
        steps_writer.writeheader()
        for seed in args.seeds:
            for offset in args.offsets:
                bias = bias_components(seed, offset)
                prepared = sim.prepare(seed, bias)
                scenario = dict(
                    seed=seed, offset_mm=offset, bias_y_mm=bias[0], bias_z_mm=bias[1],
                    prefix_steps=sim.prefix_steps,
                )
                for index, method in enumerate(METHODS):
                    if prepared:
                        if index:
                            sim.restart()
                        row = evaluate(sim, args, scenario, method, steps_writer)
                    else:
                        row = dict(
                            **scenario, method=method, status="prep_failed", success=False, steps=0,
                            peak_force_n=None, attempts=0, recoveries=0, force_recoveries=0,
                            initial_failure=True,
                            preparation_failure=sim.preparation_failure,
                        )
                    rows.append(row)
                    trials_writer.writerow(row)
                    trial_file.flush()
                    step_file.flush()
                    print(f"seed={seed} offset={offset:g}mm {method} {row['status']} steps={row['steps']}", flush=True)
    write_report(args.output_dir, rows)


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True, help="New directory for traces and results")
    parser.add_argument("--seeds", type=int, nargs="+", required=True)
    parser.add_argument("--offsets", type=float, nargs="+", default=(0, 3, 6, 9))
    parser.add_argument("--budget", type=int, default=180, help="Control steps after the shared prefix")
    parser.add_argument("--force-threshold-n", type=float, default=3.0)
    parser.add_argument("--record", action="store_true", help="Render and record all selected trials")
    args = parser.parse_args()
    if args.budget < 1 or not np.isfinite(args.force_threshold_n) or args.force_threshold_n <= 0:
        parser.error("The step budget and force threshold must be positive")
    if any(not 0 <= seed < 2**32 for seed in args.seeds) or len(set(args.seeds)) != len(args.seeds):
        parser.error("Seeds must be unique unsigned 32-bit integers")
    if (
        not np.isfinite(args.offsets).all()
        or any(offset < 0 for offset in args.offsets)
        or len(set(args.offsets)) != len(args.offsets)
    ):
        parser.error("Offsets must be unique, finite and nonnegative")
    return args


if __name__ == "__main__":
    run(parse_args())
