#!/usr/bin/env python3
"""Render Vellum's pruning ladder on the whole fly connectome.

Reads the M0 ladder result and plots normalised reconstruction fidelity
against how much of the wiring was deleted, for every seed in the file.
No value is typed into this script.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Final

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SRC: Final = Path.home() / "ventures/vellum/results/m0_flywire_ladder/m0_flywire_ladder.json"
OUT: Final = Path(__file__).resolve().parent.parent / "img/vellum_ladder.png"


def main() -> None:
    d = json.loads(SRC.read_text())
    full = float(d["full_bits"])

    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(8.6, 3.1), dpi=200)

    for run in d["runs"]:
        xs = [100.0 * p["prune_frac"] for p in run["prune"]]
        ys = [p["norm"] for p in run["prune"]]
        ax.plot(xs, ys, "-o", ms=3.2, lw=0.9, color="black", alpha=0.55,
                label=f"seed {run['seed']}")
        rs = [full / p["bits"] for p in run["prune"]]
        ax2.plot(rs, ys, "-o", ms=3.2, lw=0.9, color="black", alpha=0.55)

    for a in (ax, ax2):
        a.axhline(0.9, color="black", lw=0.7, ls="--", zorder=0)
        a.set_ylim(0.0, 1.06)
        a.tick_params(labelsize=8)
        for s in ("top", "right"):
            a.spines[s].set_visible(False)

    ax.set_xlabel("connections deleted (%), weakest first", fontsize=9)
    ax.set_ylabel("normalised fidelity", fontsize=9)
    ax2.set_xscale("log")
    ax2.set_xlabel("size reduction against the full edge list", fontsize=9)
    ax2.set_yticklabels([])

    fig.tight_layout()
    fig.savefig(OUT, bbox_inches="tight")
    worst = min(p["norm"] for r in d["runs"] for p in r["prune"])
    print(f"{OUT}: seeds={[r['seed'] for r in d['runs']]} "
          f"points={len(d['runs'][0]['prune'])} min_norm={worst:.4f} "
          f"n_neurons={d['n_neurons']} n_conn={d['n_connections']}")


if __name__ == "__main__":
    main()
