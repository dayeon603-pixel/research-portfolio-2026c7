#!/usr/bin/env python3
"""Three independent levers against the same floor, and none of them moves it.

Each panel is a separate study on the same single-speaker corpus. Together they
say the limit is data scale, and not the regularisation, the modality or the
adaptation recipe. Bars are 95 percent bootstrap intervals on word error rate.

    python3 figs/nv_floor.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nv_common as C

C.style()
import matplotlib.pyplot as plt

OUT = C.IMG / "nv_floor.png"
REF = "hardware/design-package"


def main() -> int:
    base = C.load_file("checkpoints/gaddy_voiced_closed_base.results.json")
    repeat = C.load(REF, "results/gaddy_voiced_closed_fixed.json")
    xv = C.load(REF, "results/xsession_voiced_hold58.results.json")
    xs = C.load(REF, "results/xsession_silent_hold58.results.json")
    full = C.load(REF, "results/adapt_voiced_hold58.json")
    head = C.load(REF, "results/adapt_voiced_hold58_headonly.json")

    fig, (ax, bx, cx) = plt.subplots(1, 3, figsize=(13.2, 4.3),
                                     gridspec_kw={"width_ratios": [1, 0.82, 1.25]})

    # ---- A  regularisation --------------------------------------------------
    rows = [
        ("light, run 1", repeat["val_wer"], repeat["ci95"], ""),
        ("light, run 2", base["val_wer"], base["ci95"], "both fit the training set"),
        ("heavy: dropout 0.25\n+ augmentation", 1.0, None, "never fits, stopped at epoch 46"),
    ]
    for i, (lab, wer, ci, note) in enumerate(rows):
        colour = C.INK if ci else C.DEAD
        if ci:
            ax.plot([ci[0], ci[1]], [i, i], color=colour, lw=2.4, solid_capstyle="butt")
        ax.scatter([wer], [i], s=78, facecolor="white", edgecolor=colour, lw=1.8, zorder=4)
        ax.text(wer, i + 0.26, f"{wer:.3f}", ha="center", fontsize=9.5,
                fontfamily=C.MONO, color=colour)
        ax.text(0.785, i - 0.28, note, fontsize=8.2, color=C.INK3, va="top")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows], fontsize=9)
    ax.set_xlim(0.78, 1.04)
    ax.set_ylim(-0.6, len(rows) - 0.3)
    ax.set_title("A  More regularisation made it worse.", loc="left", fontsize=10, pad=10)
    ax.set_xlabel(f"word error rate, {base['n_val']} held-out utterances", fontsize=9)

    # ---- B  modality --------------------------------------------------------
    mods = [("voiced sEMG", xv["cross_session_wer"], xv["ci95"]),
            ("silent sEMG", xs["cross_session_wer"], xs["ci95"])]
    for i, (lab, wer, ci) in enumerate(mods):
        bx.plot([ci[0], ci[1]], [i, i], color=C.INK, lw=2.4, solid_capstyle="butt")
        bx.scatter([wer], [i], s=78, facecolor="white", edgecolor=C.INK, lw=1.8, zorder=4)
        bx.text(wer, i + 0.24, f"{wer:.3f}", ha="center", fontsize=9.5,
                fontfamily=C.MONO, color=C.INK)
    bx.set_yticks([0, 1])
    bx.set_yticklabels([m[0] for m in mods], fontsize=9)
    bx.set_xlim(0.9585, 0.9925)
    bx.set_xticks([0.96, 0.97, 0.98, 0.99])
    bx.set_ylim(-0.75, 1.42)
    bx.text(0.9602, -0.42, "the two intervals overlap almost entirely,\nso speaking aloud or not changes nothing here",
            fontsize=8.2, color=C.INK3, va="center")
    bx.set_title("B  Silence is not the barrier.", loc="left", fontsize=10, pad=10)
    bx.set_xlabel(f"word error rate on one unseen session, n = {xv['n_test']}", fontsize=9)

    # ---- C  adaptation ------------------------------------------------------
    for d, lab, colour, mark in ((full, "full fine-tune", C.DEAD, "o"),
                                 (head, "head-only", C.INK, "s")):
        ks = [s["k"] for s in d["sweep"]]
        wer = [s["test_wer"] for s in d["sweep"]]
        lo = [s["test_wer"] - s["ci95"][0] for s in d["sweep"]]
        hi = [s["ci95"][1] - s["test_wer"] for s in d["sweep"]]
        cx.errorbar(ks, wer, yerr=[lo, hi], fmt=f"-{mark}", color=colour, lw=1.7,
                    ms=6, mfc="white", mew=1.7, capsize=3, label=lab, zorder=3)
    k0 = full["base_wer_k0"]
    cx.axhline(k0, color=C.INK3, ls="--", lw=1.2, zorder=1)
    cx.text(40, k0 - 0.0016, "no adaptation at all  ", ha="right", va="top",
            fontsize=8.4, color=C.INK3)
    cx.set_xticks([s["k"] for s in full["sweep"]])
    cx.set_xlabel("utterances from the unseen session used to adapt", fontsize=9)
    cx.set_ylabel("word error rate on the held-out 182", fontsize=9)
    cx.legend(fontsize=8.5, frameon=False, loc="upper right")
    cx.set_title("C  Adapting on the new session does not help either.",
                 loc="left", fontsize=10, pad=10)

    for a in (ax, bx, cx):
        a.spines[["top", "right"]].set_visible(False)
        a.tick_params(labelsize=8.5)
        a.grid(axis="x" if a is not cx else "y", color="#eef0f4", lw=0.9)
        a.set_axisbelow(True)
    for a in (ax, bx):
        a.tick_params(axis="y", length=0)
        a.spines[["left"]].set_visible(False)

    fig.tight_layout()
    fig.savefig(OUT, dpi=200, facecolor="white")
    print(f"{OUT}: reg {base['val_wer']:.3f} vs 1.000; voiced {xv['cross_session_wer']:.3f} "
          f"silent {xs['cross_session_wer']:.3f}; adapt k0 {k0:.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
