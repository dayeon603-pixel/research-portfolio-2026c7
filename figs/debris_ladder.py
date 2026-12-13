#!/usr/bin/env python3
"""Render every scored submission in the backdoor-repair task.

Parses the verified-results table out of ANALYSIS.md so no score is typed
into this script. Lower is better; the control arm is marked because it is
the comparison that carries the result.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Final

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SRC: Final = Path.home() / "neural-debris/ANALYSIS.md"
OUT: Final = Path(__file__).resolve().parent.parent / "img/debris_ladder.png"
ROW: Final = re.compile(r"^\|\s*(?P<name>[^|]+?)\s*\|\s*(?P<keep>[\d]+)\s*\|\s*(?P<score>[\d.*]+)\s*\|\s*$")


def main() -> None:
    lines = SRC.read_text().splitlines()
    start = next(i for i, ln in enumerate(lines) if ln.startswith("## 6."))
    rows: list[tuple[str, int, float]] = []
    for ln in lines[start:]:
        if ln.startswith("**What the data settled"):
            break
        m = ROW.match(ln)
        if not m:
            continue
        name = m.group("name").replace("**", "").replace("(best)", "").strip()
        rows.append((name, int(m.group("keep")), float(m.group("score").replace("*", ""))))
    rows.sort(key=lambda r: -r[2])

    fig, ax = plt.subplots(figsize=(7.6, 4.4), dpi=200)
    ys = range(len(rows))
    control = [i for i, r in enumerate(rows) if r[0].lower().startswith("confidence threshold")]
    best = min(range(len(rows)), key=lambda i: rows[i][2])
    colors = ["0.70"] * len(rows)
    for i in control:
        colors[i] = "#8c2f10"
    colors[best] = "#15161a"
    ax.barh(list(ys), [r[2] for r in rows], height=0.6, color=colors)
    for y, (name, keep, score) in zip(ys, rows):
        ax.text(score + 2.5, y, f"{score:.2f}", va="center", fontsize=7.5, family="monospace")
    ax.invert_yaxis()
    ax.set_yticks(list(ys))
    ax.set_yticklabels([f"{n}  (kept {k})" for n, k, _ in rows], fontsize=7.5)
    ax.set_xlabel("held-out score from a live submission, lower is better", fontsize=9)
    ax.set_xlim(0, max(r[2] for r in rows) * 1.14)
    ax.tick_params(labelsize=8)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT, bbox_inches="tight")
    print(f"{OUT}: {len(rows)} submissions, best={rows[best][2]}")


if __name__ == "__main__":
    main()
