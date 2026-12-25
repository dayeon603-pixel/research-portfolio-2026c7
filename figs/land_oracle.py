#!/usr/bin/env python3
"""Plot why the specification's acceptance gate cannot be failed or passed.

The gate asks for a rank correlation above 0.9 against a serial replay. This
figure puts the 24 scored cells next to the permutation null and next to the
reference's agreement with itself. Run::

    python3 figs/land_oracle.py
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPORT = Path("/Users/chloekang/ventures/landauer/results/kaggle_oracle/"
              "analysis/adversarial_report.json")
OUT = Path(__file__).resolve().parent.parent / "img" / "land_oracle.png"

INK = "#15161a"
INK3 = "#6b6d76"
WARN = "#b9565b"
BAND = "#eceff4"
POLICY_MARK = {"EQUAL": "o", "FLOPS": "s", "TOKEN": "^"}
CONV_LABEL = {"REPORTED": "reported", "SETTLE_TO_CAUSER": "settle to causer"}


def main() -> int:
    d = json.loads(REPORT.read_text())
    gate = d["acceptance_gate_spearman"]
    need = d["gate_required_reference_reliability"]
    band = d["permutation_null"]["quantile_95_abs"]
    cells = d["cells"]
    refs = {r["convention"]: r for r in d["references"]}
    convs = list(CONV_LABEL)

    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.6, 4.3),
                                 gridspec_kw={"width_ratios": [1.6, 1]})

    ax.axhspan(-band, band, color=BAND, zorder=0)
    ax.axhline(gate, color=WARN, lw=1.3)
    ax.text(len(convs) - 0.47, gate + 0.02, f"the gate, {gate}", color=WARN,
            fontsize=9, va="bottom", ha="right")
    for i, conv in enumerate(convs):
        here = [c for c in cells if c["convention"] == conv]
        ceil = here[0]["rank_attenuation_ceiling"]
        ax.plot([i - 0.33, i + 0.33], [ceil, ceil], color=INK3, ls="--", lw=1.2)
        ax.text(i + 0.35, ceil, f"{ceil:.2f}", color=INK3, fontsize=8.5,
                va="center", fontfamily="monospace")
        rng = np.random.default_rng(7)
        for pol, mark in POLICY_MARK.items():
            pts = [c["spearman_mean"] for c in here if c["policy"] == pol]
            xs = i + rng.uniform(-0.26, 0.26, len(pts))
            ax.scatter(xs, pts, s=42, marker=mark, facecolor="white",
                       edgecolor=INK, lw=1.2, zorder=3,
                       label=pol.lower() if i == 0 else None)
    ax.text(-0.5, -band + 0.03, "what shuffling alone produces, 95 % of the time",
            fontsize=8.5, color=INK3, va="bottom")
    ax.set_xticks(range(len(convs)))
    ax.set_xticklabels([CONV_LABEL[c] for c in convs], fontsize=10)
    ax.set_ylabel("rank correlation with the serial reference", fontsize=10)
    ax.set_ylim(-0.75, 1.02)
    ax.set_xlim(-0.55, len(convs) - 0.45)
    ax.set_title(f"A  all {len(cells)} scored cells, against the gate and the null",
                 fontsize=11, loc="left", color=INK, pad=24)
    ax.legend(fontsize=8.5, ncol=3, frameon=False, loc="lower left",
              bbox_to_anchor=(0, 1.0, 1, 0.1), title=None)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=9)

    bx.axhline(need, color=WARN, lw=1.3)
    bx.text(len(convs) - 0.47, need + 0.03, f"needed for the gate, {need}",
            color=WARN, fontsize=9, va="bottom", ha="right")
    bx.axhline(0, color="#c9ccd4", lw=1)
    for i, conv in enumerate(convs):
        pw = refs[conv]["self_agreement"]["pairwise_spearman"]
        rng = np.random.default_rng(11)
        bx.scatter(i + rng.uniform(-0.2, 0.2, len(pw)), pw, s=34,
                   facecolor="white", edgecolor=INK3, lw=1.1, zorder=3)
        m = refs[conv]["self_agreement"]["pairwise_mean"]
        bx.plot([i - 0.3, i + 0.3], [m, m], color=INK, lw=2.2, zorder=4)
        bx.text(i, -0.95, f"mean {m:+.3f}", ha="center", fontsize=8.5,
                color=INK, fontfamily="monospace")
    bx.set_xticks(range(len(convs)))
    bx.set_xticklabels([CONV_LABEL[c] for c in convs], fontsize=10)
    bx.set_ylabel("the reference against itself", fontsize=10)
    bx.set_ylim(-1.05, 1.05)
    bx.set_xlim(-0.55, len(convs) - 0.45)
    bx.set_title("B  every pair of the reference's own five repeats",
                 fontsize=11, loc="left", color=INK, pad=24)
    bx.spines[["top", "right"]].set_visible(False)
    bx.tick_params(labelsize=9)

    fig.tight_layout()
    fig.savefig(OUT, dpi=200, facecolor="white")
    cleared = sum(abs(c["spearman_mean"]) > band for c in cells)
    print(f"{OUT}: {len(cells)} cells, {cleared} clear the permutation null, "
          f"gate {gate}, needs reference reliability {need}, "
          f"reported reference pairwise mean "
          f"{refs['REPORTED']['self_agreement']['pairwise_mean']:+.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
