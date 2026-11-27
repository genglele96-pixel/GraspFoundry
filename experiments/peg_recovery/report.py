"""Summarize peg-insertion success and sampled contact force."""

import csv
from collections import Counter, defaultdict
from math import isfinite, sqrt
from pathlib import Path
from statistics import NormalDist, median, quantiles


METHOD_STYLES = {
    "direct": ("Direct", "#0072B2", "o", "-"),
    "fixed_search": ("Fixed search", "#D55E00", "s", "--"),
    "contact_recovery": ("Contact recovery", "#009E73", "^", "-."),
}

SUMMARY_FIELDS = (
    "method",
    "offset_mm",
    "trials",
    "successes",
    "prep_failed",
    "budget_exhausted",
    "ik_failure",
    "lost_grasp",
    "initial_failures",
    "success_rate",
    "wilson_95_low",
    "wilson_95_high",
    "median_success_steps",
    "median_trial_peak_contact_force_n",
    "max_trial_peak_contact_force_n",
)


def _wilson_interval(successes: int, trials: int) -> tuple[float, float]:
    z = NormalDist().inv_cdf(0.975)
    fraction = successes / trials
    denominator = 1 + z**2 / trials
    center = (fraction + z**2 / (2 * trials)) / denominator
    variance = fraction * (1 - fraction) / trials + z**2 / (4 * trials**2)
    radius = z * sqrt(variance) / denominator
    lower = 0.0 if successes == 0 else center - radius
    upper = 1.0 if successes == trials else center + radius
    return lower, upper


def _summarize(method: str, offset: float, trials: list[dict]) -> dict:
    statuses = Counter(row["status"] for row in trials)
    success_steps = [row["steps"] for row in trials if row["success"]]
    recorded_peaks = (row["peak_force_n"] for row in trials)
    peaks = [peak for peak in recorded_peaks if peak is not None and isfinite(peak)]
    successes = len(success_steps)
    count = len(trials)
    lower, upper = _wilson_interval(successes, count)
    return {
        "method": method,
        "offset_mm": offset,
        "trials": count,
        "successes": successes,
        "prep_failed": statuses["prep_failed"],
        "budget_exhausted": statuses["budget_exhausted"],
        "ik_failure": statuses["ik_failure"],
        "lost_grasp": statuses["lost_grasp"],
        "initial_failures": sum(row["initial_failure"] for row in trials),
        "success_rate": successes / count,
        "wilson_95_low": lower,
        "wilson_95_high": upper,
        "median_success_steps": median(success_steps) if success_steps else None,
        "median_trial_peak_contact_force_n": median(peaks) if peaks else None,
        "max_trial_peak_contact_force_n": max(peaks, default=None),
    }


def _figure_axes(title: str, subtitle: str):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    figure = Figure(figsize=(8, 4.8), layout="constrained")
    FigureCanvasAgg(figure)
    axes = figure.subplots()
    figure.suptitle(title, fontsize=16, fontweight="bold")
    axes.set_title(subtitle, fontsize=10, color="#475569")
    axes.set_axisbelow(True)
    axes.grid(axis="y", color="#E2E8F0")
    axes.spines[["top", "right"]].set_visible(False)
    return figure, axes


def _plot_success(path: Path, summary: list[dict]) -> None:
    from matplotlib.ticker import PercentFormatter

    figure, axes = _figure_axes(
        "Peg insertion success by target offset", "95% Wilson intervals across all assigned trials"
    )
    axes.set_xlabel("Target offset (mm)")
    axes.set_ylabel("Success rate")
    axes.set_ylim(-0.04, 1.04)
    axes.set_yticks([0, 0.25, 0.5, 0.75, 1])
    axes.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))

    for method, (label, color, marker, linestyle) in METHOD_STYLES.items():
        points = [row for row in summary if row["method"] == method]
        if not points:
            continue
        rates = [row["success_rate"] for row in points]
        errors = [
            [row["success_rate"] - row["wilson_95_low"] for row in points],
            [row["wilson_95_high"] - row["success_rate"] for row in points],
        ]
        axes.errorbar(
            [row["offset_mm"] for row in points],
            rates,
            yerr=errors,
            color=color,
            marker=marker,
            linestyle=linestyle,
            capsize=4,
            linewidth=1.7,
            label=label,
        )

    if summary:
        offsets = sorted({row["offset_mm"] for row in summary})
        axes.set_xticks(offsets, [f"{offset:g}" for offset in offsets])
        axes.legend(loc="lower center", bbox_to_anchor=(0.5, -0.30), ncol=3, frameon=False)
    else:
        axes.set_xticks([])
        axes.text(0.5, 0.5, "No trials recorded", ha="center", transform=axes.transAxes)

    figure.savefig(path, dpi=160)


def _paired_force_reductions(rows: list[dict]) -> dict[float, list[float]]:
    peaks = {"fixed_search": {}, "contact_recovery": {}}
    for row in rows:
        method, peak = row["method"], row["peak_force_n"]
        if method in peaks and peak is not None and isfinite(peak):
            peaks[method][row["offset_mm"], row["seed"]] = peak

    fixed, contact = peaks["fixed_search"], peaks["contact_recovery"]
    reductions = defaultdict(list)
    for offset, seed in sorted(fixed.keys() & contact.keys()):
        reductions[offset].append(fixed[offset, seed] - contact[offset, seed])
    return reductions


def _plot_force(path: Path, rows: list[dict]) -> None:
    paired = _paired_force_reductions(rows)
    figure, axes = _figure_axes(
        "Paired differences in peak contact force",
        "Simulated samples summarized by median and interquartile range",
    )
    axes.set_xlabel("Target offset (mm) and matched trial count")
    axes.set_ylabel("Fixed search − contact recovery (N)")
    axes.axhline(0, color="#475569", linestyle="--", linewidth=1)
    offsets = sorted({row["offset_mm"] for row in rows})
    axes.set_xticks(offsets, [f"{offset:g}\nn = {len(paired.get(offset, []))}" for offset in offsets])

    if paired:
        quartiles = [
            quantiles(samples, n=4, method="inclusive") if len(samples) > 1 else samples * 3
            for samples in paired.values()
        ]
        lower, centers, upper = zip(*quartiles)
        errors = [
            [center - bound for center, bound in zip(centers, lower)],
            [bound - center for center, bound in zip(centers, upper)],
        ]
        axes.errorbar(list(paired), centers, yerr=errors, fmt="o", color="#0072B2", capsize=5)
    else:
        axes.set_ylim(-1, 1)
        axes.text(0.5, 0.62, "0 eligible pairs", ha="center", transform=axes.transAxes)

    figure.savefig(path, dpi=160)


def write_report(out_dir: Path, rows: list[dict]) -> None:
    """Write a CSV summary and PNG charts for the provided trial rows."""
    out_dir.mkdir(parents=True, exist_ok=True)
    grouped = {method: defaultdict(list) for method in METHOD_STYLES}
    for row in rows:
        grouped[row["method"]][row["offset_mm"]].append(row)
    summary = [
        _summarize(method, offset, trials)
        for method, offsets in grouped.items()
        for offset, trials in sorted(offsets.items())
    ]
    with (out_dir / "summary.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=SUMMARY_FIELDS)
        writer.writeheader()
        writer.writerows(summary)
    _plot_success(out_dir / "success-vs-offset.png", summary)
    _plot_force(out_dir / "peak-force-vs-offset.png", rows)
