#!/usr/bin/env python3
"""Render where the variation in per-request energy actually lives.

Reads the board-separation fit and plots the standard deviation attributed
to each level of the design, with each level's share of the total.
No value is typed into this script.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Final

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SRC: Final = Path.home() / "ventures/landauer/results/kaggle_boardsep/board_followups.json"
OUT: Final = Path(__file__).resolve().parent.parent / "img/landauer_var.png"
LABELS: Final = {
    "session": "which session",
    "board": "which physical board",
    "rep": "repeat of the same run",
    "request": "request within a run",
}


def main() -> None:
    fit = json.loads(SRC.read_text())["four_level_fit"]
    sig = fit["sigma_j"]
    share = fit["shares_of_total"]
    keys = sorted(sig, key=lambda k: sig[k])

    fig, ax = plt.subplots(figsize=(7.4, 2.4), dpi=200)
    ys = range(len(keys))
    ax.barh(list(ys), [sig[k] for k in keys], height=0.46, color="0.25")
    for y, k in zip(ys, keys):
        ax.text(sig[k] + 0.09, y, f"{sig[k]:.2f} J   {100 * share[k]:.1f}% of the spread",
                va="center", fontsize=8, family="monospace")

    ax.set_yticks(list(ys))
    ax.set_yticklabels([LABELS.get(k, k) for k in keys], fontsize=9)
    ax.set_xlabel("standard deviation in energy per request (J)", fontsize=9)
    ax.set_xlim(0, max(sig.values()) * 2.45)
    ax.tick_params(labelsize=8)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT, bbox_inches="tight")
    print(f"{OUT}: n={fit['n_observations']} mean={fit['grand_mean_j']:.2f} J levels={keys}")


if __name__ == "__main__":
    main()
