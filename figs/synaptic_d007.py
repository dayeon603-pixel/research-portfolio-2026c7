#!/usr/bin/env python3
"""Render the second pre-registered test of the structural development model.

Reads the D-007 result and plots each model's forecast error, including the
naive baselines the structural model was required to beat. Only error
metrics are read; no projected level or ratio is touched.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Final

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SRC: Final = Path.home() / "Documents/Synaptic/data/processed/d007_result.json"
OUT: Final = Path(__file__).resolve().parent.parent / "img/synaptic_d007.png"
LABELS: Final = {
    "struct_v1_all": "the structural model",
    "trend": "a random walk with drift",
    "ar1": "a one-term autoregression",
}


def main() -> None:
    d = json.loads(SRC.read_text())
    models = d["summary"]
    rows = []
    for key, label in LABELS.items():
        m = models.get(key)
        if m is None:
            continue
        rows.append((label, float(m["mape"]), float(m.get("coverage90", float("nan")))))

    fig, ax = plt.subplots(figsize=(7.4, 2.2), dpi=200)
    ys = range(len(rows))
    ax.barh(list(ys), [100 * r[1] for r in rows], height=0.46,
            color=["0.15" if i == 0 else "0.62" for i in range(len(rows))])
    for y, (label, mape, cov) in zip(ys, rows):
        ax.text(100 * mape + 0.09, y, f"{100 * mape:.2f}%   90% band held {100 * cov:.1f}%",
                va="center", fontsize=8, family="monospace")
    ax.invert_yaxis()
    ax.set_yticks(list(ys))
    ax.set_yticklabels([r[0] for r in rows], fontsize=9)
    ax.set_xlabel("mean absolute percentage error on data the models had never seen", fontsize=9)
    ax.set_xlim(0, max(100 * r[1] for r in rows) * 2.5)
    ax.tick_params(labelsize=8)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT, bbox_inches="tight")
    print(f"{OUT}: rows={[r[0] for r in rows]}")


if __name__ == "__main__":
    main()
