#!/usr/bin/env python3
"""Render the SPS attention-freezing result from its own result file.

Reads ``results_curated_n205.json`` and draws the two arm effects and their
differential with a bootstrap interval. No value is typed into this script.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Final

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SRC: Final = Path.home() / "SPS/experiments/G2_attention_freezing/results_curated_n205.json"
OUT: Final = Path(__file__).resolve().parent.parent / "img/sps_g2.png"


def main() -> None:
    a = json.loads(SRC.read_text())["analysis"]["nli_l1"]
    lo, hi = a["delta_ci95"]
    rows = [
        ("Meaning-preserving arm", a["delta_invariance"], None),
        ("Meaning-changing arm", a["delta_contrast"], None),
        ("Differential", a["delta"], (lo, hi)),
    ]
    fig, ax = plt.subplots(figsize=(7.2, 2.5), dpi=200)
    for i, (label, value, ci) in enumerate(rows):
        y = len(rows) - 1 - i
        if ci is not None:
            ax.plot(ci, [y, y], color="black", lw=1.1, solid_capstyle="butt")
            for x in ci:
                ax.plot([x, x], [y - 0.12, y + 0.12], color="black", lw=1.1)
        ax.plot([value], [y], "o", color="black", ms=5.5)
        ax.annotate(f"{value:+.3f}", (value, y), textcoords="offset points",
                    xytext=(0, 9), ha="center", fontsize=8)
    ax.axvline(0.0, color="black", lw=0.8, ls="--")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in reversed(rows)], fontsize=9)
    ax.set_xlabel("change in log response when attention is frozen", fontsize=9)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.tick_params(labelsize=8)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    OUT.parent.mkdir(exist_ok=True)
    fig.savefig(OUT, bbox_inches="tight")
    print(f"{OUT}: n_analysed={a['n_analysed']} delta={a['delta']} ci={a['delta_ci95']}")


if __name__ == "__main__":
    main()
