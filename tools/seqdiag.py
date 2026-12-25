#!/usr/bin/env python3
"""Render a sequence diagram to SVG from a JSON spec.

``dagdiag.py`` draws boxes and arrows on a grid. This draws the other shape an
engineering page needs: who talks to whom, in what order, carrying what, with a
boundary drawn through the participants so it is visible what crosses it.

Spec::

    {
      "title": "...",
      "actors": [{"id": "dev", "label": "the phone", "zone": "on device"}],
      "zones":  [{"label": "on device", "upto": "ui"}],
      "steps":  [{"from": "dev", "to": "buf", "label": "incoming message",
                  "style": "solid", "note": "..."},
                 {"self": "buf", "label": "cleared after 30 s"},
                 {"gap": 10}],
      "notes":  ["..."]
    }

``style`` is ``solid``, ``dashed`` or ``dead`` (a path that does not exist yet).
Usage::

    python3 seqdiag.py spec.json out.svg
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Final

INK: Final = "#15161a"
INK3: Final = "#6b6d76"
RULE: Final = "#9fb2c9"
FILL: Final = "#eef2f7"
DEAD_RULE: Final = "#b9565b"
DEAD_FILL: Final = "#f7eced"
ZONE_FILL: Final = "#faf8f4"
MONO: Final = "ui-monospace,'SF Mono',Menlo,monospace"
SANS: Final = "Inter,system-ui,sans-serif"

PAD: Final = 18
HEAD_H: Final = 46
STEP_H: Final = 38
SELF_H: Final = 34
TITLE_H: Final = 26


def _esc(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def _wrap(text: str, width: int) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if len(trial) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def render(spec: dict) -> str:
    actors = spec["actors"]
    steps = spec.get("steps", [])
    zones = spec.get("zones", [])
    notes = spec.get("notes", [])
    title = spec.get("title", "")
    col_w = spec.get("col_width", 150)

    xs = {a["id"]: PAD + 10 + col_w // 2 + i * col_w for i, a in enumerate(actors)}
    width = PAD * 2 + 20 + col_w * len(actors)

    y = PAD + (TITLE_H if title else 0)
    head_top = y
    y += HEAD_H + 14
    body_top = y
    placed = []
    for st in steps:
        if "gap" in st:
            y += int(st["gap"])
            continue
        placed.append((st, y))
        y += SELF_H if "self" in st else STEP_H
        if st.get("note"):
            y += 17
    body_bot = y + 6
    height = body_bot + 34 + len(notes) * 14 + PAD

    out: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height:.0f}" '
        f'width="{width}" height="{height:.0f}" font-size="11">',
        '<defs>'
        f'<marker id="sah" viewBox="0 0 9 7" refX="8.4" refY="3.5" markerWidth="8" '
        f'markerHeight="6" orient="auto"><path d="M0,0 L9,3.5 L0,7 z" fill="{INK3}"/></marker>'
        f'<marker id="sahd" viewBox="0 0 9 7" refX="8.4" refY="3.5" markerWidth="8" '
        f'markerHeight="6" orient="auto"><path d="M0,0 L9,3.5 L0,7 z" fill="{DEAD_RULE}"/>'
        f'</marker></defs>',
        f'<rect width="{width}" height="{height:.0f}" fill="#fff"/>',
    ]
    if title:
        out.append(
            f'<text x="{PAD}" y="{PAD + 10}" font-family="{SANS}" font-size="12" '
            f'font-weight="600" fill="{INK}">{_esc(title)}</text>'
        )

    # a zone is a shaded band behind the actors it names, drawn first
    order = [a["id"] for a in actors]
    for z in zones:
        last = order.index(z["upto"])
        x0 = PAD + 6
        x1 = xs[order[last]] + col_w // 2 - 6
        out.append(
            f'<rect x="{x0}" y="{head_top - 8}" width="{x1 - x0}" '
            f'height="{body_bot - head_top + 14:.0f}" fill="{ZONE_FILL}" '
            f'stroke="{RULE}" stroke-width="1" stroke-dasharray="3 3" rx="4"/>'
        )
        out.append(
            f'<text x="{x0 + 8}" y="{body_bot + 20:.0f}" font-family="{MONO}" '
            f'font-size="9" fill="{INK3}">{_esc(z["label"])}</text>'
        )

    # lifelines and heads
    for a in actors:
        x = xs[a["id"]]
        lines = _wrap(a["label"], 18)
        bw = col_w - 18
        out.append(
            f'<rect x="{x - bw / 2:.0f}" y="{head_top}" width="{bw}" height="{HEAD_H}" '
            f'fill="{FILL}" stroke="{RULE}" stroke-width="1" rx="3"/>'
        )
        ly = head_top + HEAD_H / 2 - (len(lines) - 1) * 6.5 + 4
        for j, ln in enumerate(lines):
            out.append(
                f'<text x="{x}" y="{ly + j * 13:.0f}" text-anchor="middle" '
                f'font-family="{SANS}" font-size="10.5" fill="{INK}">{_esc(ln)}</text>'
            )
        out.append(
            f'<line x1="{x}" y1="{head_top + HEAD_H}" x2="{x}" y2="{body_bot:.0f}" '
            f'stroke="{RULE}" stroke-width="1"/>'
        )

    for st, sy in placed:
        dead = st.get("style") == "dead"
        stroke = DEAD_RULE if dead else INK3
        marker = "sahd" if dead else "sah"
        dash = ' stroke-dasharray="4 3"' if st.get("style") in ("dashed", "dead") else ""
        if "self" in st:
            x = xs[st["self"]]
            out.append(
                f'<path d="M{x},{sy + 6:.0f} L{x + 26},{sy + 6:.0f} '
                f'L{x + 26},{sy + 20:.0f} L{x + 5},{sy + 20:.0f}" stroke="{stroke}" '
                f'stroke-width="1" fill="none"{dash} marker-end="url(#{marker})"/>'
            )
            out.append(
                f'<text x="{x + 34}" y="{sy + 10:.0f}" font-family="{MONO}" '
                f'font-size="9.5" fill="{INK3}">{_esc(st["label"])}</text>'
            )
            continue
        x0, x1 = xs[st["from"]], xs[st["to"]]
        rightward = x1 > x0
        sx = x0 + (6 if rightward else -6)
        ex = x1 - (7 if rightward else -7)
        out.append(
            f'<line x1="{sx}" y1="{sy + 19:.0f}" x2="{ex}" y2="{sy + 19:.0f}" '
            f'stroke="{stroke}" stroke-width="1"{dash} marker-end="url(#{marker})"/>'
        )
        out.append(
            f'<text x="{(x0 + x1) / 2:.0f}" y="{sy + 11:.0f}" text-anchor="middle" '
            f'font-family="{MONO}" font-size="9.5" fill="{stroke if dead else INK}">'
            f'{_esc(st["label"])}</text>'
        )
        if st.get("note"):
            out.append(
                f'<text x="{(x0 + x1) / 2:.0f}" y="{sy + 31:.0f}" text-anchor="middle" '
                f'font-family="{SANS}" font-size="9.5" fill="{INK3}">'
                f'{_esc(st["note"])}</text>'
            )

    ny = body_bot + 40
    for n in notes:
        out.append(
            f'<text x="{PAD}" y="{ny:.0f}" font-family="{MONO}" font-size="9" '
            f'fill="{INK3}">{_esc(n)}</text>'
        )
        ny += 14
    out.append("</svg>")
    return "\n".join(out)


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__)
        return 2
    spec = json.loads(Path(argv[1]).read_text())
    svg = render(spec)
    Path(argv[2]).write_text(svg)
    print(f"{argv[2]}: {len(spec['actors'])} actors, "
          f"{len([s for s in spec.get('steps', []) if 'gap' not in s])} steps")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
