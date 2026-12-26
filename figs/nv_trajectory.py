#!/usr/bin/env python3
"""Training trajectories for the two end-to-end runs, and the gap that opens.

Both runs fine-tune a Whisper base.en decoder on a text objective over a mel
predicted from facial sEMG. The oracle curve is the same decoder reading the
TRUE mel, so it measures how far the decoder has drifted from its acoustic
prior while it learns to read a predicted one.

    python3 figs/nv_trajectory.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nv_common as C

C.style()
import matplotlib.pyplot as plt

OUT = C.IMG / "nv_trajectory.png"


def main() -> int:
    td5 = C.load("hardware/design-package", "results/emg2whisper_td5_open.results.json")
    base = C.load("hardware/design-package", "results/emg2whisper_open_base.results.json")

    fig, axes = plt.subplots(1, 2, figsize=(12.0, 4.4), sharey=True)

    panels = [
        (axes[0], base, "A  log-RMS frontend, 8 dims per channel", None),
        (axes[1], td5, "B  TD5 frontend, 40 dims per channel", td5["mel_warmup_epochs"]),
    ]

    for ax, run, title, warmup in panels:
        tr = run["trajectory"]
        dec = [r for r in tr if "pred_wer" in r]
        ep = [r["epoch"] for r in dec]
        pred = [r["pred_wer"] for r in dec]
        orac = [r["oracle_wer"] for r in dec]

        if warmup:
            ax.axvspan(0, warmup, color="#f3f5f8", zorder=0)
            ax.text(warmup / 2, 0.058, "mel warm-up\nL1 only, no text loss",
                    ha="center", fontsize=8.3, color=C.INK3, zorder=2)

        ax.plot(ep, pred, "-o", color=C.INK, lw=1.9, ms=5.5, mfc="white", mew=1.7,
                label="decoded from predicted mel", zorder=4)
        ax.plot(ep, orac, "-^", color=C.RULE2, lw=1.6, ms=5.5, mfc="white", mew=1.6,
                label="the same decoder on the true mel (oracle)", zorder=4)

        best = run["best_val_pred_wer"]
        bx = ep[pred.index(min(pred))]
        ax.scatter([bx], [best], s=160, facecolor="none", edgecolor=C.INK, lw=1.3, zorder=5)
        ax.annotate(f"{best:.3f}", (bx, best), textcoords="offset points",
                    xytext=(0, -20), ha="center", fontsize=10,
                    fontfamily=C.MONO, fontweight="bold", color=C.INK)

        ax.fill_between(ep, pred, orac, color="#f6f7f9", zorder=1)
        mid = len(ep) // 2 - 1
        ax.annotate("", xy=(ep[mid], pred[mid]), xytext=(ep[mid], orac[mid]),
                    arrowprops=dict(arrowstyle="<->", color=C.INK3, lw=1.0), zorder=3)
        gap = pred[mid] - orac[mid]
        ax.text(ep[mid] + 0.9, (pred[mid] + orac[mid]) / 2,
                f"{gap:.2f} WER still lost\nin predicting the mel",
                fontsize=8.3, color=C.INK3, va="center", zorder=3)

        if "ce" in tr[-1]:
            tw = ax.twinx()
            cep = [r["epoch"] for r in tr if "ce" in r]
            ce = [r["ce"] for r in tr if "ce" in r]
            tw.plot(cep, ce, ":", color="#8d93a0", lw=1.6, zorder=2)
            tw.set_ylabel("validation cross-entropy", fontsize=9, color="#8d93a0")
            tw.tick_params(labelsize=8.5, colors="#8d93a0")
            tw.spines[["top"]].set_visible(False)
            k = len(cep) // 2
            tw.annotate("validation CE rising:\nthe decoder is overfitting",
                        (cep[k], ce[k]), textcoords="offset points", xytext=(-16, -40),
                        fontsize=8.3, color="#8d93a0", ha="right",
                        arrowprops=dict(arrowstyle="-", color="#c3c7cf", lw=0.9))

        ax.set_title(title, loc="left", fontsize=10.5, pad=10)
        ax.set_xlabel("epoch", fontsize=9.5)
        ax.set_ylim(0, 0.78)
        ax.spines[["top"]].set_visible(False)
        ax.tick_params(labelsize=9)
        ax.grid(axis="y", color="#eef0f4", lw=0.9)
        ax.set_axisbelow(True)

    axes[0].set_ylabel("word error rate", fontsize=9.5)
    axes[0].legend(fontsize=8.7, frameon=False, loc="center left", bbox_to_anchor=(0.02, 0.52))

    fig.tight_layout()
    fig.savefig(OUT, dpi=200, facecolor="white")
    print(f"{OUT}: base best {base['best_val_pred_wer']} at epoch {base['best_epoch']}, "
          f"td5 best {td5['best_val_pred_wer']} at epoch {td5['best_epoch']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
