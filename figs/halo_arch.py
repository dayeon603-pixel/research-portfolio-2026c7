#!/usr/bin/env python3
"""Build the HALO architecture diagram from the detector source.

The detector counts are read out of the repository, and every box says whether
it runs today or is design only, because the earlier diagram drew both alike.
Run::

    python3 figs/halo_arch.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

HALO = Path("/Users/chloekang/halo")
HERE = Path(__file__).resolve().parent.parent
SPEC = HERE / "diagrams" / "halo_arch.json"
OUT = HERE / "img" / "halo_arch.svg"
SKIP = {"__init__", "base", "registry", "interventions", "prompts"}

RUNS = "runs today"
DESIGN = "designed, not built"


def _detectors() -> tuple[int, int, int]:
    """Return (detectors, named pattern groups, compiled patterns)."""
    files = [f for f in sorted((HALO / "src/halo/detectors").glob("*.py"))
             if f.stem not in SKIP]
    groups = patterns = 0
    for f in files:
        s = f.read_text()
        groups += len(re.findall(r"^_([A-Z_]+)_PATTERNS", s, re.M))
        patterns += len(re.findall(r"re\.compile\(", s))
    return len(files), groups, patterns


def _benign_threshold() -> float:
    s = (HALO / "src/halo/serving/backends.py").read_text()
    m = re.search(r"BENIGN_THRESHOLD:\s*float\s*=\s*([\d.]+)", s)
    if not m:
        raise SystemExit("BENIGN_THRESHOLD not found")
    return float(m.group(1))


def main() -> int:
    n_det, n_grp, n_pat = _detectors()
    thr = _benign_threshold()

    spec = {
        "title": "HALO, with what runs today separated from what is drawn",
        "cols": [168, 212, 180, 180],
        "nodes": [
            {"id": "sms", "col": 0, "row": 0, "label": "SMS and MMS text",
             "sub": RUNS, "subpos": "in", "h": 56},
            {"id": "url", "col": 0, "row": 1, "label": "URL and QR text",
             "sub": RUNS, "subpos": "in", "h": 56},
            {"id": "other", "col": 0, "row": 2, "kind": "dead", "h": 56,
             "label": "voice call, messenger, bank screen",
             "sub": DESIGN, "subpos": "in"},

            {"id": "rules", "col": 1, "row": 0, "kind": "guard", "h": 56,
             "label": "rule_only backend",
             "sub": f"{n_det} detectors, {n_grp} pattern groups, "
                    f"{n_pat} compiled patterns", "subpos": "in"},
            {"id": "solar", "col": 1, "row": 1, "h": 56,
             "label": "solar_pro backend",
             "sub": "cloud, chosen at run time", "subpos": "in"},
            {"id": "ondev", "col": 1, "row": 2, "kind": "dead", "h": 56,
             "label": "2.3B Korean model, 4-bit, on device",
             "sub": DESIGN, "subpos": "in"},

            {"id": "score", "col": 2, "row": 1, "kind": "state", "h": 56,
             "label": "category score",
             "sub": f"benign below {thr}", "subpos": "in"},

            {"id": "soft", "col": 3, "row": 0, "h": 56,
             "label": "soft: full-screen warning", "sub": RUNS, "subpos": "in"},
            {"id": "med", "col": 3, "row": 1, "kind": "dead", "h": 56,
             "label": "medium: alert a family member",
             "sub": DESIGN, "subpos": "in"},
            {"id": "hard", "col": 3, "row": 2, "kind": "dead", "h": 56,
             "label": "hard: hold the transfer",
             "sub": DESIGN, "subpos": "in"},
        ],
        "edges": [
            {"from": "sms", "to": "rules"},
            {"from": "url", "to": "rules"},
            {"from": "other", "to": "ondev"},
            {"from": "rules", "to": "score"},
            {"from": "solar", "to": "score"},
            {"from": "ondev", "to": "score"},
            {"from": "score", "to": "soft"},
            {"from": "score", "to": "med"},
            {"from": "score", "to": "hard"},
        ],
        "notes": [
            "counts read from src/halo/detectors; threshold read from "
            "src/halo/serving/backends.py",
            "red boxes have no implementation behind them and no measurement "
            "on this page is about any of them",
        ],
    }
    SPEC.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
    subprocess.run([sys.executable, str(HERE / "tools" / "dagdiag.py"),
                    str(SPEC), str(OUT)], check=True)
    print(f"{OUT}: {n_det} detectors, {n_grp} groups, {n_pat} patterns, "
          f"benign below {thr}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
