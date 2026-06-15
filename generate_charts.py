# generate_charts.py
# Publication-ready charts for IEEE paper — AdversarialMAS
# Generates 6 figures at 300 DPI
#
# Usage: python generate_charts.py
# Output: charts/ folder with 6 PNG files

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

CHARTS_DIR = "charts"
os.makedirs(CHARTS_DIR, exist_ok=True)

# ── Design constants ──────────────────────────────────────────────────────────
# IEEE single column = 3.5in, double column = 7.16in

DPI        = 300
COL_WIDTH  = 7.16
HALF_WIDTH = COL_WIDTH * 0.55
FONT_BASE  = 8
FONT_LABEL = 9
FONT_TITLE = 10
FONT_TICK  = 8
FONT_ANNOT = 7.5

METHODS      = ["Single LLM", "Sequential", "AdversarialMAS", "Self-Refine"]
METHOD_SHORT = ["Single LLM", "Sequential", "AdversarialMAS", "Self-Refine"]
DOMAINS      = ["Startup\nStrategy", "Research\nProposal", "Software\nDesign"]

# Colorblind-safe palette
COLORS = ["#4C72B0", "#DD8452", "#55A868", "#C44E52"]

plt.rcParams.update({
    "font.family":    "serif",
    "font.size":      FONT_BASE,
    "axes.titlesize": FONT_TITLE,
    "axes.labelsize": FONT_LABEL,
    "xtick.labelsize":FONT_TICK,
    "ytick.labelsize":FONT_TICK,
    "legend.fontsize":FONT_BASE,
    "figure.dpi":     DPI,
    "savefig.dpi":    DPI,
    "axes.linewidth": 0.6,
    "grid.linewidth": 0.4,
    "lines.linewidth":1.0,
    "patch.linewidth":0.5,
})

