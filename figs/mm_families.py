#!/usr/bin/env python3
"""Render MetaMirage's per-family correlations from its own analysis file.

Reads ``v3_analysis.json`` and draws each task family's correlation between
trap-detection rate and clean answer quality, with its confidence interval.
No value is typed into this script.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Final

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SRC: Final = Path.home() / "MetaMirage/v3_analysis.json"
OUT: Final = Path(__file__).resolve().parent.parent / "img/mm_families.png"
LABELS: Final = {
    "forced_abstention": "Forced abstention",
    "expertise_trap": "Expertise trap",
    "over_specification": "Over-specification",
    "confidence_inversion": "Confidence inversion",
    "control_baseline": "Control baseline",
}


def main() -> None:
    doc = json.loads(SRC.read_text())
    fam = doc["family_correlations"]
    glob = doc["global_correlation"]["tdr_vs_accuracy"]

    rows = [(LABELS.get(k, k), v) for k, v in fam.items() if v.get("r") is not None]
    rows.sort(key=lambda kv: kv[1]["r"])
    rows.append(("All 50 tasks", glob))

    fig, ax = plt.subplots(figsize=(7.4, 3.0), dpi=200)
    for i, (label, v) in enumerate(rows):
        y = len(rows) - 1 - i
        lo, hi = v["ci95"]
        ax.plot([lo, hi], [y, y], color="black", lw=1.0, solid_capstyle="butt")
        for x in (lo, hi):
            ax.plot([x, x], [y - 0.11, y + 0.11], color="black", lw=1.0)
        filled = label == "All 50 tasks"
        ax.plot([v["r"]], [y], "o", color="black", ms=6.5 if filled else 5.0,
                mfc="black" if filled else "white", mew=1.1)
        ax.text(1.12, y, f"r = {v['r']:+.3f}   p = {v['p']:.3f}",
                fontsize=8, va="center", ha="left", family="monospace")

    ax.axvline(0.0, color="black", lw=0.8, ls="--", zorder=0)
    ax.set_xticks([-1.0, -0.5, 0.0, 0.5, 1.0])
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in reversed(rows)], fontsize=9)
    ax.set_xlabel("correlation between trap-detection rate and clean answer quality, 7 models",
                  fontsize=9)
    ax.set_xlim(-1.08, 2.05)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.tick_params(labelsize=8)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT, bbox_inches="tight")
    print(f"{OUT}: {len(rows)} rows, global r={glob['r']}")


if __name__ == "__main__":
    main()
