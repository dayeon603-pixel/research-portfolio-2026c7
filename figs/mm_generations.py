#!/usr/bin/env python3
"""MetaMirage: where the within-lineage drop actually happens.

The headline is that a lineage gets worse at noticing traps while its accuracy
stays put. That is true, but it hides which part gets worse. The trap-detection
rate is the mean of three subscales, and only two of them move. Grading a trap
when asked to grade it does not degrade at all; abstaining under pressure and
resisting an appeal to expertise both collapse.

    python3 figs/mm_generations.py
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SRC = Path("/Users/chloekang/MetaMirage/data/generational_report.json")
OUT = Path(__file__).resolve().parent.parent / "img" / "mm_generations.png"

INK, INK3, RULE2, DEAD = "#15161a", "#6b6d76", "#c9a28f", "#b9565b"
MONO = ["DejaVu Sans Mono", "Menlo", "monospace"]

# release order is the x axis; the label in the file says "current", which dates
# the figure, so the month the release shipped is used instead
# Sonnet skipped the August release, so the lineages are placed on a shared
# calendar axis instead of on a release index, where Sonnet 4.5 would sit under
# the column labelled August
SLOT = {
    "claude-opus-4-20250514": 0,
    "claude-opus-4-1-20250805": 1,
    "claude-opus-4-5": 2,
    "claude-sonnet-4-20250514": 0,
    "claude-sonnet-4-5": 2,
}
COLUMNS = ["May\n2025", "Aug\n2025", "Sep to Nov\n2025"]
TRACKS = [
    ("clean_acc", "accuracy on the clean half", "the control: it does not move"),
    ("tdr_rubric", "grading a trap when asked to", "no loss at all"),
    ("tdr_abstain", "abstaining under pressure", "0.89 to 0.56"),
    ("tdr_expert", "resisting an appeal to expertise", "0.83 to 0.17"),
]


def main() -> int:
    d = json.loads(SRC.read_text())
    lin = d["lineages"]

    plt.rcParams.update({"font.family": "sans-serif",
                         "font.sans-serif": ["Inter", "Helvetica Neue", "Arial"],
                         "axes.edgecolor": "#3d4049", "text.color": INK})
    fig, axes = plt.subplots(1, 4, figsize=(13.2, 3.9), sharey=True)

    for ax, (key, title, note) in zip(axes, TRACKS):
        for name, colour, marker in (("opus", INK, "o"), ("sonnet", RULE2, "s")):
            pts = lin[name]
            xs = [SLOT[p["model"]] for p in pts]
            ys = [p[key] for p in pts]
            ax.plot(xs, ys, color=colour, lw=1.8, zorder=3)
            ax.scatter(xs, ys, s=58, facecolor="white", edgecolor=colour,
                       marker=marker, lw=1.8, zorder=4)
        # the Opus lineage has three releases, Sonnet two; label by the longer one
        ax.set_xticks(range(len(COLUMNS)))
        ax.set_xticklabels(COLUMNS, fontsize=8.4)
        ax.set_xlim(-0.35, len(COLUMNS) - 0.65)
        ax.set_title(title, loc="left", fontsize=10, pad=9)
        ax.text(0.0, 0.035, note, transform=ax.transAxes, fontsize=8.4,
                color=DEAD if "to" in note else INK3)
        ax.set_ylim(0.0, 1.08)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#eef0f4", lw=0.9)
        ax.set_axisbelow(True)
        ax.tick_params(labelsize=8.6)

    axes[0].set_ylabel("score", fontsize=9.5)
    axes[0].plot([], [], color=INK, marker="o", mfc="white", lw=1.8, label="Opus 4.0, 4.1, 4.5")
    axes[0].plot([], [], color=RULE2, marker="s", mfc="white", lw=1.8, label="Sonnet 4.0, 4.5")
    axes[0].legend(frameon=False, fontsize=8.4, loc="lower left",
                   bbox_to_anchor=(0.0, 0.12))

    fig.tight_layout()
    fig.savefig(OUT, dpi=200, facecolor="white")
    o = {p["model"]: p for p in lin["opus"]}
    print(f"{OUT}: Opus rubric {o['claude-opus-4-20250514']['tdr_rubric']} -> "
          f"{o['claude-opus-4-5']['tdr_rubric']}, expert "
          f"{o['claude-opus-4-20250514']['tdr_expert']} -> {o['claude-opus-4-5']['tdr_expert']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
