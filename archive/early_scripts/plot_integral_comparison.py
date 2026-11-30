"""
Publication-Quality Integral Comparison Figures
================================================
Generates three figure types for thesis inclusion:

1. Per-scenario subplots with shaded error regions
2. Summary bar chart comparing IAE across all scenarios
3. Cumulative error plots showing where skipping wins over time
4. LaTeX-formatted table printed to stdout

Usage:
    python plot_integral_comparison.py
"""

import sys
import io
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

from kth_order_slwe import KOrderSLWE
from slwe_skipping import KOrderSLWESkip
from integral_comparison import compute_all_metrics
from test_skipping_scenarios import (
    SCENARIOS, NUM_STATES, ORDER, LAMBDA_PARAM, LOOKBACK_W, CONTEXT, TARGET, THRESHOLD,
    run_comparison,
)

# ─────────────────────────────────────────────────────────
# Style
# ─────────────────────────────────────────────────────────
plt.rcParams.update({
    "font.family": "serif",
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.labelsize": 10,
    "legend.fontsize": 8,
    "figure.dpi": 150,
})

COLOR_TRUE = "#2ca02c"
COLOR_STD  = "#1f77b4"
COLOR_SKIP = "#d62728"


def gather_results():
    """Run all scenarios and collect results + metrics."""
    results = []
    for build_scenario in SCENARIOS:
        seq, true_p, title = build_scenario()
        h_std, h_skip = run_comparison(
            seq, NUM_STATES, ORDER, LAMBDA_PARAM, LOOKBACK_W, CONTEXT, TARGET, THRESHOLD
        )
        metrics = compute_all_metrics(h_std, h_skip, true_p, window=150)
        results.append({
            "title": title,
            "seq": seq,
            "true_p": true_p,
            "h_std": h_std,
            "h_skip": h_skip,
            "metrics": metrics,
        })
    return results


# ─────────────────────────────────────────────────────────
# Figure 1 – Shaded error region subplots
# ─────────────────────────────────────────────────────────

def plot_shaded_error_subplots(results):
    fig, axes = plt.subplots(3, 2, figsize=(14, 16))
    axes = axes.flatten()

    for idx, r in enumerate(results):
        ax = axes[idx]
        steps = np.arange(len(r["seq"]))
        true_p = r["true_p"]
        h_std  = r["h_std"]
        h_skip = r["h_skip"]
        m      = r["metrics"]

        # Shaded error regions
        ax.fill_between(steps, h_std,  true_p, alpha=0.15, color=COLOR_STD,
                        label=f'Std error area (IAE={m["iae_std"]:.1f})')
        ax.fill_between(steps, h_skip, true_p, alpha=0.15, color=COLOR_SKIP,
                        label=f'Skip error area (IAE={m["iae_skip"]:.1f})')

        # Curves
        ax.plot(steps, true_p, color=COLOR_TRUE, alpha=0.4,  linewidth=2.5, label='True P')
        ax.plot(steps, h_std,  color=COLOR_STD,  alpha=0.75, linewidth=1.2, label='Standard SLWE')
        ax.plot(steps, h_skip, color=COLOR_SKIP,  alpha=0.75, linewidth=1.2, linestyle='--',
                label=f'Skipping (lookback={LOOKBACK_W})')

        # Shift markers
        shift_pts = np.where(np.diff(true_p) != 0)[0] + 1
        for sp in shift_pts[:10]:
            ax.axvline(x=sp, color='grey', linestyle=':', alpha=0.3)

        ax.set_title(r["title"], fontweight='bold')
        ax.set_xlabel("Time Step")
        ax.set_ylabel("P(3 | [2, 1])")
        ax.set_ylim(-0.05, 1.15)
        ax.legend(fontsize=7, loc='upper right')
        ax.grid(True, linestyle=':', alpha=0.4)

    fig.suptitle("SLWE vs. Skipping — Shaded Error Regions (Integral of |Estimate − True|)",
                 fontsize=13, fontweight='bold', y=0.995)
    plt.tight_layout(rect=[0, 0, 1, 0.98])
    plt.savefig("fig_shaded_errors.png", dpi=150, bbox_inches='tight')
    plt.show()


# ─────────────────────────────────────────────────────────
# Figure 2 – Summary bar chart (IAE comparison)
# ─────────────────────────────────────────────────────────

