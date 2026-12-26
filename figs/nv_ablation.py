#!/usr/bin/env python3
"""The decoding ablation: what moved word error rate and what did not.

All five systems are evaluated on the same corpus (Gaddy and Klein voiced facial
sEMG, open vocabulary) with the same random in-distribution split and the same
decode budget, so the ordering is controlled. The oracle is not a system: it is
Whisper decoding the true log-mel, the ceiling this architecture is reaching for.

    python3 figs/nv_ablation.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nv_common as C

C.style()
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

OUT = C.IMG / "nv_ablation.png"


def main() -> int:
    td5 = C.load("hardware/design-package", "results/emg2whisper_td5_open.results.json")
    base = C.load("hardware/design-package", "results/emg2whisper_open_base.results.json")
    b = td5["baselines"]

    rows = [
        ("Frozen Whisper, no fine-tuning", base["frozen_whisper_pred_wer"], "control", ""),
        ("Character CTC, from scratch", b["ctc_wer"], "", "the route the first year took"),
        ("+ larger decoder (small.en)", b["small_en_decoder_wer"], "worse", "4.4x the decoder"),
        ("End-to-end text objective (base.en)", b["base_en_end_to_end_logrms_wer"], "", "log-RMS frontend, 8 dims"),
        ("+ auxiliary HuBERT-unit head", b["logrms_multitask_wer"], "null", "Δ 0.0005"),
        ("+ TD5 frontend, 40 dims", td5["best_val_pred_wer"], "lever", "Δ 0.227"),
    ]
    oracle = td5["final_oracle_wer"]
    n = td5["n_eval"]

    fig, ax = plt.subplots(figsize=(12.0, 4.5))
    ys = list(range(len(rows)))[::-1]

    ax.axvline(oracle, color=C.RULE2, lw=1.4, ls="--", zorder=1)
    ax.text(oracle + 0.008, len(rows) - 0.35,
            f"oracle, {oracle:.3f}\nWhisper on the true mel",
            color="#9c6b50", fontsize=8.5, va="top")

    for y, (label, wer, kind, note) in zip(ys, rows):
        colour = {"worse": C.DEAD, "null": C.INK3, "lever": C.INK, "control": C.INK3}.get(kind, C.INK2)
        ax.plot([oracle, wer], [y, y], color="#dfe3ea", lw=1.4, zorder=1)
        ax.scatter([wer], [y], s=74, zorder=3, color="white",
                   edgecolor=colour, lw=2.0 if kind == "lever" else 1.4)
        shown = f"{wer:.4f}".rstrip("0") if kind == "null" else f"{wer:.3f}"
        ax.text(wer + 0.012, y, shown, va="center", fontsize=9.5,
                color=colour, fontfamily=C.MONO,
                fontweight="bold" if kind == "lever" else "normal")
        if note:
            ax.text(1.085, y, note, va="center", fontsize=8.5, color=C.INK3)

    # the two interventions on the model that did nothing, and the one on the input that did
    ax.add_patch(FancyArrowPatch((0.634, 2.0), (0.802, 3.0), connectionstyle="arc3,rad=-0.45",
                                 arrowstyle="-|>", mutation_scale=11, lw=1.2, color=C.DEAD, zorder=4))
    ax.add_patch(FancyArrowPatch((0.634, 2.0), (0.6335, 1.0), connectionstyle="arc3,rad=-0.3",
                                 arrowstyle="-|>", mutation_scale=11, lw=1.2, color=C.INK3, zorder=4))
    ax.add_patch(FancyArrowPatch((0.634, 2.0), (0.407, 0.0), connectionstyle="arc3,rad=0.22",
                                 arrowstyle="-|>", mutation_scale=12, lw=1.7, color=C.INK, zorder=4))

    ax.set_yticks(ys)
    ax.set_yticklabels([r[0] for r in rows], fontsize=10)
    ax.set_xlabel("word error rate, open vocabulary, held-out utterances  (lower is better)",
                  fontsize=9.5)
    ax.set_xlim(0.05, 1.12)
    ax.set_ylim(-0.75, len(rows) - 0.25)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.tick_params(labelsize=9)
    ax.grid(axis="x", color="#eef0f4", lw=0.9)
    ax.set_axisbelow(True)
    ax.set_title(f"Same corpus, same split, n = {n} decoded utterances per evaluation",
                 loc="left", fontsize=10.5, color=C.INK3, pad=12)

    fig.tight_layout()
    fig.savefig(OUT, dpi=200, facecolor="white")
    print(f"{OUT}: {len(rows)} systems, oracle {oracle}, best {td5['best_val_pred_wer']}, n={n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
