#!/usr/bin/env python3
"""Plot what the offline repair sweep actually settled.

Nine configurations across two repair families were scored offline before any
submission. The figure shows the thing the result tables make hard to see: the
poison left behind never moved, so the search was only ever ranking damage.
Run::

    python3 figs/debris_sweep.py
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO = Path("/Users/chloekang/neural-debris/out")
OUT = Path(__file__).resolve().parent.parent / "img" / "debris_sweep.png"
FILES = {"head and last-layer sweep": "sweep2_results.json",
         "gentler score-based sweep": "gentle_results.json"}

INK = "#15161a"
INK3 = "#6b6d76"
WARN = "#b9565b"
MARK = {"head and last-layer sweep": "o", "gentler score-based sweep": "s"}


def main() -> int:
    rows = []
    for family, fname in FILES.items():
        for name, r in json.loads((REPO / fname).read_text()).items():
            rows.append({"family": family, "name": name,
                         "removal": r["removal"], "collat": r["collat_clean"],
                         "proxy": r["proxy"], "suppressed": r["test_suppressed"]})
    rows.sort(key=lambda r: r["collat"])
    removals = {round(r["removal"], 6) for r in rows}

    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.6, 4.1),
                                 gridspec_kw={"width_ratios": [1.45, 1]})

    y = np.arange(len(rows))
    ax.scatter([r["collat"] for r in rows], y, s=40, c=INK, zorder=3,
               label="clean detections damaged")
    ax.scatter([r["removal"] for r in rows], y, s=40, facecolor="white",
               edgecolor=WARN, lw=1.3, zorder=3, label="poison left behind")
    for i, r in enumerate(rows):
        ax.plot([r["removal"], r["collat"]], [i, i], color="#d6d9e0", lw=1.1, zorder=1)
    ax.set_yticks(y)
    ax.set_yticklabels([r["name"] for r in rows], fontsize=8, fontfamily="monospace")
    ax.set_xlabel("offline score (lower is better)", fontsize=10)
    ax.set_title("A  nine repair configurations, scored before any submission",
                 fontsize=11, loc="left", color=INK, pad=24)
    ax.legend(fontsize=8.5, ncol=2, frameon=False, loc="lower left",
              bbox_to_anchor=(0, 1.0, 1, 0.1))
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=9)
    if len(removals) == 1:
        ax.annotate(
            f"every configuration leaves exactly {rows[0]['removal']:.2f}",
            xy=(rows[0]["removal"], len(rows) - 1), xytext=(22, len(rows) - 1.9),
            fontsize=8.5, color=WARN,
            arrowprops={"arrowstyle": "->", "color": WARN, "lw": 1},
        )

    for family in FILES:
        pts = [r for r in rows if r["family"] == family]
        bx.scatter([r["collat"] for r in pts], [r["proxy"] for r in pts],
                   s=44, marker=MARK[family], c=INK, label=family)
    xs = np.array([min(r["collat"] for r in rows), max(r["collat"] for r in rows)])
    bx.plot(xs, xs + rows[0]["removal"], color=WARN, ls="--", lw=1.1,
            label="damage plus that constant")
    bx.set_xlabel("clean detections damaged", fontsize=10)
    bx.set_ylabel("the score used to choose", fontsize=10)
    bx.set_title("B  what the selection criterion was measuring",
                 fontsize=11, loc="left", color=INK, pad=24)
    bx.text(0.02, 0.94, "four configurations land on the same point",
            transform=bx.transAxes, fontsize=8.5, color=INK3, va="top")
    bx.legend(fontsize=8.5, frameon=True, framealpha=1, edgecolor="#d8dbe2",
              loc="lower right")
    bx.spines[["top", "right"]].set_visible(False)
    bx.tick_params(labelsize=9)

    fig.tight_layout()
    fig.savefig(OUT, dpi=200, facecolor="white")
    print(f"{OUT}: {len(rows)} configurations, "
          f"{len(removals)} distinct removal value(s), "
          f"collateral {min(r['collat'] for r in rows):.2f} to "
          f"{max(r['collat'] for r in rows):.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
