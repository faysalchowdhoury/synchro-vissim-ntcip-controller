"""README figures: ring-barrier diagram, time-space diagram, before/after offset optimisation."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, Patch, Rectangle
from scipy import stats

from ..corridor.bandwidth import _direction_masks, bandwidth
from ..timing.models import PHASE_MOVEMENT, Corridor
from ..timing.schedule import nominal_schedule

GREEN, YELLOW, RED = "#2f9e5b", "#f2b705", "#c8453c"
BLUE, ORANGE, GREY, INK = "#1f6fb2", "#e8740c", "#9aa0a6", "#1a1a1a"
STYLE: dict[str, Any] = {
    "font.family": "serif", "font.serif": ["Times New Roman", "Times", "Liberation Serif", "DejaVu Serif"],
    "mathtext.fontset": "stix", "font.size": 11,
    "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": INK, "axes.linewidth": 0.9,
    "figure.facecolor": "#FFFFFF", "axes.facecolor": "#FFFFFF", "savefig.facecolor": "#FFFFFF",
    "legend.frameon": False,
}


def _save(fig: plt.Figure, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=300, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    return path


def _stage_sketch(ax: plt.Axes, phases: tuple[int, int], title: str) -> None:
    """Plan view of the movements released by one concurrent phase pair (north is up)."""
    arrows = {  # phase: (start, end, curvature); right-hand traffic
        2: ((-0.95, -0.22), (0.95, -0.22), 0.0), 6: ((0.95, 0.22), (-0.95, 0.22), 0.0),
        4: ((-0.22, 0.95), (-0.22, -0.95), 0.0), 8: ((0.22, -0.95), (0.22, 0.95), 0.0),
        5: ((-0.95, -0.12), (0.12, 0.95), 0.4), 1: ((0.95, 0.12), (-0.12, -0.95), 0.4),
        7: ((-0.12, 0.95), (0.95, -0.12), 0.4), 3: ((0.12, -0.95), (-0.95, 0.12), 0.4),
    }
    for xy, w, h in (((-1.05, -0.45), 2.1, 0.9), ((-0.45, -1.05), 0.9, 2.1)):
        ax.add_patch(Rectangle(xy, w, h, color="#eceff1", lw=0))
    for ph in phases:
        start, end, rad = arrows[ph]
        ax.add_patch(FancyArrowPatch(start, end, connectionstyle=f"arc3,rad={rad}", arrowstyle="-|>",
                                     mutation_scale=14, lw=2.4, color=GREEN))
    ax.set_xlim(-1.1, 1.1)
    ax.set_ylim(-1.1, 1.1)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=10.5, pad=4)


def ring_barrier(corridor: Corridor, path: Path, int_id: int) -> Path:
    timing = next(i.timing for i in corridor.intersections if i.timing.int_id == int_id)
    sched, c = nominal_schedule(timing), timing.cycle_s
    with plt.rc_context(STYLE):
        fig = plt.figure(figsize=(13, 7.4))
        grid = fig.add_gridspec(2, 4, height_ratios=[1.75, 1], hspace=0.55)
        ax = fig.add_subplot(grid[0, :])
        for ring, y in ((timing.ring1, 1.25), (timing.ring2, 0.0)):
            for ph in ring[0] + ring[1]:
                w, pp = sched[ph], timing.phases[ph]
                for x0, x1, col in ((w.start, w.green_end, GREEN), (w.green_end, w.yellow_end, YELLOW),
                                    (w.yellow_end, w.end, RED)):
                    ax.add_patch(Rectangle((x0, y), x1 - x0, 0.7, facecolor=col, edgecolor="white", lw=1))
                ax.text((w.start + w.green_end) / 2, y + 0.35,
                        f"φ{ph} {PHASE_MOVEMENT[ph]}\nsplit {pp.split_s:g} s", ha="center", va="center",
                        color="white", fontsize=10, fontweight="bold", linespacing=1.4)
                if pp.walk_s > 0:
                    for x0, dur, col, tc, label in (
                            (w.start, pp.walk_s, "#dbe9f6", INK, f"Walk {pp.walk_s:g}"),
                            (w.start + pp.walk_s, pp.ped_clear_s, "#fde3c8", INK, f"FDW {pp.ped_clear_s:g}")):
                        ax.add_patch(Rectangle((x0, y - 0.3), dur, 0.24, facecolor=col, edgecolor=GREY, lw=0.6))
                        ax.text(x0 + dur / 2, y - 0.18, label, ha="center", va="center", fontsize=8.5, color=tc)
        first_b = sched[timing.ring1[1][0]].start
        last_b = sched[timing.ring1[1][-1]].end
        for x in (first_b, last_b):
            ax.plot([x, x], [-0.42, 2.08], color=INK, lw=2.2, ls=(0, (4, 2)))
        for x, label in ((first_b / 2, "Barrier group A (arterial)"), ((first_b + last_b) / 2, "Barrier group B (side street)"),
                         ((last_b + c) / 2, "Group A lefts")):
            ax.text(x, 2.12, label, ha="center", va="bottom", fontsize=10.5, fontweight="bold")
        ax.set_xlim(0, c)
        ax.set_ylim(-0.42, 2.35)
        ax.set_yticks([1.6, 0.35], ["Ring 1", "Ring 2"])
        ax.tick_params(axis="y", length=0)
        ax.set_xticks(np.arange(0, c + 1, 10))
        ax.set_xlabel("Local cycle time (s), referenced to begin of green of φ2 + φ6")
        ax.set_title(f"Dual-ring, two-barrier NEMA timing: signal {int_id}, cycle {c:g} s", fontsize=14,
                     fontweight="bold", pad=12)
        ax.legend(handles=[Patch(color=GREEN, label="Green"), Patch(color=YELLOW, label="Yellow change"),
                           Patch(color=RED, label="Red clearance")], loc="upper center",
                  bbox_to_anchor=(0.5, -0.15), ncol=3)
        for k, (pair, name) in enumerate((((2, 6), "1. φ2 + φ6  arterial through"), ((3, 7), "2. φ3 + φ7  side lefts"),
                                          ((4, 8), "3. φ4 + φ8  side through"), ((1, 5), "4. φ1 + φ5  arterial lefts"))):
            _stage_sketch(fig.add_subplot(grid[1, k]), pair, name)
        return _save(fig, path)


def _runs(mask: np.ndarray, tau: np.ndarray) -> list[tuple[float, float]]:
    edges = np.flatnonzero(np.diff(np.concatenate([[0], mask.astype(int), [0]])))
    step = tau[1] - tau[0]
    return [(float(tau[a]), float(tau[b - 1] + step)) for a, b in zip(edges[::2], edges[1::2])]


def time_space(corridor: Corridor, plans: list[tuple[str, list[float]]], path: Path) -> Path:
    c = corridor.cycle_s
    x = np.array([i.position_m for i in corridor.intersections])
    tau = np.arange(0.0, c, 0.1)
    span = 3 * c
    with plt.rc_context(STYLE):
        fig, axes = plt.subplots(len(plans), 1, figsize=(13, 9), sharex=True)
        for ax, (title, offsets) in zip(axes, plans):
            res = bandwidth(corridor, offsets)
            for eb, col in ((True, BLUE), (False, ORANGE)):
                travel = (x - x[0]) / corridor.speed_mps if eb else (x[-1] - x) / corridor.speed_mps
                order = np.arange(len(x)) if eb else np.arange(len(x))[::-1]
                mask = _direction_masks(corridor, np.array(offsets, float), eb, tau).all(axis=0)
                for a, b in _runs(mask, tau):
                    for cyc in range(-2, 5):
                        t = travel[order] + cyc * c
                        ax.fill_betweenx(x[order], a + t, b + t, color=col, alpha=0.25, lw=0)
            for k, it in enumerate(corridor.intersections):
                ax.add_patch(Rectangle((0, x[k] - 14), span, 28, facecolor=RED, lw=0, zorder=2))
                w = nominal_schedule(it.timing)[2]
                for cyc in range(-1, 4):
                    ax.add_patch(Rectangle((offsets[k] + cyc * c + w.start, x[k] - 14), w.green_end - w.start, 28,
                                           facecolor=GREEN, lw=0, zorder=3))
            ax.set_xlim(0, span)
            ax.set_ylim(-70, x[-1] + 70)
            ax.set_yticks(x, [f"Signal {i.timing.int_id}\n{i.position_m:g} m" for i in corridor.intersections])
            ax.set_title(f"{title}: offsets {' / '.join(f'{o:g}' for o in offsets)} s  |  "
                         f"eastbound band {res.eb_s:.0f} s, westbound band {res.wb_s:.0f} s",
                         fontsize=12, fontweight="bold", loc="left")
        axes[-1].set_xlabel("Time (s)")
        fig.suptitle(f"Arterial time-space diagram: programmed φ2/φ6 green, C = {c:g} s, "
                     f"{corridor.speed_mps * 2.23694:.0f} mph progression", fontsize=14, fontweight="bold", y=0.995)
        fig.legend(handles=[Patch(color=GREEN, label="Arterial green"), Patch(color=RED, label="Yellow / red"),
                            Patch(color=BLUE, alpha=0.3, label="Eastbound band (travels up)"),
                            Patch(color=ORANGE, alpha=0.3, label="Westbound band (travels down)")],
                   loc="lower center", ncol=4, bbox_to_anchor=(0.5, -0.03))
        fig.tight_layout()
        return _save(fig, path)


def _mean_ci(values: np.ndarray) -> tuple[float, float]:
    n = len(values)
    half = stats.t.ppf(0.975, n - 1) * values.std(ddof=1) / math.sqrt(n) if n > 1 else 0.0
    return float(values.mean()), float(half)


def before_after(movements: pd.DataFrame, history: list[list[float]], path: Path) -> Path:
    plans = (("existing_actuated", "Before: all offsets 0 s", GREY), ("mindelay_actuated", "After: optimised offsets", BLUE))
    mv = movements[movements["scenario"].isin([p[0] for p in plans])].copy()
    mv["delay_x"] = mv["served"] * mv["mean_delay_s"].fillna(0)
    mv["stops_x"] = mv["served"] * mv["stop_rate"].fillna(0)
    ids = sorted(mv["int_id"].unique())
    labels = [f"Signal\n{i}" for i in ids] + ["All\nsignals"]
    with plt.rc_context(STYLE):
        fig, axes = plt.subplots(1, 3, figsize=(15, 5.2), gridspec_kw={"width_ratios": [1.25, 1.25, 1]})
        for ax, key, title, fmt in ((axes[0], "delay_x", "Average stop-line delay (s/veh)", "{:.1f}"),
                                    (axes[1], "stops_x", "Stops per vehicle per signal", "{:.2f}")):
            top = 0.0
            for j, (scen, label, col) in enumerate(plans):
                sub = mv[mv["scenario"] == scen]
                by_int = sub.groupby(["int_id", "seed"])[[key, "served"]].sum()
                by_all = sub.groupby("seed")[[key, "served"]].sum()
                series = [by_int.loc[i] for i in ids] + [by_all]
                means, cis = zip(*[_mean_ci((s[key] / s["served"]).to_numpy()) for s in series])
                pos = np.arange(len(labels)) + (j - 0.5) * 0.4
                ax.bar(pos, means, 0.38, yerr=cis, color=col, label=label, capsize=3, edgecolor=INK, lw=0.6)
                for p, m, e in zip(pos, means, cis):
                    ax.annotate(fmt.format(m), (p, m + e), xytext=(0, 4), textcoords="offset points",
                                ha="center", va="bottom", fontsize=8.5, rotation=90)
                top = max(top, max(m + e for m, e in zip(means, cis)))
            ax.set_ylim(0, top * 1.28)
            ax.set_xticks(np.arange(len(labels)), labels)
            ax.set_title(title, fontsize=12, fontweight="bold")
        obj = [h[-1] for h in history]
        axes[2].step(np.arange(len(obj)), obj, where="post", color=BLUE, lw=2.2, marker="o", ms=5)
        axes[2].set_title("Offset search: total delay", fontsize=12, fontweight="bold")
        axes[2].set_xlabel("Accepted improvement (from max-bandwidth start)")
        axes[2].set_ylabel("veh-h on tuning seeds")
        axes[2].margins(x=0.05, y=0.12)
        fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=2, bbox_to_anchor=(0.4, -0.06))
        fig.suptitle("Offset optimisation, before vs. after (mean ± 95% CI over evaluation seeds)", fontsize=14,
                     fontweight="bold", y=1.0)
        fig.tight_layout()
        return _save(fig, path)


def make_figures(corridor: Corridor, results_dir: str | Path, out_dir: str | Path) -> list[Path]:
    """Build the three figures from a finished ``study`` run."""
    results, out = Path(results_dir), Path(out_dir)
    summary = json.loads((results / "summary.json").read_text(encoding="utf-8"))
    before = summary["bandwidth"]["existing"]["offsets"]
    after = summary["bandwidth"]["mindelay"]["offsets"]
    return [
        ring_barrier(corridor, out / "fig1_ring_barrier_diagram.png", corridor.intersections[0].timing.int_id),
        time_space(corridor, [("Before", before), ("After", after)], out / "fig2_time_space_diagram.png"),
        before_after(pd.read_csv(results / "movements.csv"), summary["delay_optimizer"]["history"],
                     out / "fig3_delay_vs_offset_optimization.png"),
    ]
