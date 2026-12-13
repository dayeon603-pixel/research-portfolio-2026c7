#!/usr/bin/env python3
"""Render how much of the ideal cooling gain survives each added constraint.

Every value is read from a committed result file along an explicit path, so
no number is typed into this script. Values are gain ratios; the chart shows
them as percent above a uniform allocation.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Final

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

WAFER: Final = Path.home() / "ventures/aegis-wafer"
STEPS: Final = [
    ("the law's ceiling", "results/sweep.json", ("e7_optimal_grading", "peak", "gain")),
    ("one coolant stream, wafer scale", "results/sweep.json",
     ("e7_optimal_grading", "scales", "wafer", "gain")),
    ("with heat spreading sideways", "results/sweep.json", ("e8_conjugate_2d", "gain_2d")),
    ("split into real tiles", "results/asi_wafer.json", ("stacks", "M8", "tile_gain")),
    ("with regulator heat fed back in", "results/asi_vrm_thermal.json",
     ("stacks", "M8", "paths", "K1", "gain")),
    ("and a voltage margin on top", "results/asi_vrm_thermal.json",
     ("stacks", "M8", "paths", "K1", "gain_after_margin_column_5pct")),
]
OUT: Final = Path(__file__).resolve().parent.parent / "img/aegis_ladder.png"


def dig(obj: dict, path: tuple[str, ...]) -> float:
    for k in path:
        obj = obj[k]
    return float(obj)


def main() -> None:
    cache: dict[str, dict] = {}
    rows: list[tuple[str, float]] = []
    for label, rel, path in STEPS:
        cache.setdefault(rel, json.loads((WAFER / rel).read_text()))
        rows.append((label, 100.0 * (dig(cache[rel], path) - 1.0)))

    fig, ax = plt.subplots(figsize=(7.4, 3.3), dpi=200)
    ys = range(len(rows))
    ax.barh(list(ys), [r[1] for r in rows], height=0.5,
            color=["0.15"] + ["0.62"] * (len(rows) - 1))
    for y, (label, pct) in zip(ys, rows):
        ax.text(pct + 0.35, y, f"+{pct:.2f}%", va="center", fontsize=8.5, family="monospace")
    ax.invert_yaxis()
    ax.set_yticks(list(ys))
    ax.set_yticklabels([r[0] for r in rows], fontsize=9)
    ax.set_xlabel("extra power the same cooling can carry, over an even allocation", fontsize=9)
    ax.set_xlim(0, max(r[1] for r in rows) * 1.3)
    ax.tick_params(labelsize=8)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT, bbox_inches="tight")
    print(f"{OUT}: " + ", ".join(f"{l}={p:.2f}" for l, p in rows))


if __name__ == "__main__":
    main()
