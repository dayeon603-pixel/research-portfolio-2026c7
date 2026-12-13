#!/usr/bin/env python3
"""Render a layer-stack architecture diagram to SVG.

The portfolio's diagrams are generated from a spec so that every page draws the
same way and no SVG is hand-assembled. A spec is a list of stages; each stage
carries a label, an optional shape string (the tensor or packet shape) and an
optional note printed under the box.

Usage:
    python3 archdiag.py spec.json out.svg
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Final, Literal

INK: Final = "#15161a"
INK3: Final = "#6b6d76"
RULE: Final = "#9fb2c9"
FILL: Final = "#eef2f7"
FILL2: Final = "#f6eee9"
RULE2: Final = "#c9a28f"
MONO: Final = "ui-monospace,'SF Mono',Menlo,monospace"
SANS: Final = "Inter,system-ui,sans-serif"

BOX_W: Final = 118
GAP: Final = 34
PAD_X: Final = 18
PAD_Y: Final = 22
LANE_H: Final = 150


@dataclass(slots=True)
class Stage:
    """One box in the diagram."""

    label: str
    shape: str = ""
    note: str = ""
    kind: Literal["data", "op"] = "op"
    height: int = 56


@dataclass(slots=True)
class Spec:
    """A full diagram: a title and a left-to-right chain of stages."""

    title: str = ""
    stages: list[Stage] = field(default_factory=list)
    caption_shapes: bool = True

    @classmethod
    def from_json(cls, path: Path) -> "Spec":
        raw = json.loads(path.read_text(encoding="utf-8"))
        return cls(
            title=raw.get("title", ""),
            stages=[Stage(**s) for s in raw["stages"]],
            caption_shapes=raw.get("caption_shapes", True),
        )


def _esc(text: str) -> str:
    return (
        text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    )


def _wrap(label: str, width: int = 16) -> list[str]:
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


def render(spec: Spec) -> str:
    """Return the SVG document for one spec."""
    if not spec.stages:
        raise ValueError("a diagram needs at least one stage")

    n = len(spec.stages)
    width = PAD_X * 2 + n * BOX_W + (n - 1) * GAP
    height = LANE_H + (28 if spec.title else 0)
    top = 28 if spec.title else 0

    out: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" class="arch" role="img">',
        '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" '
        'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M0,0 L10,5 L0,10 z" fill="{INK3}"/></marker></defs>',
    ]
    if spec.title:
        out.append(
            f'<text x="{PAD_X}" y="16" font-family="{SANS}" font-size="12" '
            f'font-weight="600" fill="{INK}">{_esc(spec.title)}</text>'
        )

    for i, st in enumerate(spec.stages):
        x = PAD_X + i * (BOX_W + GAP)
        y = top + PAD_Y + (56 - st.height) // 2
        fill, stroke = (FILL2, RULE2) if st.kind == "data" else (FILL, RULE)
        out.append(
            f'<rect x="{x}" y="{y}" width="{BOX_W}" height="{st.height}" rx="2" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1"/>'
        )
        lines = _wrap(st.label)
        ly = y + st.height / 2 - (len(lines) - 1) * 7 + 4
        for j, ln in enumerate(lines):
            out.append(
                f'<text x="{x + BOX_W / 2:.0f}" y="{ly + j * 14:.0f}" '
                f'text-anchor="middle" font-family="{SANS}" font-size="11.5" '
                f'fill="{INK}">{_esc(ln)}</text>'
            )
        if st.shape:
            out.append(
                f'<text x="{x + BOX_W / 2:.0f}" y="{y + st.height + 15}" '
                f'text-anchor="middle" font-family="{MONO}" font-size="10" '
                f'fill="{INK3}">{_esc(st.shape)}</text>'
            )
        if st.note:
            out.append(
                f'<text x="{x + BOX_W / 2:.0f}" y="{y + st.height + 29}" '
                f'text-anchor="middle" font-family="{SANS}" font-size="10" '
                f'fill="{INK3}">{_esc(st.note)}</text>'
            )
        if i < n - 1:
            ax, ay = x + BOX_W + 5, y + st.height / 2
            out.append(
                f'<path d="M{ax},{ay:.0f} L{ax + GAP - 11},{ay:.0f}" '
                f'stroke="{INK3}" stroke-width="1" fill="none" marker-end="url(#ah)"/>'
            )

    out.append("</svg>")
    return "\n".join(out)


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    spec = Spec.from_json(Path(argv[1]))
    Path(argv[2]).write_text(render(spec) + "\n", encoding="utf-8")
    print(f"{argv[2]}: {len(spec.stages)} stages")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
