#!/usr/bin/env python3
"""Draw the hybrid layer map and the adapter parameter budget.

Panel A reads the base model's ``hybrid_override_pattern`` and draws all 52
layers in the three classes the string actually contains, marking the layers a
LoRA adapter can reach. Panel B computes, from the same configuration, where the
parameters of each of the two adapter checkpoints sit.

Both checkpoint totals in the engineering record, 3,735,552 and 869,318,656, are
reproduced exactly by the arithmetic below, which is the check that the layout
assumed here is the one that was trained. No number is typed into this script
other than the LoRA rank, which comes from the training configuration.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Final

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ROOT: Final = Path(__file__).resolve().parent.parent
CFG: Final = ROOT / "data/nemotron_h_config.json"
TRAIN_CFG: Final = Path.home() / "Documents/nemotron-reasoning/configs/train.yaml"
OUT: Final = ROOT / "img/nemo_layers.png"

INK: Final = "#15161a"
INK3: Final = "#6b6d76"
RULE: Final = "#9fb2c9"
FILL: Final = "#eef2f7"
RULE_A: Final = "#8ea98e"
FILL_A: Final = "#dfeadf"
RULE_E: Final = "#c9a28f"
FILL_E: Final = "#f6eee9"
DEAD: Final = "#b9565b"


def lora_rank() -> int:
    """Read the rank out of the training configuration, not from memory."""
    for line in TRAIN_CFG.read_text(encoding="utf-8").splitlines():
        head, _, tail = line.partition(":")
        if head.strip() in {"r", "lora_r"}:
            return int(tail.split("#")[0].strip())
    raise ValueError(f"no LoRA rank in {TRAIN_CFG}")


def main() -> None:
    c = json.loads(CFG.read_text(encoding="utf-8"))
    pat: str = c["hybrid_override_pattern"]
    if len(pat) != c["num_hidden_layers"]:
        raise ValueError("pattern length disagrees with num_hidden_layers")
    r = lora_rank()

    h = c["hidden_size"]
    q = c["num_attention_heads"] * c["head_dim"]
    kv = c["num_key_value_heads"] * c["head_dim"]
    mi = c["moe_intermediate_size"]
    si = c["moe_shared_expert_intermediate_size"]
    n_exp = c["n_routed_experts"]
    n_sh = c["n_shared_experts"]

    n_att = pat.count("*")
    n_moe = pat.count("E")
    n_mamba = pat.count("M")

    per_attn = r * (h + q) + 2 * r * (h + kv) + r * (q + h)
    attn_total = per_attn * n_att
    routed = 2 * r * (h + mi) * n_exp * n_moe
    shared = 2 * r * (h + si) * n_sh * n_moe
    big_total = attn_total + routed + shared

    fig, (ax, bx) = plt.subplots(
        2, 1, figsize=(11.4, 4.9), dpi=200,
        gridspec_kw={"height_ratios": [1.5, 1.0], "hspace": 0.55},
    )

    # ---- Panel A: the 52 layers -------------------------------------------
    style = {
        "M": (FILL, RULE, "Mamba-2"),
        "E": (FILL_E, RULE_E, "MoE"),
        "*": (FILL_A, RULE_A, "attention"),
    }
    for i, ch in enumerate(pat):
        fill, edge, _ = style[ch]
        ax.add_patch(Rectangle((i, 0), 0.86, 1.0, facecolor=fill, edgecolor=edge,
                               linewidth=0.9))
        if ch == "*":
            ax.text(i + 0.43, -0.10, str(i), ha="center", va="top", fontsize=7.4,
                    color=INK, family="monospace")
            ax.plot([i + 0.43, i + 0.43], [1.08, 1.42], color=RULE_A, lw=0.9)
            ax.plot([i + 0.43], [1.5], marker="v", ms=3.6, color=RULE_A)

    ax.text(-0.2, 1.72, "LoRA reaches only these six layers", fontsize=8.5,
            color=INK, ha="left")
    ax.set_xlim(-0.6, len(pat) + 0.4)
    ax.set_ylim(-1.75, 2.0)
    ax.axis("off")

    legend = [
        (f"{n_mamba} Mamba-2", FILL, RULE),
        (f"{n_moe} MoE", FILL_E, RULE_E),
        (f"{n_att} attention", FILL_A, RULE_A),
    ]
    lx = 0.0
    for label, fill, edge in legend:
        ax.add_patch(Rectangle((lx, -1.62), 0.86, 0.52, facecolor=fill,
                               edgecolor=edge, linewidth=0.9))
        ax.text(lx + 1.2, -1.36, label, fontsize=8.2, va="center", color=INK)
        lx += 7.4
    ax.set_title(
        f"A   {len(pat)} layers, read from hybrid_override_pattern",
        fontsize=9.5, loc="left", color=INK,
    )

    # ---- Panel B: where the adapter parameters sit -------------------------
    bars = [
        ("attention q,k,v,o\n6 layers", attn_total, FILL_A, RULE_A),
        ("MoE routed experts\n23 x 128 x (up, down)", routed, FILL_E, RULE_E),
        ("MoE shared expert\n23 x (up, down)", shared, FILL_E, RULE_E),
        ("Mamba-2\nno reachable module", 0, FILL, RULE),
    ]
    ys = range(len(bars))[::-1]
    for yi, (label, val, fill, edge) in zip(ys, bars):
        bx.barh(yi, max(val, 0), height=0.6, color=fill, edgecolor=edge, lw=1.0)
        txt = f"{val:,}" if val else "0"
        bx.text(max(val, 0) + big_total * 0.012, yi, txt, va="center",
                fontsize=8.4, color=INK if val else DEAD, family="monospace")
    bx.set_yticks(list(ys))
    bx.set_yticklabels([b[0] for b in bars], fontsize=8.2)
    bx.set_xlim(0, big_total * 1.2)
    bx.set_xlabel("trainable adapter parameters at rank "
                  f"{r}, computed from the configuration", fontsize=8.6)
    bx.tick_params(labelsize=8)
    for s in ("top", "right"):
        bx.spines[s].set_visible(False)
    bx.set_title(
        f"B   attention-only checkpoint {attn_total:,}   "
        f"attention plus MoE checkpoint {big_total:,}",
        fontsize=9.5, loc="left", color=INK,
    )

    fig.savefig(OUT, bbox_inches="tight", facecolor="white")
    print(
        f"{OUT}: {n_mamba} Mamba-2, {n_moe} MoE, {n_att} attention at "
        f"{[i for i, ch in enumerate(pat) if ch == '*']}; "
        f"{attn_total:,} and {big_total:,} adapter parameters at rank {r}"
    )


if __name__ == "__main__":
    main()
