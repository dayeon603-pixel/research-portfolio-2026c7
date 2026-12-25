#!/usr/bin/env python3
"""Draw the fitted system's coefficients and the D-006 hindcast error.

Panel A is a coefficient plot: every parameter of the four difference-GMM flow
equations with a 95 per cent interval, grouped by the equation that owns it,
against a zero line. Panel B is the D-006 hindcast, plotted as absolute
percentage error per held-out year against the 8 per cent pass mark, with the
width of the 90 per cent interval on the same axis, because the interval passing
its coverage check while being that wide is the point.

Model levels are never drawn. Every value is read from the calibration file; no
number is typed into this script.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Final

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

SRC: Final = (
    Path.home() / "Documents/Synaptic/data/processed/calibration_2026-10-17.json"
)
OUT: Final = Path(__file__).resolve().parent.parent / "img/synaptic_coef.png"

INK: Final = "#15161a"
INK3: Final = "#6b6d76"
RULE: Final = "#9fb2c9"
WARN: Final = "#b9565b"

EQ_NAME: Final = {
    "K_H": "K_H  human capital",
    "K_I": "K_I  infrastructure",
    "Y": "Y  log GDP per person",
    "G": "G  Gini",
}
TERM: Final = {
    "K_H_l": "K_H(t-1)",
    "K_I_l": "K_I(t-1)",
    "Y_l": "Y(t-1)",
    "G_l": "G(t-1)",
    "Gap_l": "Gap(t-1)",
    "dY_l": "dY(t-1)",
}


def main() -> None:
    raw = json.loads(SRC.read_text(encoding="utf-8"))
    eqs = raw["equations"]
    res = raw["result"]

    rows: list[tuple[str, str, float, float]] = []
    ypos: list[float] = []
    heads: list[tuple[float, str, int, float]] = []
    slot = 0.0
    for name in ("K_H", "K_I", "Y", "G"):
        eq = eqs[name]
        heads.append((slot, name, eq["n_obs"], eq["j_pvalue"]))
        slot -= 1.0
        for term, beta in eq["params"].items():
            rows.append((name, term, float(beta), float(eq["se"][term])))
            ypos.append(slot)
            slot -= 1.0
        slot -= 0.35

    fig, (ax, bx) = plt.subplots(
        1, 2, figsize=(11.2, 4.5), dpi=200, gridspec_kw={"width_ratios": [1.25, 1.0]}
    )

    # ---- Panel A: coefficients with 95 per cent intervals -------------------
    y = np.array(ypos)
    beta = np.array([r[2] for r in rows])
    se = np.array([r[3] for r in rows])
    half = 1.96 * se
    crosses = (beta - half <= 0) & (beta + half >= 0)

    for yi, b, h, zero in zip(y, beta, half, crosses):
        colour = INK3 if zero else INK
        ax.plot([b - h, b + h], [yi, yi], color=colour, lw=1.1, zorder=2)
        ax.plot(
            [b], [yi], marker="o", ms=4.2, mfc="white" if zero else colour,
            mec=colour, mew=1.1, zorder=3,
        )
    ax.axvline(0.0, color=RULE, lw=1.0, zorder=1)

    ax.set_yticks(y)
    ax.set_yticklabels([TERM.get(r[1], r[1]) for r in rows], fontsize=8.5,
                       family="monospace")
    lo = min(beta - half) - 0.12
    for yi, name, n_obs, jp in heads:
        ax.text(
            lo, yi, f"{EQ_NAME[name]}   n={n_obs}   Hansen J p={jp:.3f}",
            fontsize=8, color=INK, va="center", ha="left",
        )
    ax.set_xlabel("coefficient, with 95 % interval", fontsize=9)
    ax.set_ylim(slot + 0.4, 0.9)
    ax.tick_params(labelsize=8.5)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_title("A   difference-GMM flow equations", fontsize=9.5, loc="left",
                 color=INK)

    # ---- Panel B: D-006 hindcast error against the gate ---------------------
    years = sorted(res["observed"])
    err = []
    band = []
    for yr in years:
        obs = float(res["observed"][yr]["gdppc"])
        pt = float(res["point"][yr]["gdppc"])
        lo, hi = (float(v) for v in res["band"][yr]["gdppc"])
        err.append(abs(pt - obs) / obs * 100.0)
        band.append((hi - lo) / obs * 100.0)

    xs = np.arange(len(years))
    bx.bar(xs, band, width=0.62, color="#eef2f7", edgecolor=RULE, lw=1.0,
           label="width of the 90 % interval", zorder=2)
    bx.plot(xs, err, marker="o", ms=4.6, lw=1.3, color=INK,
            label="absolute error of the point path", zorder=3)
    gate = 8.0
    bx.axhline(gate, color=WARN, lw=1.1, ls=(0, (4, 3)), zorder=4)
    bx.text(xs[0] - 0.45, gate + 2.0, f"{gate:.0f} % pass mark", fontsize=8,
            color=WARN, va="bottom", ha="left")

    bx.set_xticks(xs)
    bx.set_xticklabels(years, fontsize=8.5)
    bx.set_ylabel("per cent of the observed value", fontsize=9)
    bx.set_xlim(-0.75, len(years) - 0.25)
    bx.tick_params(labelsize=8.5)
    for s in ("top", "right"):
        bx.spines[s].set_visible(False)
    bx.legend(fontsize=8, frameon=False, loc="upper left")
    mape = float(res["mape_y"]) * 100.0
    bx.set_title(
        f"B   D-006 hindcast, GDP per person, MAPE {mape:.1f} %",
        fontsize=9.5, loc="left", color=INK,
    )

    fig.tight_layout()
    fig.savefig(OUT, bbox_inches="tight", facecolor="white")
    print(f"{OUT}: {len(rows)} coefficients, {len(years)} held-out years, "
          f"MAPE {mape:.2f} %")


if __name__ == "__main__":
    main()
