"""Shared loaders and palette for the NeuroVoice figures.

Every number is read out of the committed result files in ~/NeuroVoice, through
``git show``, so a figure cannot drift from the run that produced it.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

REPO = Path("/Users/chloekang/NeuroVoice")
IMG = Path(__file__).resolve().parent.parent / "img"

INK = "#15161a"
INK2 = "#3d4049"
INK3 = "#6b6d76"
RULE = "#9fb2c9"
FILL = "#eef2f7"
RULE2 = "#c9a28f"
FILL2 = "#f6eee9"
DEAD = "#b9565b"
DEAD_FILL = "#f7eced"
MONO = ["DejaVu Sans Mono", "Menlo", "monospace"]


def load(ref: str, path: str) -> dict:
    """Read a JSON file out of a git ref in the NeuroVoice repository."""
    out = subprocess.run(
        ["git", "show", f"{ref}:{path}"],
        cwd=REPO, capture_output=True, text=True, check=True,
    )
    return json.loads(out.stdout)


def style() -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Inter", "Helvetica Neue", "Arial"],
        "axes.edgecolor": INK2,
        "axes.labelcolor": INK,
        "text.color": INK,
        "xtick.color": INK2,
        "ytick.color": INK2,
        "axes.titlesize": 11,
        "figure.facecolor": "white",
    })


def load_file(path: str) -> dict:
    """Read a JSON result that lives in the working tree only (checkpoints/ is not tracked)."""
    return json.loads((REPO / path).read_text())
