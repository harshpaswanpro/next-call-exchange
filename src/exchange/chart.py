"""One picture for the README."""
from __future__ import annotations

from pathlib import Path

from .rules import RULES


def draw(s: dict, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    b = s["trial"]["headline"]
    rows = sorted(RULES, key=lambda k: b["yes"][k])
    fig, ax = plt.subplots(figsize=(9, 3.8), dpi=150)
    ax.barh(range(len(rows)), [b["yes"][k] for k in rows], height=0.6, color=["#9c4a1a" if k == "queue" else "#d8cdc3" for k in rows])
    for i, k in enumerate(rows):
        ax.text(b["yes"][k] + 22, i, f"{b['yes'][k]:,}", va="center", fontsize=11, color="#2c1a12")
    ax.set_xlim(0, max(b["yes"].values()) * 1.12)
    ax.set_yticks(range(len(rows)), [RULES[k] for k in rows], fontsize=11, color="#2c1a12")
    ax.set_title("The same number of calls, very different results", loc="left", fontsize=13.5, fontweight="bold", color="#2c1a12", pad=26)
    ax.text(0, 1.05, f"People who said yes within {b['calls']:,} calls, {len(s['trial']['months'])} monthly tests added up", transform=ax.transAxes, fontsize=9.5, color="#6b564b")
    ax.set_xticks([])
    ax.tick_params(length=0)
    for side in ax.spines.values():
        side.set_visible(False)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)
