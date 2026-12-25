#!/usr/bin/env python3
"""Render a node-and-edge engineering diagram to SVG from a JSON spec.

``archdiag.py`` draws a straight left-to-right chain. This draws the diagrams a
chain cannot express: branches, feedback, guards that sit off the main path, and
labelled edges carrying estimated coefficients or tensor shapes.

Nodes are placed on a column/row grid, so a spec never contains a pixel
coordinate. Edges route orthogonally between port midpoints. Nothing is
hand-assembled and no number is typed into this file.

Spec::

    {
      "title":  "...",
      "cols":   [140, 140, 150],          optional per-column widths
      "nodes":  [{"id": "a", "label": "Band-pass", "sub": "10 ms hop",
                  "kind": "op", "col": 0, "row": 0, "h": 56}],
      "edges":  [{"from": "a", "to": "b", "label": "40 dim",
                  "style": "solid", "side": "top"}],
      "notes":  ["drawn from ..."]
    }

``kind`` selects the fill: ``op`` (default), ``data``, ``state``, ``guard``,
``dead``. ``subpos`` puts ``sub`` inside the box instead of under it, which a
vertical chain needs because its arrows run through the space below each box. ``style`` is ``solid`` or ``dashed``. ``side`` nudges a label above or
below its edge. Usage::

    python3 dagdiag.py spec.json out.svg
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Final

INK: Final = "#15161a"
INK2: Final = "#3d4049"
INK3: Final = "#6b6d76"
RULE: Final = "#9fb2c9"
FILL: Final = "#eef2f7"
RULE2: Final = "#c9a28f"
FILL2: Final = "#f6eee9"
RULE3: Final = "#8ea98e"
FILL3: Final = "#eaf1ea"
RULE4: Final = "#b9b2a4"
FILL4: Final = "#f3f0ea"
DEAD_RULE: Final = "#b9565b"
DEAD_FILL: Final = "#f7eced"
MONO: Final = "ui-monospace,'SF Mono',Menlo,monospace"
SANS: Final = "Inter,system-ui,sans-serif"

PALETTE: Final = {
    "op": (FILL, RULE),
    "data": (FILL2, RULE2),
    "state": (FILL3, RULE3),
    "guard": (FILL4, RULE4),
    "dead": (DEAD_FILL, DEAD_RULE),
}

COL_W: Final = 136
COL_GAP: Final = 54
ROW_H: Final = 58
ROW_GAP: Final = 30
PAD_X: Final = 18
PAD_Y: Final = 18


@dataclass(slots=True)
class Node:
    """One box on the grid."""

    id: str
    label: str
    col: int
    row: int
    sub: str = ""
    note: str = ""
    kind: str = "op"
    h: int = ROW_H
    span: int = 1
    subpos: str = "below"  # "below" the box, or "in" it, under the label


@dataclass(slots=True)
class Edge:
    """A directed connection between two node ids."""

    src: str
    dst: str
    label: str = ""
    style: str = "solid"
    side: str = "top"


@dataclass(slots=True)
class Spec:
    """A full diagram."""

    title: str = ""
    nodes: list[Node] = field(default_factory=list)
    edges: list[Edge] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    cols: list[int] = field(default_factory=list)

    @classmethod
    def from_json(cls, path: Path) -> "Spec":
        raw = json.loads(path.read_text(encoding="utf-8"))
        nodes = [Node(**n) for n in raw["nodes"]]
        edges = [
            Edge(
                src=e["from"],
                dst=e["to"],
                label=e.get("label", ""),
                style=e.get("style", "solid"),
                side=e.get("side", "top"),
            )
            for e in raw.get("edges", [])
        ]
        ids = {n.id for n in nodes}
        if len(ids) != len(nodes):
            raise ValueError("duplicate node id")
        for e in edges:
            for end in (e.src, e.dst):
                if end not in ids:
                    raise ValueError(f"edge names unknown node {end!r}")
        return cls(
            title=raw.get("title", ""),
            nodes=nodes,
            edges=edges,
            notes=raw.get("notes", []),
            cols=raw.get("cols", []),
        )


def _esc(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _wrap(label: str, width: int) -> list[str]:
    """Break a label into lines that fit a box, without hyphenating."""
    words, lines, line = label.split(), [], ""
    for w in words:
        trial = f"{line} {w}".strip()
        if len(trial) > width and line:
            lines.append(line)
            line = w
        else:
            line = trial
    if line:
        lines.append(line)
    return lines


class Layout:
    """Grid geometry: turns (col, row) into pixels."""

    def __init__(self, spec: Spec) -> None:
        ncol = max(n.col + n.span for n in spec.nodes)
        self.widths = spec.cols or [COL_W] * ncol
        if len(self.widths) < ncol:
            self.widths += [COL_W] * (ncol - len(self.widths))
        self.top = 30 if spec.title else 0
        self.rows: dict[int, int] = {}
        y = self.top + PAD_Y
        for r in sorted({n.row for n in spec.nodes}):
            self.rows[r] = y
            tallest = max(n.h for n in spec.nodes if n.row == r)
            has_sub = any(n.row == r and n.note or (n.row == r and n.sub and n.subpos != "in") for n in spec.nodes)
            y += tallest + (16 if has_sub else 0) + ROW_GAP
        self.height = y - ROW_GAP + PAD_Y + (18 * len(spec.notes))
        self.width = PAD_X * 2 + sum(self.widths) + COL_GAP * (ncol - 1)

    def x(self, col: int) -> int:
        return PAD_X + sum(self.widths[:col]) + COL_GAP * col

    def w(self, node: Node) -> int:
        return sum(self.widths[node.col : node.col + node.span]) + COL_GAP * (
            node.span - 1
        )

    def box(self, node: Node) -> tuple[int, int, int, int]:
        return self.x(node.col), self.rows[node.row], self.w(node), node.h


def render(spec: Spec) -> str:
    """Return the SVG document for one spec."""
    if not spec.nodes:
        raise ValueError("a diagram needs at least one node")
    lay = Layout(spec)
    by_id = {n.id: n for n in spec.nodes}

    out: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {lay.width} '
        f'{lay.height}" width="{lay.width}" height="{lay.height}" class="arch" '
        'role="img">',
        '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" '
        'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M0,0 L10,5 L0,10 z" fill="{INK3}"/></marker>'
        '<marker id="ahd" viewBox="0 0 10 10" refX="9" refY="5" '
        'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M0,0 L10,5 L0,10 z" fill="{DEAD_RULE}"/></marker></defs>',
    ]
    if spec.title:
        out.append(
            f'<text x="{PAD_X}" y="17" font-family="{SANS}" font-size="12" '
            f'font-weight="600" fill="{INK}">{_esc(spec.title)}</text>'
        )

    # edges first, so boxes sit on top of their arrowheads
    for e in spec.edges:
        a, b = by_id[e.src], by_id[e.dst]
        ax, ay, aw, ah = lay.box(a)
        bx, by_, bw, bh = lay.box(b)
        dead = "dead" in (a.kind, b.kind)
        stroke = DEAD_RULE if dead else INK3
        marker = "ahd" if dead else "ah"
        dash = ' stroke-dasharray="4 3"' if e.style == "dashed" else ""

        if a.row == b.row and a.col != b.col:
            left, right = (a, b) if a.col < b.col else (b, a)
            lx, ly, lw, lh = lay.box(left)
            rx, ry, _rw, rh = lay.box(right)
            x0, y0 = lx + lw + 4, ly + lh / 2
            x1, y1 = rx - 6, ry + rh / 2
            if abs(y0 - y1) < 1:
                path = f"M{x0},{y0:.0f} L{x1},{y1:.0f}"
            else:
                mid = (x0 + x1) / 2
                path = (
                    f"M{x0},{y0:.0f} L{mid:.0f},{y0:.0f} "
                    f"L{mid:.0f},{y1:.0f} L{x1},{y1:.0f}"
                )
            if a.col > b.col:  # a feedback edge runs right to left
                path = (
                    f"M{rx - 6},{ry + rh / 2:.0f} "
                    f"L{(rx + lx + lw) / 2:.0f},{ry + rh / 2:.0f} "
                    f"L{(rx + lx + lw) / 2:.0f},{ly + lh / 2:.0f} "
                    f"L{lx + lw + 4},{ly + lh / 2:.0f}"
                )
            lbx, lby = (x0 + x1) / 2, min(y0, y1) - 6
        elif a.col != b.col:
            # both row and column change, which is what a chain wrapping from
            # the foot of one column to the head of the next does. Going
            # through the boxes between them is not an option, so the path
            # leaves a side edge and turns in the channel between the columns.
            sx, sy, sw, sh = lay.box(a)
            tx2, ty2, tw2, th2 = lay.box(b)
            rightward = b.col > a.col
            x0 = (sx + sw + 4) if rightward else (sx - 4)
            x1 = (tx2 - 6) if rightward else (tx2 + tw2 + 6)
            y0, y1 = sy + sh / 2, ty2 + th2 / 2
            chan = (x0 + x1) / 2
            path = (
                f"M{x0:.0f},{y0:.0f} L{chan:.0f},{y0:.0f} "
                f"L{chan:.0f},{y1:.0f} L{x1:.0f},{y1:.0f}"
            )
            lbx, lby = chan, (y0 + y1) / 2 - 5
        else:
            # rows differ in the same column: leave the source's top or bottom
            # edge, turn once at the midline, and enter the target's facing edge
            sx, sy, sw, sh = lay.box(a)
            tx2, ty2, tw2, th2 = lay.box(b)
            x0, x1 = sx + sw / 2, tx2 + tw2 / 2
            if a.row < b.row:
                y0, y1 = sy + sh + 3, ty2 - 11
            else:
                y0, y1 = sy - 3, ty2 + th2 + 11
            if abs(x0 - x1) < 1:
                path = f"M{x0:.0f},{y0:.0f} L{x1:.0f},{y1:.0f}"
            else:
                mid = (y0 + y1) / 2
                path = (
                    f"M{x0:.0f},{y0:.0f} L{x0:.0f},{mid:.0f} "
                    f"L{x1:.0f},{mid:.0f} L{x1:.0f},{y1:.0f}"
                )
            lbx, lby = (x0 + x1) / 2 + 6, (y0 + y1) / 2 - 5

        out.append(
            f'<path d="{path}" stroke="{stroke}" stroke-width="1" fill="none"'
            f'{dash} marker-end="url(#{marker})"/>'
        )
        if e.label:
            horizontal = a.col != b.col
            anchor = "middle" if horizontal else "start"
            ty = lby + (0 if horizontal else 0)
            if horizontal and e.side == "bottom":
                ty = lby + 19
            out.append(
                f'<text x="{lbx:.0f}" y="{ty:.0f}" text-anchor="{anchor}" '
                f'font-family="{MONO}" font-size="9.5" fill="{INK2}">'
                f"{_esc(e.label)}</text>"
            )

    for n in spec.nodes:
        x, y, w, h = lay.box(n)
        fill, stroke = PALETTE.get(n.kind, PALETTE["op"])
        out.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1"/>'
        )
        lines = _wrap(n.label, max(10, int(w / 7.2)))
        inside = n.subpos == "in" and bool(n.sub)
        sublines = _wrap(n.sub, max(14, int(w / 5.6))) if inside else []
        block = len(lines) * 14 + (len(sublines) * 12 + 4 if inside else 0)
        ly = y + h / 2 - block / 2 + 11
        for j, ln in enumerate(lines):
            out.append(
                f'<text x="{x + w / 2:.0f}" y="{ly + j * 14:.0f}" '
                f'text-anchor="middle" font-family="{SANS}" font-size="11.5" '
                f'fill="{INK}">{_esc(ln)}</text>'
            )
        if inside:
            sy = ly + len(lines) * 14 + 2
            for j, ln in enumerate(sublines):
                out.append(
                    f'<text x="{x + w / 2:.0f}" y="{sy + j * 12:.0f}" '
                    f'text-anchor="middle" font-family="{MONO}" font-size="9.5" '
                    f'fill="{INK3}">{_esc(ln)}</text>'
                )
        elif n.sub:
            out.append(
                f'<text x="{x + w / 2:.0f}" y="{y + h + 13}" '
                f'text-anchor="middle" font-family="{MONO}" font-size="9.5" '
                f'fill="{INK3}">{_esc(n.sub)}</text>'
            )
        if n.note:
            out.append(
                f'<text x="{x + w / 2:.0f}" y="{y + h + (26 if n.sub else 13)}" '
                f'text-anchor="middle" font-family="{SANS}" font-size="9.5" '
                f'fill="{INK3}">{_esc(n.note)}</text>'
            )

    ny = lay.height - 18 * len(spec.notes) + 4
    for note in spec.notes:
        out.append(
            f'<text x="{PAD_X}" y="{ny}" font-family="{MONO}" font-size="9.5" '
            f'fill="{INK3}">{_esc(note)}</text>'
        )
        ny += 15

    out.append("</svg>")
    return "\n".join(out)


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    spec = Spec.from_json(Path(argv[1]))
    Path(argv[2]).write_text(render(spec) + "\n", encoding="utf-8")
    print(f"{argv[2]}: {len(spec.nodes)} nodes, {len(spec.edges)} edges")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