def save(fig, name):
    path = os.path.join(CHARTS_DIR, name)
    fig.savefig(path, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  Saved: {path}")

def style_ax(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_linewidth(0.6)
    ax.spines["bottom"].set_linewidth(0.6)
    ax.yaxis.grid(True, linestyle="--", linewidth=0.4, alpha=0.6, zorder=0)
    ax.set_axisbelow(True)

def annotate_bars(ax, bars, fmt="{:.2f}", offset_frac=0.012, y_range=1.0):
    offset = y_range * offset_frac
    for bar in bars:
        h = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            h + offset,
            fmt.format(h),
            ha="center", va="bottom",
            fontsize=FONT_ANNOT + 1, fontweight="bold",
            color="#222222"
        )

def grouped_bars(ax, data_dict, x_labels, y_label, y_lim, y_ticks,
                 legend_loc="upper left"):
    n = len(x_labels)
    x = np.arange(n)
    total_w = 0.72
    w = total_w / len(METHODS)
    offsets = np.linspace(-total_w/2 + w/2, total_w/2 - w/2, len(METHODS))
    y_range = y_lim[1] - y_lim[0]

    for i, method in enumerate(METHODS):
        vals = data_dict[method]
        bars = ax.bar(x + offsets[i], vals, w,
                      color=COLORS[i], label=method,
                      edgecolor="white", linewidth=0.5, zorder=3)
        annotate_bars(ax, bars, y_range=y_range)

    ax.set_xticks(x)
    ax.set_xticklabels(x_labels)
    ax.set_ylabel(y_label)
    ax.set_ylim(*y_lim)
    ax.set_yticks(y_ticks)
    ax.legend(loc=legend_loc, framealpha=0.9, edgecolor="none", ncol=2)


# ── DATA ─────────────────────────────────────────────────────────────────────

judge_by_domain = {
    "Single LLM":    [4.00, 4.00, 4.00],
    "Sequential":    [4.00, 4.00, 4.00],
    "AdversarialMAS":[4.08, 4.20, 4.30],
    "Self-Refine":   [4.00, 4.00, 4.40],
}

auto_by_domain = {
    "Single LLM":    [0.64, 0.74, 0.67],
    "Sequential":    [0.67, 0.76, 0.72],
    "AdversarialMAS":[0.67, 0.76, 0.68],
    "Self-Refine":   [0.66, 0.77, 0.68],
}

judge_overall = {
    "Single LLM":    4.00,
    "Sequential":    4.00,
    "AdversarialMAS":4.19,
    "Self-Refine":   4.13,
}

auto_overall = {
    "Single LLM":    0.68,
    "Sequential":    0.72,
    "AdversarialMAS":0.70,
    "Self-Refine":   0.70,
}

dimensions = {
    "Quality":      [4.00, 4.00, 4.13, 4.13],
    "Usefulness":   [4.00, 4.00, 4.13, 4.13],
    "Coherence":    [4.20, 4.07, 4.53, 4.13],
    "Faithfulness": [4.27, 4.14, 4.60, 4.20],
}


# ── Fig 1: LLM Judge by domain ────────────────────────────────────────────────

def chart1_judge_by_domain():
    fig, ax = plt.subplots(figsize=(COL_WIDTH, 3.2))
    style_ax(ax)
    grouped_bars(
        ax, judge_by_domain, DOMAINS,
        y_label="LLM-as-Judge Score (1–5)",
        y_lim=(3.6, 4.9),
        y_ticks=[3.6, 3.8, 4.0, 4.2, 4.4, 4.6, 4.8],
    )
    ax.set_title(
        "Fig. 1. LLM-as-Judge overall quality scores by domain and method.",
        loc="left", pad=6, fontsize=FONT_BASE, style="italic"
    )
    fig.tight_layout()
    save(fig, "fig1_judge_by_domain.png")


# ── Fig 2: Automated metrics by domain ───────────────────────────────────────

def chart2_auto_by_domain():
    fig, ax = plt.subplots(figsize=(COL_WIDTH, 3.2))
    style_ax(ax)
    grouped_bars(
        ax, auto_by_domain, DOMAINS,
        y_label="Composite Automated Score (0–1)",
        y_lim=(0.52, 0.88),
        y_ticks=[0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85],
    )
    ax.set_title(
        "Fig. 2. Automated structural metric scores by domain and method.",
        loc="left", pad=6, fontsize=FONT_BASE, style="italic"
    )
    fig.tight_layout()
    save(fig, "fig2_auto_by_domain.png")


# ── Fig 3: Dimension breakdown ────────────────────────────────────────────────

def chart3_dimensions():
    dim_data = {m: [dimensions[d][i] for d in dimensions]
                for i, m in enumerate(METHODS)}
    fig, ax = plt.subplots(figsize=(COL_WIDTH, 3.4))
    style_ax(ax)
    grouped_bars(
        ax, dim_data, list(dimensions.keys()),
        y_label="Score (1–5)",
        y_lim=(3.6, 5.1),
        y_ticks=[3.6, 3.8, 4.0, 4.2, 4.4, 4.6, 4.8, 5.0],
    )
    ax.set_title(
        "Fig. 3. LLM-as-Judge scores across evaluation dimensions (averaged across domains).",
        loc="left", pad=6, fontsize=FONT_BASE, style="italic"
    )
    fig.tight_layout()
    save(fig, "fig3_dimensions.png")


# ── Fig 4a: LLM Judge overall ─────────────────────────────────────────────────

def chart4a_judge_overall():
    fig, ax = plt.subplots(figsize=(HALF_WIDTH, 3.4))
    style_ax(ax)

    x = np.arange(len(METHODS))
    w = 0.52
    vals = [judge_overall[m] for m in METHODS]
    bars = ax.bar(x, vals, w, color=COLORS,
                  edgecolor="white", linewidth=0.5, zorder=3)
    annotate_bars(ax, bars, y_range=1.1)

    ax.set_xticks(x)
    ax.set_xticklabels(METHOD_SHORT, fontsize=FONT_TICK)
    ax.set_ylabel("Average LLM-as-Judge Score (1–5)")
    ax.set_ylim(3.6, 4.7)
    ax.set_yticks([3.6, 3.8, 4.0, 4.2, 4.4, 4.6])
    ax.set_title(
        "Fig. 4. Overall content quality\n(LLM-as-Judge, all domains averaged).",
        loc="left", pad=6, fontsize=FONT_BASE, style="italic"
    )
    fig.tight_layout()
    save(fig, "fig4a_judge_overall.png")


# ── Fig 4b: Automated metrics overall ────────────────────────────────────────

def chart4b_auto_overall():
    fig, ax = plt.subplots(figsize=(HALF_WIDTH, 3.4))
    style_ax(ax)

    x = np.arange(len(METHODS))
    w = 0.52
    vals = [auto_overall[m] for m in METHODS]
    bars = ax.bar(x, vals, w, color=COLORS,
                  edgecolor="white", linewidth=0.5, zorder=3)
    annotate_bars(ax, bars, y_range=0.32)

    ax.set_xticks(x)
    ax.set_xticklabels(METHOD_SHORT, fontsize=FONT_TICK)
    ax.set_ylabel("Composite Automated Score (0–1)")
    ax.set_ylim(0.55, 0.82)
    ax.set_yticks([0.55, 0.60, 0.65, 0.70, 0.75, 0.80])
    ax.set_title(
        "Fig. 5. Overall structural metrics\n(automated score, all domains averaged).",
        loc="left", pad=6, fontsize=FONT_BASE, style="italic"
    )
    fig.tight_layout()
    save(fig, "fig4b_auto_overall.png")


# ── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("Generating publication-ready charts...\n")
    chart1_judge_by_domain()
    chart2_auto_by_domain()
    chart3_dimensions()
    chart4a_judge_overall()
    chart4b_auto_overall()
    print(f"\nAll 5 charts saved to: {CHARTS_DIR}/")
    print("DPI: 300 — ready for IEEE submission.")