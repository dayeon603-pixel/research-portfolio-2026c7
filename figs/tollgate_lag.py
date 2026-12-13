#!/usr/bin/env python3
"""Render how long two stablecoin issuers take to freeze a sanctioned address.

Reads the pre-registered freeze-lag report and plots each issuer's quartiles
on a logarithmic day axis. No value is typed into this script.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Final

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SRC: Final = Path.home() / "ventures/tollgate-analyst/results/freeze_lag/report.json"
OUT: Final = Path(__file__).resolve().parent.parent / "img/tollgate_lag.png"
FLOOR: Final = 0.05


def main() -> None:
    d = json.loads(SRC.read_text())
    rows = []
    for name, iss in d["issuers"].items():
        s = iss["summary"]
        rows.append((name, max(s["q25_days"], FLOOR), s["median_days"],
                     s["q75_days"], s["n"], s["n_frozen"]))
    rows.sort(key=lambda r: r[2])

    fig, ax = plt.subplots(figsize=(7.6, 2.1), dpi=200)
    for i, (name, q25, med, q75, n, nf) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.plot([q25, q75], [y, y], color="black", lw=1.2, solid_capstyle="butt")
        for x in (q25, q75):
            ax.plot([x, x], [y - 0.1, y + 0.1], color="black", lw=1.2)
        ax.plot([med], [y], "o", color="black", ms=6)
        ax.text(q75 * 1.5, y, f"median {med:,.2f} d   {nf} of {n} frozen",
                va="center", fontsize=8, family="monospace")

    ax.set_xscale("log")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in reversed(rows)], fontsize=9)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.set_xlim(0.3, 10 ** 4.9)
    ax.set_xlabel("days from the sanctions listing to the freeze (log scale)", fontsize=9)
    ax.tick_params(labelsize=8)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT, bbox_inches="tight")
    print(f"{OUT}: control_passed={d['control']['passed']} rows={[r[0] for r in rows]}")


if __name__ == "__main__":
    main()
