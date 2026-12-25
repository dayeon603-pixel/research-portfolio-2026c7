#!/usr/bin/env python3
"""Build the HALO privacy-boundary sequence diagram.

The claim this figure has to carry is that the message text never leaves the
phone. So the boundary is drawn, and each step says whether it exists today.
Run::

    python3 figs/halo_dataflow.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

HALO = Path("/Users/chloekang/halo")
HERE = Path(__file__).resolve().parent.parent
SPEC = HERE / "diagrams" / "halo_dataflow.json"
OUT = HERE / "img" / "halo_dataflow.svg"


def main() -> int:
    api = (HALO / "src/halo/serving/family_api.py").read_text()
    if "hashlib.sha256" not in api or "hmac.new" not in api:
        raise SystemExit("the sender hash is not an HMAC-SHA256 any more")
    ttl = re.search(r"(\d+)-second ephemeral", (HALO / "docs/privacy.md").read_text())
    window = ttl.group(1) if ttl else "30"

    spec = {
        "title": "What crosses the edge of the phone, and what never does",
        "col_width": 158,
        "actors": [
            {"id": "phone", "label": "the phone"},
            {"id": "buf", "label": "text held in memory"},
            {"id": "clf", "label": "classifier"},
            {"id": "ui", "label": "warning on screen"},
            {"id": "srv", "label": "server"},
            {"id": "fam", "label": "a family member"},
        ],
        "zones": [{"label": "nothing here is ever sent", "upto": "ui"}],
        "steps": [
            {"from": "phone", "to": "buf", "label": "the message, as written"},
            {"from": "buf", "to": "clf", "label": "the same text"},
            {"from": "clf", "to": "ui", "label": "category, score, which rules fired"},
            {"self": "buf", "label": f"text dropped after {window} seconds"},
            {"gap": 10},
            {"from": "ui", "to": "srv",
             "label": "category, score, HMAC-SHA256 of the sender",
             "note": "the text itself is not in this message and never has been"},
            {"from": "srv", "to": "fam", "label": "a notification", "style": "dead",
             "note": "designed, not built"},
        ],
        "notes": [
            "hash read from src/halo/serving/family_api.py; window from docs/privacy.md",
            "the dashed red step has no implementation behind it",
        ],
    }
    SPEC.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
    subprocess.run([sys.executable, str(HERE / "tools" / "seqdiag.py"),
                    str(SPEC), str(OUT)], check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
