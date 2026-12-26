#!/usr/bin/env python3
"""Reliability and risk-coverage for the two trained decoders.

A device that speaks for someone who cannot must not say a wrong word with
confidence. These are the two standard diagnostics: a reliability diagram, which
asks whether a stated confidence means what it says, and a risk-coverage curve,
which asks whether there is any threshold at which the device could safely speak.

    python3 figs/nv_calibration.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nv_common as C

C.style()
import matplotlib.pyplot as plt

OUT = C.IMG / "nv_calibration.png"
REF = "hardware/design-package"


def main() -> int:
    within = C.load(REF, "results/gaddy_voiced_closed_calibration.json")
    across = C.load(REF, "results/xsession_voiced_hold58_calibration.json")
    runs = [
        (within, "within session, 50 utterances", C.INK, "o"),
        (across, "held-out session, 222 utterances", C.RULE2, "^"),
    ]

    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.8, 4.6))

    # ---- A: reliability -----------------------------------------------------
    ax.plot([0, 1], [0, 1], color="#c3c7cf", lw=1.2, ls="--", zorder=1)
    ax.text(0.62, 0.66, "a confidence that\nmeant what it said", fontsize=8.3,
            color="#9aa0aa", rotation=38, rotation_mode="anchor", ha="center")
    for d, label, colour, mark in runs:
        bins = [b for b in d["reliability_bins"] if b["count"]]
        conf = [b["mean_confidence"] for b in bins]
        acc = [b["mean_accuracy"] for b in bins]
        cnt = [b["count"] for b in bins]
        ax.scatter(conf, acc, s=[26 + 2.6 * c for c in cnt], marker=mark,
                   facecolor="white", edgecolor=colour, lw=1.6, zorder=4, label=label)
        for i, (x, y, c) in enumerate(zip(conf, acc, cnt)):
            if mark == "o":
                off, va, ha = (0, 15), "bottom", "center"
            else:  # the held-out bins sit low and close together: label them on a higher row
                off, va, ha = ((-10, 34), "bottom", "right") if i == 0 else ((15, 1), "center", "left")
            ax.annotate(f"n={c}", (x, y), textcoords="offset points", xytext=off,
                        ha=ha, va=va, fontsize=7.8, color=colour)
        ece = d.get("ece_vs_continuous_accuracy")
        tc = d["temperature_calibration"]
        ax.plot([], [], " ", label=f"    ECE {ece:.3f}, and {tc['heldout_ece_after']:.3f} once temperature-scaled")
    ax.set_xlabel("stated confidence", fontsize=9.5)
    ax.set_ylabel("measured accuracy", fontsize=9.5)
    ax.set_xlim(0, 1.02)
    ax.set_ylim(-0.04, 1.02)
    ax.set_title("A  Reliability. Every bin sits on the floor.", loc="left", fontsize=10.5, pad=10)
    ax.legend(fontsize=8.3, frameon=False, loc="upper left")
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=9)
    ax.grid(color="#eef0f4", lw=0.9)
    ax.set_axisbelow(True)

    # ---- B: risk-coverage ---------------------------------------------------
    for d, label, colour, _ in runs:
        rc = sorted(d["risk_coverage"], key=lambda r: r["coverage"])
        cov = [r["coverage"] for r in rc]
        risk = [r["selective_risk"] for r in rc]
        bx.plot(cov, risk, "-", color=colour, lw=1.9, label=label, zorder=3)
        g = d["heldout_gate"]
        r = g.get("heldout_selective_risk")
        # a NaN risk means the gate answered nothing at all: there is no point to plot
        if r is not None and not (isinstance(r, float) and math.isnan(r)):
            bx.scatter([g["heldout_coverage"]], [r], s=95, marker="X", color=colour, zorder=5)
        else:
            bx.annotate("the within-session gate abstains\non the whole test half, so it has\nno operating point to draw",
                        (0.0, 0.0), textcoords="offset points", xytext=(12, 20),
                        fontsize=8.2, color=C.INK, ha="left")
        # the leftmost point of a risk-coverage curve rests on a single utterance
        tail = min(d["risk_coverage"], key=lambda q: q["coverage"])
        bx.annotate(f"n={tail['n_answered']}", (tail["coverage"], tail["selective_risk"]),
                    textcoords="offset points", xytext=(6, 2), fontsize=8, color=colour)
    bx.axhline(0.30, color=C.DEAD, lw=1.3)
    bx.text(1.0, 0.315, "the risk ceiling the gate was asked to hold, 0.30", color=C.DEAD,
            fontsize=8.6, ha="right", va="bottom")
    bx.text(0.99, 0.47, "X  where the held-out-session gate operates:\nit speaks on 1 utterance in 111, and is wrong",
            fontsize=8.4, color=C.INK3, va="top", ha="right")
    bx.set_xlabel("coverage, the share of utterances the device would speak", fontsize=9.5)
    bx.set_ylabel("selective risk, word error among those spoken", fontsize=9.5)
    bx.set_xlim(-0.02, 1.02)
    bx.set_ylim(0, 1.05)
    bx.set_title("B  No threshold buys safety. Both curves stay near the top.",
                 loc="left", fontsize=10.5, pad=10)
    bx.legend(fontsize=8.3, frameon=False, loc="lower right")
    bx.spines[["top", "right"]].set_visible(False)
    bx.tick_params(labelsize=9)
    bx.grid(color="#eef0f4", lw=0.9)
    bx.set_axisbelow(True)

    fig.tight_layout()
    fig.savefig(OUT, dpi=200, facecolor="white")
    print(f"{OUT}: within ECE {within['ece_vs_continuous_accuracy']:.3f} "
          f"T={within['temperature_calibration']['fitted_temperature']:.1f}; "
          f"across ECE {across['ece_vs_continuous_accuracy']:.3f} "
          f"T={across['temperature_calibration']['fitted_temperature']:.1f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
