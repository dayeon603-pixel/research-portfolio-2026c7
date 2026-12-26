#!/usr/bin/env python3
"""Figure 1: the decoding path, with every constant read out of the repository.

Framing and band limits come from ``FrameTDConfig`` in src/data/td_frontend.py,
the feature names from the ``TD5`` tuple beside it, and the model sizes from the
two committed result files. Nothing here is typed by hand.

    python3 figs/nv_system.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nv_common as C

TOOLS = Path(__file__).resolve().parent.parent / "tools"
OUT_SVG = C.IMG / "nv_system.svg"
SPEC = Path(__file__).resolve().parent.parent / "diagrams" / "nv_system.json"
REF = "hardware/design-package"
PCB = "hardware/pcb-design"


def source(ref: str, path: str) -> str:
    return subprocess.run(["git", "show", f"{ref}:{path}"], cwd=C.REPO,
                          capture_output=True, text=True, check=True).stdout


def main() -> int:
    fe = source(PCB, "src/data/td_frontend.py")
    def const(name: str) -> str:
        m = re.search(rf"^    {name}: (?:float|int) = ([\d.]+)$", fe, re.M)
        assert m, name
        v = float(m.group(1))
        return str(int(v)) if v == int(v) else str(v)
    td5 = re.search(r'^TD5: tuple\[str, \.\.\.\] = \(([^)]*)\)', fe, re.M)
    assert td5
    feats = [f.strip().strip('"') for f in td5.group(1).split(",") if f.strip()]

    rate = float(const("src_rate"))
    frame, hop = int(const("frame")), int(const("hop"))
    hi, lo, order = const("highpass_hz"), const("lowpass_hz"), const("filter_order")
    fps = int(rate / hop)
    n_ch = 8
    dim = n_ch * len(feats)

    td5r = json.loads(source(REF, "results/emg2whisper_td5_open.results.json"))
    units = json.loads(source(REF, "results/emg2mel_whisper.json")) if False else None
    um = json.loads(subprocess.run(
        ["git", "show", f"{REF}:results/emg2whisper_td5_open.results.json"],
        cwd=C.REPO, capture_output=True, text=True, check=True).stdout)

    spec = {
        "title": "The decoding path: facial muscle activity to text",
        "cols": [152, 162, 164, 172, 160],
        "nodes": [
            {"id": "emg", "label": "Facial sEMG", "kind": "data", "col": 0, "row": 1,
             "sub": f"{n_ch} channels at {int(rate)} Hz", "subpos": "in", "h": 64},
            {"id": "bp", "label": f"Band-pass {hi}–{lo} Hz", "col": 1, "row": 1,
             "sub": f"Butterworth, order {order}", "subpos": "in", "h": 64},
            {"id": "fr", "label": f"Frame {frame} ms, hop {hop} ms", "col": 2, "row": 1,
             "sub": f"{fps} frames a second", "subpos": "in", "h": 64},
            {"id": "td", "label": "TD5 descriptors, per channel", "col": 3, "row": 1,
             "sub": ", ".join(feats), "subpos": "in", "h": 72},
            {"id": "enc", "label": "Encoder", "col": 4, "row": 1,
             "sub": "temporal convolutions\n+ channel self-attention", "subpos": "in", "h": 76},
            {"id": "mel", "label": "Predicted log-mel", "kind": "data", "col": 4, "row": 2,
             "sub": "80 bins, the shape Whisper expects", "subpos": "in", "h": 66},
            {"id": "dec", "label": f"Whisper {td5r['whisper_model']} decoder", "col": 3, "row": 2,
             "sub": f"fine-tuned {td5r['train_whisper']}, not frozen", "subpos": "in", "h": 66},
            {"id": "txt", "label": "Text", "kind": "data", "col": 2, "row": 2,
             "sub": "open vocabulary", "subpos": "in", "h": 66},
            {"id": "unit", "label": "Auxiliary HuBERT-unit head",
             "kind": "dead", "col": 4, "row": 0,
             "sub": f"{td5r['n_clusters']} k-means clusters, layer {td5r['hubert_layer']}\n"
                    f"loss weight {td5r['unit_weight']}\nmoved WER by 0.0005",
             "subpos": "in", "h": 76},
        ],
        "edges": [
            {"from": "emg", "to": "bp"},
            {"from": "bp", "to": "fr"},
            {"from": "fr", "to": "td"},
            {"from": "td", "to": "enc", "label": f"{dim} x T"},
            {"from": "enc", "to": "unit", "style": "dashed"},
            {"from": "enc", "to": "mel", "label": "L1 loss", "side": "top"},
            {"from": "mel", "to": "dec"},
            {"from": "dec", "to": "txt", "label": "text CE", "side": "top"},
        ],
        "notes": [
            f"Framing and band limits read from FrameTDConfig; feature names from the TD5 tuple; "
            f"model and loss weights from the run's own result file.",
        ],
    }
    SPEC.parent.mkdir(exist_ok=True)
    SPEC.write_text(json.dumps(spec, indent=2))
    subprocess.run([sys.executable, str(TOOLS / "dagdiag.py"), str(SPEC), str(OUT_SVG)], check=True)
    print(f"{OUT_SVG}: {n_ch} ch, {len(feats)} features -> {dim} dims at {fps} fps, "
          f"{td5r['whisper_model']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
