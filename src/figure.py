"""README figure: reliability of plain whiff% vs the adaptation cost (EP colors)."""
import json
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
NAVY, GOLD, GRAY, OFF, INK, LIGHT = "#0B1B33", "#B8862A", "#8A8F98", "#F5F3EC", "#1E2530", "#C9CED8"


def main():
    r = json.loads((ROOT / "output" / "results.json").read_text(encoding="utf-8"))
    rows = [("Plain whiff%\nyear to year", lambda x: x["year_to_year"]["whiff"]["r"]),
            ("Plain whiff%, same hitters\nand same swings, within season", lambda x: x["matched_whiff"]["r"]),
            ("Adaptation cost\nwithin season", lambda x: x["split_half"]["cost_r"]),
            ("Adaptation cost\nyear to year", lambda x: x["year_to_year"]["cost"]["r"])]
    series = [("Offspeed after a pitch 8+ mph faster", r["offspeed_after_faster"], NAVY, -0.13),
              ("Fastball after a pitch 8+ mph slower", r["fastball_after_slower"], GOLD, 0.13)]
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    fig, ax = plt.subplots(figsize=(10.5, 5.6), dpi=170)
    fig.patch.set_facecolor(OFF)
    ax.set_facecolor(OFF)
    for name, res, col, off in series:
        for i, (_, f) in enumerate(rows):
            v = f(res)
            ax.plot([0, v], [i + off, i + off], color=LIGHT, lw=2, zorder=1)
            ax.scatter([v], [i + off], s=80, color=col, edgecolor=OFF, linewidth=2, zorder=3,
                       label=name if i == 0 else None)
            ax.text(max(v, 0) + 0.02, i + off, f"{abs(v) if abs(v) < 0.005 else v:.2f}", va="center", fontsize=9, color=INK)
    ax.axvline(0.30, color=GRAY, lw=1.4, ls="--")
    ax.text(0.31, -0.45, "pre-set bar: r = 0.30", fontsize=8.5, color=INK, va="center")
    ax.axvline(0, color=INK, lw=0.8)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([t for t, _ in rows])
    ax.invert_yaxis()
    ax.set_xlim(-0.1, 0.95)
    ax.set_xlabel("Reliability (correlation between two samples of the same hitters)", color=INK)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=INK, length=0)
    ax.grid(axis="x", color=LIGHT, lw=0.6)
    ax.set_axisbelow(True)
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    fig.suptitle("Whiff% is a skill. Adapting to a velocity change is not, with Statcast.",
                 x=0.01, ha="left", fontsize=13, fontweight="bold", color=NAVY)
    fig.text(0.01, 0.015, "Statcast 2023–26, regular season, 2.86M pitches. Cost = whiff on swings after a big velocity change "
             "minus after a similar-speed pitch, same pitch class.  ·  Emerson Performance", fontsize=7.8, color=INK)
    fig.tight_layout(rect=(0, 0.035, 1, 0.94))
    fig.savefig(ROOT / "figures" / "adaptability_reliability.png", facecolor=OFF)


if __name__ == "__main__":
    main()
