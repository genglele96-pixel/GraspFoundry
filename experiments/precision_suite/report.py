"""Summaries of paired precision-task outcomes."""

import csv
from collections import defaultdict
from pathlib import Path
from statistics import median


METHODS = ("baseline", "feedback")


def _write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_report(output: Path, trials: list[dict], specs: dict):
    pairs = defaultdict(dict)
    for trial in trials:
        key = trial["task"], trial["offset"], trial["seed"]
        if trial["method"] in pairs[key]:
            raise ValueError(f"Duplicate method in pair {key}")
        pairs[key][trial["method"]] = trial

    comparisons = []
    grouped = defaultdict(list)
    for (task, offset, seed), methods in sorted(pairs.items()):
        baseline, feedback = (methods[name] for name in METHODS)
        if baseline["start_sha256"] != feedback["start_sha256"] or baseline["budget"] != feedback["budget"]:
            raise ValueError(f"Unmatched start or budget for {task} / {offset} / {seed}")
        row = dict(
            task=task, offset=offset, offset_unit=baseline["offset_unit"], seed=seed,
            baseline_success=baseline["success"], feedback_success=feedback["success"],
            baseline_steps=baseline["steps"], feedback_steps=feedback["steps"],
            baseline_peak_force_n=baseline["peak_force_n"], feedback_peak_force_n=feedback["peak_force_n"],
            peak_force_reduction_n=baseline["peak_force_n"] - feedback["peak_force_n"],
        )
        comparisons.append(row)
        grouped[task, offset].append(row)
    _write_csv(output / "pairs.csv", comparisons)

    summary = []
    for (task, offset), rows in sorted(grouped.items()):
        baseline = sum(row["baseline_success"] for row in rows)
        feedback = sum(row["feedback_success"] for row in rows)
        both = sum(row["baseline_success"] and row["feedback_success"] for row in rows)
        summary.append(dict(
            task=task, offset=offset, offset_unit=rows[0]["offset_unit"], pairs=len(rows),
            baseline_successes=baseline, feedback_successes=feedback, both_successes=both,
            baseline_only=baseline - both, feedback_only=feedback - both,
            neither_successes=len(rows) - baseline - feedback + both,
            baseline_success_rate=baseline / len(rows), feedback_success_rate=feedback / len(rows),
            median_paired_peak_force_reduction_n=median(row["peak_force_reduction_n"] for row in rows),
        ))
    _write_csv(output / "summary.csv", summary)
    _plot(output / "paired-success.png", summary, specs)


def _plot(path, rows, specs):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    from matplotlib.ticker import PercentFormatter

    figure = Figure(figsize=(4.25 * len(specs), 3.75), layout="constrained")
    FigureCanvasAgg(figure)
    axes = figure.subplots(ncols=len(specs), sharey=True, squeeze=False)[0]
    figure.suptitle("Precision operations under target-estimation error", fontsize=15, fontweight="bold")
    for axis, (task, spec) in zip(axes, specs.items()):
        points = [row for row in rows if row["task"] == task]
        offsets = [row["offset"] for row in points]
        axis.set_title(spec["title"], fontsize=11, fontweight="bold")
        axis.set_xlabel(f"{spec['offset_label']} ({spec['offset_unit']})")
        axis.set_xticks(offsets)
        axis.set_ylim(-0.05, 1.06)
        axis.grid(axis="y", color="#e2e8f0")
        axis.spines[["top", "right"]].set_visible(False)
        for method, style, color in (("baseline", "s--", "#C44E17"), ("feedback", "o-", "#13856E")):
            axis.plot(offsets, [row[f"{method}_success_rate"] for row in points], style,
                      color=color, linewidth=1.6, label=method.capitalize())
    axes[0].set_ylabel("Success per matched scenario")
    axes[0].yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    axes[-1].legend(loc="best", frameon=False)
    figure.savefig(path, dpi=150)
