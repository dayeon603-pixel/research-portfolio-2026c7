#!/usr/bin/env python3
"""Build the 올약 rule-evaluation diagram from the demo's own rule data.

Every count in the figure is read out of the repository that ships the engine,
so the figure cannot drift from the rules it describes. Run::

    python3 figs/olyak_pipeline.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

DEMO = Path("/Users/chloekang/Documents/Yakson/demo")
HERE = Path(__file__).resolve().parent.parent
SPEC = HERE / "diagrams" / "olyak_pipeline.json"
OUT = HERE / "img" / "olyak_pipeline.svg"
ENGINE = DEMO / "facility_core.js"


def _node_counts() -> dict[str, int]:
    """Read the PIM and DUR table sizes by loading the generated data files."""
    script = """
    global.window = {};
    require(process.argv[1] + '/pim_data.js');
    require(process.argv[1] + '/dur_data.js');
    const P = window.OLYAK_PIM, D = window.OLYAK_DUR;
    let matchers = 0;
    P.table2.forEach((c) => { matchers += (c.match || []).length; });
    console.log(JSON.stringify({
      pim_table1: P.table1.length,
      pim_table2_conditions: P.table2.length,
      pim_table2_matchers: matchers,
      dur_extracted: D.extracted,
      dur_indexed: D.indexed,
      dur_unresolved: D.unresolved,
    }));
    """
    out = subprocess.run(
        ["node", "-e", script, str(DEMO)], capture_output=True, text=True, check=True
    )
    return json.loads(out.stdout)


def _bracket_count(src: str, key: str, member: str) -> int:
    """Count objects in a top-level array literal without executing the file."""
    i = re.search(rf"\b{key}\s*[:=]\s*\[", src)
    if not i:
        raise SystemExit(f"{key} not found in rules.js")
    start = src.index("[", i.start())
    depth = 0
    for p in range(start, len(src)):
        if src[p] == "[":
            depth += 1
        elif src[p] == "]":
            depth -= 1
            if depth == 0:
                return len(re.findall(rf"\{{\s*{member}", src[start : p + 1]))
    raise SystemExit(f"{key} array never closes")


def main() -> int:
    n = _node_counts()
    rules = (DEMO / "rules.js").read_text()
    n["ddi"] = _bracket_count(rules, "ddi", "classes")
    n["triples"] = _bracket_count(rules, "triples", "groups")
    n["dup"] = _bracket_count(rules, "dup", "cls")

    # the order is the order of analyze() in facility_core.js; the labels name
    # the call that produces each family of findings
    stages = [
        ("durHits", "National contraindicated pairs",
         f"식약처 고시 별표1 · {n['dur_extracted']:,} pairs, {n['dur_indexed']:,} ingredient keys", "guard"),
        ("ddi", "Class-pair interactions",
         f"{n['ddi']} written rules, every pair of drugs tested", "op"),
        ("triples", "Three-way combinations",
         f"{n['triples']} rule, fires only if all three groups are present", "op"),
        ("durdup", "Same-effect duplicates, gazetted",
         "식약처 고시 · 한국의약품안전관리원 효능군중복", "guard"),
        ("dup", "Same-effect duplicates, by class",
         f"{n['dup']} rules over the class of each drug", "op"),
        ("cross", "Duplicates across sources",
         "exists only because every drug carries where it came from", "state"),
        ("pim1", "Drugs to avoid in older adults",
         f"한국형 PIM 2018 표1 · {n['pim_table1']} ingredients", "op"),
        ("durelder", "DUR elderly-caution list",
         "appends to the card above when one exists, instead of adding a second", "state"),
        ("pim2", "Condition-dependent criteria",
         f"한국형 PIM 2018 표2 · {n['pim_table2_conditions']} conditions, "
         f"{n['pim_table2_matchers']} condition-drug matchers", "op"),
        ("dedupe", "Drop repeats by type and title",
         "the only stage that removes a finding", "data"),
    ]

    # the site caps a figure at 640 px tall, so the chain runs down one column
    # and continues down the next instead of making one tall strip
    half = (len(stages) + 1) // 2
    nodes = [{
        "id": "in", "col": 0, "row": 0, "span": 2, "kind": "data", "h": 46,
        "label": "every drug the person takes, from every source, "
                 "with the conditions they entered",
    }]
    edges = []
    prev = "in"
    for i, (sid, label, sub, kind) in enumerate(stages):
        col, row = (0, i + 1) if i < half else (2, i - half + 1)
        nodes.append({"id": sid, "col": col, "row": row, "span": 2,
                      "label": label, "sub": sub, "kind": kind,
                      "subpos": "in", "h": 64})
        edges.append({"from": prev, "to": sid})
        prev = sid

    spec = {
        "title": "Every check 올약 runs, in the order it runs them",
        "cols": [196, 196, 196, 196],
        "nodes": nodes,
        "edges": edges,
        "notes": [
            f"order and calls read from {ENGINE.name} analyze(); counts read from "
            "rules.js, pim_data.js and dur_data.js",
            f"{n['dur_unresolved']} gazetted pairs name an ingredient the dictionary "
            "cannot resolve and are carried as unresolved, not silently dropped",
        ],
    }
    SPEC.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
    subprocess.run([sys.executable, str(HERE / "tools" / "dagdiag.py"),
                    str(SPEC), str(OUT)], check=True)
    print(f"{OUT}: {len(stages)} stages, "
          f"{n['ddi']}+{n['triples']}+{n['dup']} written rules, "
          f"{n['pim_table1']} PIM table 1, {n['pim_table2_matchers']} table 2 matchers")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
