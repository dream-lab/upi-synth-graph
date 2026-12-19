"""Plot the four released UPISynth distributions as one figure.

Usage: python3 figures/plot_distributions.py [distributions_dir] [output_dir]
Defaults: distributions/ and figures/ relative to the repository root.
Writes upi-distributions.svg and upi-distributions.png.
"""
import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "distributions")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "figures")

SERIES = "#257de0"
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e6e6e6"


def load(name):
    rows = []
    with open(os.path.join(DIST, name)) as fh:
        for line in fh:
            if line.strip():
                b, s = line.split()
                merged = b.startswith("<=") or b.startswith(">=")
                k = int(b.replace("<=", "").replace(">=", ""))
                rows.append((b, k, float(s), merged))
    return rows


def count_range(k):
    lo = 1 if k == 0 else math.ceil(2 ** (k - 0.5))
    hi = math.ceil(2 ** (k + 0.5)) - 1
    return str(lo) if lo == hi else f"{lo}\u2013{hi}"


def tick(b, k, merged, ranges):
    if not ranges:
        return b.replace("<=", "\u2264").replace(">=", "\u2265").replace("-", "\u2212")
    if merged:
        return f"\u2265{math.ceil(2 ** (k - 0.5))}"
    return count_range(k)


def panel(ax, rows, title, xlabel, ranges=False, rotate=0, label_merged=True):
    xs = range(len(rows))
    for x, (b, k, s, merged) in zip(xs, rows):
        ax.bar(x, s * 100, width=0.72, color=SERIES, edgecolor="white",
               linewidth=0, hatch="////" if merged else None, zorder=2)
        if merged and label_merged:
            ax.annotate(f"{s * 100:.2g}%", (x, s * 100), xytext=(0, 3),
                        textcoords="offset points", ha="center", va="bottom",
                        fontsize=8, color=TEXT_2)
    ax.set_xticks(list(xs))
    ax.set_xticklabels([tick(b, k, m, ranges) for b, k, _, m in rows],
                       rotation=rotate, ha="right" if rotate else "center",
                       rotation_mode="anchor")
    ax.set_title(title, loc="left", fontsize=11, color=TEXT, pad=8)
    ax.set_xlabel(xlabel, fontsize=9, color=TEXT_2)
    ax.set_ylabel("Share (%)", fontsize=9, color=TEXT_2)
    ax.grid(axis="y", color=GRID, linewidth=0.8, zorder=0)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("#bbbbbb")
    ax.tick_params(colors=TEXT_2, labelsize=8, length=0)
    ax.margins(x=0.02)
    ax.set_ylim(0, None)


def main():
    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.2), facecolor="white")

    hour = load("upiHourOfDay.dat")
    panel(axes[0][0], hour, "Hour of day", "Hour (0\u201323)", label_merged=False)
    axes[0][0].set_xticks(range(0, 24, 3))
    axes[0][0].set_xticklabels([str(h) for h in range(0, 24, 3)])

    panel(axes[0][1], load("upiAmountLog2Bins.dat"), "Transfer amount",
          r"Bin $k$: amount $\approx 2^k \times$ p99")

    panel(axes[1][0], load("upiDegreeLog2Bins.dat"), "Transfers per payer in the window",
          "Number of transfers", ranges=True, rotate=35)

    panel(axes[1][1], load("upiRepetitionLog2Bins.dat"), "Transfers per (payer, payee) pair",
          "Number of transfers", ranges=True, rotate=35)

    fig.text(0.01, 0.005,
             "Merged tail bins (\u2264k, \u2265k) are hatched and labelled with their share; in the lower panels "
             "they are too small to show as bars. Shares in each panel sum to 100% up to rounding.",
             fontsize=8, color=TEXT_2)
    fig.tight_layout(rect=(0, 0.025, 1, 1), h_pad=2.0, w_pad=2.5)

    os.makedirs(OUT, exist_ok=True)
    fig.savefig(os.path.join(OUT, "upi-distributions.svg"), facecolor="white",
                metadata={"Date": None, "Creator": None})
    fig.savefig(os.path.join(OUT, "upi-distributions.png"), dpi=160, facecolor="white",
                metadata={"Software": None})


if __name__ == "__main__":
    main()