def plot_bar_chart(results):
    titles = [r["title"] for r in results]
    iae_std  = [r["metrics"]["iae_std"]  for r in results]
    iae_skip = [r["metrics"]["iae_skip"] for r in results]

    # Shorten titles for the x-axis
    short_titles = [t.split("(")[0].strip() for t in titles]

    x = np.arange(len(titles))
    width = 0.35

    fig, ax = plt.subplots(figsize=(12, 5))
    # Improvement annotations above bars
    for i, (s, k) in enumerate(zip(iae_std, iae_skip)):
        if s > 0:
            imp = (s - k) / s * 100
            color = COLOR_TRUE if imp > 0 else 'black'
            ax.text(x[i] + width/2, k + max(iae_std) * 0.02,
                    f'{imp:+.1f}%', ha='center', va='bottom',
                    fontsize=8, fontweight='bold', color=color)

    ax.set_ylabel("Integrated Absolute Error (IAE)")
    ax.set_title("IAE Comparison Across Scenarios", fontsize=13, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(short_titles, rotation=15, ha='right', fontsize=9)
    ax.legend()
    ax.grid(axis='y', linestyle=':', alpha=0.4)
    ax.set_axisbelow(True)

    plt.tight_layout()
    plt.savefig("fig_iae_bar_chart.png", dpi=150, bbox_inches='tight')
    plt.show()


# ─────────────────────────────────────────────────────────
# Figure 3 – Cumulative error over time
# ─────────────────────────────────────────────────────────

def plot_cumulative_error(results):
    fig, axes = plt.subplots(3, 2, figsize=(14, 16))
    axes = axes.flatten()

    for idx, r in enumerate(results):
        ax = axes[idx]
        m = r["metrics"]
        steps = np.arange(len(r["seq"]))

        ax.plot(steps, m["cumulative_std"],  color=COLOR_STD,  linewidth=1.5,
                label='Standard SLWE')
        ax.plot(steps, m["cumulative_skip"], color=COLOR_SKIP, linewidth=1.5,
                linestyle='--', label=f'Skipping (lookback={LOOKBACK_W})')

        # Shade the "gap" where skipping wins
        ax.fill_between(
            steps,
            m["cumulative_std"],
            m["cumulative_skip"],
            where=m["cumulative_std"] >= m["cumulative_skip"],
            alpha=0.15, color=COLOR_TRUE, label='Skipping advantage',
        )
        ax.fill_between(
            steps,
            m["cumulative_std"],
            m["cumulative_skip"],
            where=m["cumulative_std"] < m["cumulative_skip"],
            alpha=0.15, color='orange', label='Standard advantage',
        )

        # Shift markers
        shift_pts = np.where(np.diff(r["true_p"]) != 0)[0] + 1
        for sp in shift_pts[:10]:
            ax.axvline(x=sp, color='grey', linestyle=':', alpha=0.3)

        ax.set_title(r["title"], fontweight='bold')
        ax.set_xlabel("Time Step")
        ax.set_ylabel("Cumulative IAE  ∫₀ᵗ |error| dτ")
        ax.legend(fontsize=7, loc='upper left')
        ax.grid(True, linestyle=':', alpha=0.4)

    fig.suptitle("Cumulative Integrated Absolute Error Over Time",
                 fontsize=13, fontweight='bold', y=0.995)
    plt.tight_layout(rect=(0, 0, 1, 0.98))
    plt.savefig("fig_cumulative_error.png", dpi=150, bbox_inches='tight')
    plt.show()


# ─────────────────────────────────────────────────────────
# LaTeX table
# ─────────────────────────────────────────────────────────

def print_latex_table(results):
    lines = []
    lines.append("% -- LaTeX Table --")
    lines.append(r"\begin{table}[htbp]")
    lines.append(r"\centering")
    lines.append(r"\caption{Integral-based comparison of Standard SLWE vs.\ Skipping SLWE ($\lambda=" + str(LAMBDA_PARAM) + r"$, lookback=" + str(LOOKBACK_W) + r"$).}")
    lines.append(r"\label{tab:integral_comparison}")
    lines.append(r"\small")
    lines.append(r"\begin{tabular}{l r r r r r r r r r}")
    lines.append(r"\toprule")
    lines.append(r"& \multicolumn{3}{c}{\textbf{IAE}} & \multicolumn{3}{c}{\textbf{ISE}} & \multicolumn{3}{c}{\textbf{Transition IAE}} \\")
    lines.append(r"\cmidrule(lr){2-4} \cmidrule(lr){5-7} \cmidrule(lr){8-10}")
    lines.append(r"\textbf{Scenario} & Std & Skip & $\Delta$\% & Std & Skip & $\Delta$\% & Std & Skip & $\Delta$\% \\")
    lines.append(r"\midrule")

    for r in results:
        m = r["metrics"]
        title = r["title"].replace("\u2192", r"$\to$").replace("\u2194", r"$\leftrightarrow$").replace("&", r"\&")
        short = title.split("(")[0].strip()

        def fmt_imp(v):
            sign = "+" if v > 0 else ""
            return f"{sign}{v:.1f}"

        lines.append(
            f"{short} & {m['iae_std']:.1f} & {m['iae_skip']:.1f} & {fmt_imp(m['iae_improvement'])}\\%"
            f" & {m['ise_std']:.1f} & {m['ise_skip']:.1f} & {fmt_imp(m['ise_improvement'])}\\%"
            f" & {m['tiae_std']:.1f} & {m['tiae_skip']:.1f} & {fmt_imp(m['tiae_improvement'])}\\%"
            r" \\"
        )

    lines.append(r"\bottomrule")
    lines.append(r"\end{tabular}")
    lines.append(r"\end{table}")

    table_text = "\n".join(lines)

    # Write to file (always works regardless of stdout state)
    with open("latex_table.tex", "w", encoding="utf-8") as f:
        f.write(table_text + "\n")

    # Best-effort console output
    try:
        out = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", write_through=True)
        out.write("\n" + table_text + "\n")
        out.flush()
        out.detach()
    except (ValueError, OSError):
        pass  # stdout unavailable; file output is sufficient


# ─────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    # Re-wrap stdout for UTF-8 (the import of test_skipping_scenarios may
    # have replaced sys.stdout with a wrapper that gets closed)
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

    results = gather_results()

    plot_shaded_error_subplots(results)
    plot_bar_chart(results)
    plot_cumulative_error(results)
    print_latex_table(results)

    print("\n✓ All figures saved: fig_shaded_errors.png, fig_iae_bar_chart.png, fig_cumulative_error.png")
