#!/usr/bin/env python3
"""Render NeuroSwarm's closed-loop trace as a three-panel time figure.

Reads the recorded primary-setting trace (five-window vote, five-window hold)
and draws the muscle envelope, the decoder's per-window output against the
intended command, and the resulting swarm fill, all on one time axis.
No value is typed into this script.
"""
from __future__ import annotations

from pathlib import Path
from typing import Final

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

SRC: Final = Path.home() / "ventures/neuroswarm/docs/data/i1_trace_demo.npz"
OUT: Final = Path(__file__).resolve().parent.parent / "img/ns_trace.png"


def main() -> None:
    d = np.load(SRC, allow_pickle=True)
    names = [str(s) for s in d["token_names"]]
    t = d["win_end_s"].astype(float)
    mav = d["emg_mav_mV"].astype(float)
    true_lab = d["true_label"].astype(int)
    raw = d["raw_token"].astype(int)
    voted = d["voted_token"].astype(int)
    ft = d["frame_t_s"].astype(float)
    fill = d["frame_fill"].astype(float)
    onset_w = d["command_onset_win"].astype(int)

    t_max = float(min(t[-1], ft[-1]))
    w = t <= t_max
    f = ft <= t_max

    fig, axes = plt.subplots(3, 1, figsize=(8.6, 5.4), dpi=200, sharex=True,
                             gridspec_kw={"height_ratios": [1.0, 1.5, 0.9], "hspace": 0.18})

    ax = axes[0]
    for c in range(mav.shape[1]):
        ax.plot(t[w], mav[w, c], lw=0.35, color="0.72")
    ax.plot(t[w], mav[w].mean(axis=1), lw=0.9, color="black")
    ax.set_ylabel("mean absolute\nvalue", fontsize=8)
    ax.tick_params(labelsize=7)

    ax = axes[1]
    ax.step(t[w], true_lab[w], where="post", lw=3.0, color="0.82",
            solid_joinstyle="miter", label="intended")
    ax.plot(t[w], raw[w], ".", ms=1.6, color="0.52", label="decoder, per window")
    ax.step(t[w], voted[w], where="post", lw=0.9, color="black", label="after the vote")
    handles, labels = ax.get_legend_handles_labels()
    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(names, fontsize=7)
    ax.set_ylim(-0.6, len(names) - 0.4)
    ax.set_ylabel("command", fontsize=8)
    ax.tick_params(labelsize=7)

    ax = axes[2]
    ax.plot(ft[f], fill[f], lw=0.9, color="black")
    ax.set_ylim(-0.03, 1.05)
    ax.set_ylabel("shape\nfilled", fontsize=8)
    ax.set_xlabel("time (s)", fontsize=8)
    ax.tick_params(labelsize=7)

    for a in axes:
        for x in t[onset_w[onset_w < len(t)]]:
            if x <= t_max:
                a.axvline(float(x), color="black", lw=0.5, ls=":", zorder=0)
        for s in ("top", "right"):
            a.spines[s].set_visible(False)
    axes[0].set_xlim(0.0, t_max)

    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(0.5, 0.925),
               ncol=3, fontsize=7.5, frameon=False, handlelength=1.8, columnspacing=1.6)
    fig.subplots_adjust(top=0.90)
    fig.align_ylabels(axes)
    fig.savefig(OUT)
    print(f"{OUT}: vote_k={int(d['vote_k'])} hold_n={int(d['hold_n'])} "
          f"subject={int(d['subject'])} windows={int(w.sum())} t_max={t_max:.1f}s")


if __name__ == "__main__":
    main()
