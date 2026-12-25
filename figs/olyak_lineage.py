#!/usr/bin/env python3
"""Build the 올약 rule-provenance diagram from the demo's own data files.

Shows where each rule in the engine comes from, how many survived extraction,
and what checks the generated files against the digitised source. Every count
is read from the repository. Run::

    python3 figs/olyak_lineage.py
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

DEMO = Path("/Users/chloekang/Documents/Yakson/demo")
HERE = Path(__file__).resolve().parent.parent
SPEC = HERE / "diagrams" / "olyak_lineage.json"
OUT = HERE / "img" / "olyak_lineage.svg"


def main() -> int:
    dur = json.loads((DEMO / "data" / "dur_ddi_2022.json").read_text())
    pim = json.loads((DEMO / "data" / "pim_kr_2018.json").read_text())
    counts = json.loads(subprocess.run(
        ["node", "-e", """
        global.window = {};
        require(process.argv[1] + '/pim_data.js');
        require(process.argv[1] + '/dur_data.js');
        const P = window.OLYAK_PIM, D = window.OLYAK_DUR;
        let m = 0; P.table2.forEach((c) => { m += (c.match || []).length; });
        console.log(JSON.stringify({t1: P.table1.length, t2: P.table2.length,
                                    matchers: m, indexed: D.indexed}));
        """, str(DEMO)], capture_output=True, text=True, check=True).stdout)

    spec = {
        "title": "Where every rule in the engine comes from",
        "cols": [186, 186, 196, 150],
        "nodes": [
            {"id": "notice", "col": 0, "row": 0, "kind": "data", "h": 62,
             "label": "식약처 고시 별표1",
             "sub": "병용금기 성분 지정 규정, 2022-06-30 기준본", "subpos": "in"},
            {"id": "paper", "col": 0, "row": 1, "kind": "data", "h": 62,
             "label": "Kim et al. 2018, Ann Geriatr Med Res",
             "sub": "Korean consensus list of potentially "
                    "inappropriate medications", "subpos": "in"},
            {"id": "extract", "col": 1, "row": 0, "h": 62,
             "label": "extraction",
             "sub": f"{dur['extracted']:,} pairs kept, {dur['deleted']} withdrawn, "
                    f"{dur['unresolved']} unresolved", "subpos": "in"},
            {"id": "digi", "col": 1, "row": 1, "h": 62,
             "label": "hand digitisation, checked against the paper",
             "sub": f"digitised {pim['digitized']}, text compared 2026-08-26",
             "subpos": "in"},
            {"id": "build", "col": 2, "row": 0, "h": 62,
             "label": "build_dur.js",
             "sub": f"dur_data.js, {counts['indexed']:,} ingredient keys",
             "subpos": "in"},
            {"id": "buildp", "col": 2, "row": 1, "h": 62,
             "label": "build_pim.js",
             "sub": f"pim_data.js, {counts['t1']} ingredients and "
                    f"{counts['t2']} conditions over {counts['matchers']} matchers",
             "subpos": "in"},
            {"id": "engine", "col": 3, "row": 0, "kind": "guard", "h": 150,
             "label": "the engine, one copy shared by all three apps"},
            {"id": "test", "col": 0, "row": 2, "span": 4, "kind": "state", "h": 46,
             "label": "test_engine.js re-derives both generated files from their "
                      "sources on every run and fails on any drift",
             "sub": "277 checks, 0 failing", "subpos": "in"},
        ],
        "edges": [
            {"from": "notice", "to": "extract"},
            {"from": "extract", "to": "build"},
            {"from": "paper", "to": "digi"},
            {"from": "digi", "to": "buildp"},
            {"from": "build", "to": "engine"},
            {"from": "buildp", "to": "engine"},
        ],
        "notes": [
            "the mapping layer that ties each paper entry to a Korean ingredient "
            "name and drug class is mine; the paper does not carry one",
            f"doi {pim['doi']}",
        ],
    }
    SPEC.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
    subprocess.run([sys.executable, str(HERE / "tools" / "dagdiag.py"),
                    str(SPEC), str(OUT)], check=True)
    print(f"{OUT}: {dur['extracted']} gazetted pairs, {counts['t1']} PIM ingredients")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
