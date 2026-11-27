"""Run paired CPU simulations of three precision operations."""

import argparse
import csv
from contextlib import nullcontext
import hashlib
from importlib import import_module
from importlib.metadata import version
import json
from pathlib import Path

import imageio.v2 as imageio
import numpy as np

from .report import METHODS, write_report
from .rig import Rig


TASKS = ("slot_seating", "slider_latch", "rotary_latch")
CASE_FIELDS = ("task", "seed", "offset", "offset_unit", "method")
TRIAL_FIELDS = (*CASE_FIELDS, "start_sha256", "budget", "success", "steps", "peak_force_n", "final_progress")
TRACE_FIELDS = (*CASE_FIELDS, "step", "success", "progress", "force_n", "phase")


def measure(reading):
    progress, force = float(reading["progress"]), float(reading["force_n"])
    if not np.isfinite([progress, force]).all() or not 0 <= progress <= 1 or force < 0:
        raise ValueError(f"Invalid observation: {reading}")
    return dict(success=bool(reading["success"]), progress=progress, force_n=force, phase=reading["phase"])


def run_trial(task, case, budget, digest, steps_writer, video_path=None):
    first_tick = task.rig.steps
    reading = measure(task.observe())
    if reading["success"]:
        raise ValueError(f"Task already satisfied at reset: {case}")

    video_writer = nullcontext()
    if video_path is not None:
        video_path.parent.mkdir(parents=True, exist_ok=True)
        video_writer = imageio.get_writer(video_path, fps=task.control_hz, quality=7)
    step = 0
    peak_force = reading["force_n"]
    steps_writer.writerow(dict(case, step=step, **reading))
    with video_writer as video:
        if video is not None:
            video.append_data(task.render_rgb())
        while step < budget and not reading["success"]:
            reading = measure(task.step(case["method"]))
            step += 1
            if task.rig.steps != first_tick + step:
                raise RuntimeError(f"Expected one physical control tick per action: {case}")
            peak_force = max(peak_force, reading["force_n"])
            steps_writer.writerow(dict(case, step=step, **reading))
            if video is not None:
                video.append_data(task.render_rgb())
    return dict(
        case, start_sha256=digest, budget=budget, success=reading["success"], steps=step,
        peak_force_n=peak_force, final_progress=reading["progress"],
    )


def run(args):
    classes = {name: import_module(f"{__package__}.{name}").Task for name in args.tasks}
    specs = {
        name: {
            "title": cls.title,
            "offset_label": cls.offset_label,
            "offset_unit": cls.offset_unit,
            "offsets": args.offsets if args.offsets is not None else cls.default_offsets,
            "budget": args.budget if args.budget is not None else cls.default_budget,
            "control_hz": Rig.control_hz,
        }
        for name, cls in classes.items()
    }
    args.output_dir.mkdir(parents=True, exist_ok=False)
    settings = dict(
        physics="SAPIEN PhysX CPU",
        sapien=version("sapien"),
        seeds=args.seeds,
        tasks=specs,
        methods=METHODS,
        recorded=args.record,
    )
    (args.output_dir / "config.json").write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")

    rows = []
    with (
        (args.output_dir / "trials.csv").open("w", newline="", encoding="utf-8") as trials,
        (args.output_dir / "steps.csv").open("w", newline="", encoding="utf-8") as steps,
    ):
        trial_writer = csv.DictWriter(trials, fieldnames=TRIAL_FIELDS, lineterminator="\n")
        step_writer = csv.DictWriter(steps, fieldnames=TRACE_FIELDS, lineterminator="\n")
        trial_writer.writeheader()
        step_writer.writeheader()
        for name, cls in classes.items():
            spec = specs[name]
            for offset in spec["offsets"]:
                wins = dict.fromkeys(METHODS, 0)
                for seed in args.seeds:
                    reference = None
                    for method in METHODS:
                        case = dict(task=name, seed=seed, offset=offset, offset_unit=spec["offset_unit"], method=method)
                        task = cls(seed=seed, offset=offset, render=args.record)
                        try:
                            initial = np.asarray(task.initial_state(), dtype="<f8")
                            if initial.ndim != 1 or not initial.size or not np.isfinite(initial).all():
                                raise ValueError(f"Invalid initial state: {case}")
                            if reference is None:
                                reference = initial.copy()
                            else:
                                np.testing.assert_array_equal(initial, reference, err_msg=f"Pair reset mismatch: {case}")
                            digest = hashlib.sha256(initial.tobytes()).hexdigest()
                            video_path = None
                            if args.record:
                                offset_name = f"{float(offset):.17g}"
                                video_path = (
                                    args.output_dir / "videos" / name
                                    / f"seed-{seed}-offset-{offset_name}-{method}.mp4"
                                )
                            row = run_trial(task, case, spec["budget"], digest, step_writer, video_path)
                        finally:
                            task.close()
                        rows.append(row)
                        trial_writer.writerow(row)
                        wins[method] += row["success"]
                        trials.flush()
                        steps.flush()
                print(f"{name} {offset:g} {spec['offset_unit']} {wins} out of {len(args.seeds)}", flush=True)
    write_report(args.output_dir, rows, specs)


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tasks", nargs="+", choices=TASKS, default=TASKS)
    parser.add_argument("--seeds", nargs="+", required=True, type=int)
    parser.add_argument("--offsets", nargs="+", type=float, help="Override offsets for a single task")
    parser.add_argument("--budget", type=int, help="Override control steps per trial")
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    if len(set(args.tasks)) != len(args.tasks):
        parser.error("Choose each task only once")
    if len(set(args.seeds)) != len(args.seeds) or any(not 0 <= seed < 2**32 for seed in args.seeds):
        parser.error("Seeds must be unique unsigned 32-bit integers")
    if args.budget is not None and args.budget < 1:
        parser.error("Budget must be positive")
    if args.offsets is not None and (
        len(args.tasks) != 1 or len(set(args.offsets)) != len(args.offsets)
        or any(not np.isfinite(offset) or offset < 0 for offset in args.offsets)
    ):
        parser.error("Provide unique, finite nonnegative offsets for a single task")
    return args


if __name__ == "__main__":
    run(parse_args())
