#!/usr/bin/env python3
"""Plot the ladder record from the saved Orbit Wars replays.

The win rates of the rejected alternatives were never written to a file, so
this figure uses the one measurement the repository can still reproduce: every
replay on disk, scored by the same rule the competition uses. Run::

    python3 figs/orbit_replays.py
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

REPO = Path("/Users/chloekang/orbit-wars/replays")
OUT = Path(__file__).resolve().parent.parent / "img" / "orbit_replays.png"
ME = "Dayeon Kang"

INK = "#15161a"
INK3 = "#6b6d76"
WARN = "#b9565b"


def load() -> list[dict]:
    games = []
    for f in sorted(REPO.iterdir()):
        d = json.loads(f.read_text())
        names = d["info"]["TeamNames"]
        me = names.index(ME) if ME in names else 0
        rew = d["rewards"]
        n = len(d["steps"][0])
        win = rew[me] == max(rew) and rew.count(max(rew)) == 1
        mine = opp = 0
        for i in range(0, len(d["steps"]), 5):
            obs = d["steps"][i][0]["observation"]
            if "planets" not in obs:
                continue
            counts = [sum(1 for p in obs["planets"] if p[1] == pl) for pl in range(n)]
            mine = max(mine, counts[me])
            opp = max(opp, max(c for pl, c in enumerate(counts) if pl != me))
        games.append({"ep": f.name.split("-")[1], "players": n,
                      "win": win, "mine": mine, "opp": opp})
    return games


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return 0.0, 1.0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return max(0.0, c - h), min(1.0, c + h)


def main() -> int:
    g = load()
    wins = sum(x["win"] for x in g)
    lo, hi = wilson(wins, len(g))

    fig, (ax, bx) = plt.subplots(
        1, 2, figsize=(11.4, 4.0), gridspec_kw={"width_ratios": [2.5, 1]}
    )

    order = sorted(g, key=lambda x: x["mine"] - x["opp"])
    y = np.arange(len(order))
    for i, x in enumerate(order):
        ax.plot([x["opp"], x["mine"]], [i, i], color="#c9ccd4", lw=1.2, zorder=1)
    ax.scatter([x["opp"] for x in order], y, s=34, facecolor="white",
               edgecolor=INK3, lw=1.1, zorder=3)
    ax.scatter([x["mine"] for x in order], y,
               s=34, c=[INK if x["win"] else WARN for x in order], zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels([f'{x["ep"]}  {x["players"]}p' for x in order],
                       fontsize=8, fontfamily="monospace")
    ax.set_xlabel("most planets held at any point in the game", fontsize=10)
    ax.set_title(f"A  every ladder replay on disk, n = {len(g)}", fontsize=11,
                 loc="left", color=INK, pad=26)
    # the legend sat on two of the rows, so it moves above the axes
    handles = [
        Line2D([], [], ls="", marker="o", mfc="white", mec=INK3, mew=1.1,
               ms=6.5, label="best opponent"),
        Line2D([], [], ls="", marker="o", color=INK, ms=6.5, label="this bot, won"),
        Line2D([], [], ls="", marker="o", color=WARN, ms=6.5, label="this bot, lost"),
    ]
    ax.legend(handles=handles, fontsize=8.5, ncol=3, frameon=False,
              loc="lower left", bbox_to_anchor=(0, 1.0, 1, 0.1))
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=9)

    bx.bar([0], [wins / len(g)], width=0.5, color=INK)
    bx.errorbar([0], [wins / len(g)], yerr=[[wins / len(g) - lo], [hi - wins / len(g)]],
                fmt="none", ecolor=INK3, capsize=6, lw=1.2)
    bx.axhline(0.5, color=WARN, ls="--", lw=1.1)
    bx.text(0.46, 0.505, "even", fontsize=8.5, color=WARN, va="bottom", ha="right")
    bx.set_xticks([0])
    bx.set_xticklabels([f"{wins} of {len(g)}"], fontsize=9.5)
    bx.set_ylim(0, 1)
    bx.set_ylabel("share of games won", fontsize=10)
    bx.set_title("B  record, 95 % interval", fontsize=11, loc="left", color=INK, pad=26)
    bx.spines[["top", "right"]].set_visible(False)
    bx.tick_params(labelsize=9)
    bx.text(0, hi + 0.04, f"[{lo:.2f}, {hi:.2f}]", ha="center", fontsize=8.5,
            color=INK3, fontfamily="monospace")

    fig.tight_layout()
    fig.savefig(OUT, dpi=200, facecolor="white")
    print(f"{OUT}: {len(g)} replays, {wins}W-{len(g) - wins}L = {wins / len(g):.1%} "
          f"[{lo:.3f}, {hi:.3f}]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
