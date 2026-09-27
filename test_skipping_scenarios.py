"""
Test Suite: Skipping Mechanism under Diverse Non-Stationary Data
================================================================
Each scenario constructs a sequence where a specific conditional probability
P(next | context) undergoes a known ground-truth shift, letting us measure
how quickly Standard SLWE vs. Skipping SLWE adapts.

Metrics are computed using integral-based comparison (IAE, ISE, Transition IAE)
and visualised with shaded error regions.
"""

import sys
import io

from slwe_skipping import KOrderSLWESkip
from kth_order_slwe import KOrderSLWE
import matplotlib.pyplot as plt
import numpy as np
from integral_comparison import compute_all_metrics


# ─────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────

def run_comparison(sequence, num_states, order, lambda_param, lookback_window, context, target_state, threshold):
    """Run both estimators on `sequence` and track P(target_state | context)."""
    slwe_std = KOrderSLWE(num_states, order, lambda_param)
    slwe_skip = KOrderSLWESkip(num_states, order, lambda_param, lookback_window, threshold)

    h_std, h_skip = [], []
    for state in sequence:
        p_std = slwe_std.update(state)
        p_skip = slwe_skip.update(state)
        coord = context + (target_state,)
        h_std.append(p_std[coord])
        h_skip.append(p_skip[coord])

    return np.array(h_std), np.array(h_skip)


def build_weighted_block(patterns, weights, length):
    """
    Build a block of `length` observations using deterministic Bresenham-style
    dithering.  For two patterns [hit, miss] with weight p for hit, this
    spaces the hits as evenly as possible so the SLWE sees a perfectly
    regular stream and produces smooth curves during stable periods.
    """
    p_hit = weights[0]

    # Edge cases: pure hit or pure miss
    if p_hit >= 1.0:
        pat = patterns[0]
        return (pat * (length // len(pat) + 1))[:length]
    if p_hit <= 0.0:
        pat = patterns[1]
        return (pat * (length // len(pat) + 1))[:length]

    # Bresenham dithering: decide hit/miss for each cycle deterministically
    pat_len = len(patterns[0])
    n_cycles = (length // pat_len) + 1  # overshoot slightly, then trim
    out = []
    accum = 0.0
    for _ in range(n_cycles):
        accum += p_hit
        if accum >= 0.5:
            out.extend(patterns[0])   # hit
            accum -= 1.0
        else:
            out.extend(patterns[1])   # miss

    return out[:length]


# ─────────────────────────────────────────────────────────
# Scenario 1 – Gradual Decay  (1.0  →  0.5  →  0.2)
# ─────────────────────────────────────────────────────────
# Tracked probability: P(3 | context [2, 1])
# Phase A  (steps 0-999):   context [2,1] is ALWAYS followed by 3  → p = 1.0
# Phase B  (steps 1000-1999): followed by 3 only half the time     → p ≈ 0.5
# Phase C  (steps 2000-2999): followed by 3 rarely                 → p ≈ 0.2

def scenario_gradual_decay():
    # Motifs that start with context [2, 1] and then the target / non-target
    # Pattern A: [2, 1, 3] – contributes P(3|2,1)=1
    # Pattern B: [2, 1, 0] – contributes P(3|2,1)=0  (next is 0 instead)
    pat_hit  = [2, 1, 3]
    pat_miss = [2, 1, 0]

    phase_a = build_weighted_block([pat_hit, pat_miss], [1.0,  0.0],  200)
    phase_b = build_weighted_block([pat_hit, pat_miss], [0.5,  0.5],  600)
    phase_c = build_weighted_block([pat_hit, pat_miss], [0.2,  0.8],  1000)

    seq = phase_a + phase_b + phase_c
    true_p = np.concatenate([np.ones(200), np.full(600, 0.5), np.full(1000, 0.2)])

    return seq, true_p, "Gradual Decay (1.0 → 0.5 → 0.2)"


# ─────────────────────────────────────────────────────────
# Scenario 2 – Sudden Crash  (high  →  near-zero)
# ─────────────────────────────────────────────────────────
# P(3 | [2, 1]) jumps from ~0.9 to ~0.05 overnight.

def scenario_sudden_crash():
    pat_hit  = [2, 1, 3]
    pat_miss = [2, 1, 0]

    phase_a = build_weighted_block([pat_hit, pat_miss], [0.9, 0.1], 1200)
    phase_b = build_weighted_block([pat_hit, pat_miss], [0.05, 0.95], 1200)

    seq = phase_a + phase_b
    true_p = np.concatenate([np.full(1200, 0.9), np.full(1200, 0.05)])

    return seq, true_p, "Sudden Crash (0.9 → 0.05)"


# ─────────────────────────────────────────────────────────
# Scenario 3 – Oscillating Regime
# ─────────────────────────────────────────────────────────
# The probability flips between 0.8 and 0.2 every 400 steps,
# testing how well each method tracks repeated switches.

def scenario_oscillating():
    pat_hit  = [2, 1, 3]
    pat_miss = [2, 1, 0]

    blocks = []
    probs  = []
    high, low = 0.8, 0.2
    block_len = 400
    for i in range(6):
        p = high if i % 2 == 0 else low
        blocks += build_weighted_block([pat_hit, pat_miss], [p, 1-p], block_len)
        probs.append(np.full(block_len, p))

    seq = blocks
    true_p = np.concatenate(probs)

    return seq, true_p, "Oscillating Regime (0.8 ↔ 0.2, period=400)"


# ─────────────────────────────────────────────────────────
# Scenario 4 – Multi-Step Staircase
# ─────────────────────────────────────────────────────────
# P(3|[2,1]) descends in small uniform steps:
# 1.0  →  0.8  →  0.6  →  0.4  →  0.2  →  0.0

def scenario_staircase():
    pat_hit  = [2, 1, 3]
    pat_miss = [2, 1, 0]

    levels = [1.0, 0.8, 0.6, 0.4, 0.2, 0.0]
    step_len = 500
    blocks = []
    probs  = []
    for lvl in levels:
        p_hit = max(lvl, 0.001)  # Avoid degenerate zero-weight
        p_miss = 1.0 - p_hit
        blocks += build_weighted_block([pat_hit, pat_miss], [p_hit, p_miss], step_len)
        probs.append(np.full(step_len, lvl))

    seq = blocks
    true_p = np.concatenate(probs)

    return seq, true_p, "Multi-Step Staircase (1.0 → 0.0 in 5 steps)"


# ─────────────────────────────────────────────────────────
# Scenario 5 – Spike & Recover
# ─────────────────────────────────────────────────────────
# Steady state at 0.5, then a sudden spike to 1.0, then back to 0.5.
# Tests whether skipping overshoots on the recovery.

def scenario_spike_recover():
    pat_hit  = [2, 1, 3]
    pat_miss = [2, 1, 0]

    phase_a = build_weighted_block([pat_hit, pat_miss], [0.5, 0.5], 800)
    phase_b = build_weighted_block([pat_hit, pat_miss], [1.0, 0.0], 400)
    phase_c = build_weighted_block([pat_hit, pat_miss], [0.5, 0.5], 800)

    seq = phase_a + phase_b + phase_c
    true_p = np.concatenate([np.full(800, 0.5), np.full(400, 1.0), np.full(800, 0.5)])

    return seq, true_p, "Spike & Recover (0.5 → 1.0 → 0.5)"


# ─────────────────────────────────────────────────────────
# Scenario 6 – Slow Linear Drift
# ─────────────────────────────────────────────────────────
# P(3|[2,1]) drifts linearly from 0.9 down to 0.1 over 3000 steps.
# No sudden change; the concept drifts continuously.

def scenario_slow_drift():
    total = 3000
    micro_len = 50  # build in micro-blocks
    steps_arr = np.linspace(0.9, 0.1, total // micro_len)

    pat_hit  = [2, 1, 3]
    pat_miss = [2, 1, 0]

    blocks = []
    probs  = []
    for p in steps_arr:
        blocks += build_weighted_block([pat_hit, pat_miss], [p, 1-p], micro_len)
        probs.append(np.full(micro_len, p))

    seq = blocks
    true_p = np.concatenate(probs)

    return seq, true_p, "Slow Linear Drift (0.9 → 0.1 over 3000 steps)"


# ─────────────────────────────────────────────────────────
# Main – Run all scenarios
# ─────────────────────────────────────────────────────────

SCENARIOS = [
    scenario_gradual_decay,
    scenario_sudden_crash,
    scenario_oscillating,
    scenario_staircase,
    scenario_spike_recover,
    scenario_slow_drift,
]

# Shared hyper-parameters
NUM_STATES   = 4
ORDER        = 2
LAMBDA_PARAM = 0.02
LOOKBACK_W   = 50
CONTEXT      = (2, 1)
TARGET       = 3
THRESHOLD    = 0.05

if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

    fig, axes = plt.subplots(3, 2, figsize=(16, 18))
    axes = axes.flatten()

    summary_rows = []

    for idx, build_scenario in enumerate(SCENARIOS):
        seq, true_p, title = build_scenario()

        h_std, h_skip = run_comparison(
            seq, NUM_STATES, ORDER, LAMBDA_PARAM, LOOKBACK_W, CONTEXT, TARGET, THRESHOLD
        )

        # ── Compute integral-based metrics ──
        metrics = compute_all_metrics(h_std, h_skip, true_p, window=150)

        summary_rows.append((
            title,
            metrics["iae_std"],  metrics["iae_skip"],  metrics["iae_improvement"],
            metrics["ise_std"],  metrics["ise_skip"],  metrics["ise_improvement"],
            metrics["tiae_std"], metrics["tiae_skip"], metrics["tiae_improvement"],
        ))

        # ── Plot with shaded error regions ──
        ax = axes[idx]
        steps = np.arange(len(seq))

        # Shaded error areas (drawn first so they sit behind the lines)
        ax.fill_between(steps, h_std,  true_p, alpha=0.12, color='blue',  label='_nolegend_')
        ax.fill_between(steps, h_skip, true_p, alpha=0.12, color='red',   label='_nolegend_')

        # Main curves
        ax.plot(steps, true_p, color='green', alpha=0.35, linewidth=3, label='True P')
        ax.plot(steps, h_std,  color='blue',  alpha=0.7,  linewidth=1.5, label='Standard SLWE')
        ax.plot(steps, h_skip, color='red',   alpha=0.7,  linewidth=1.5, linestyle='--',
                label='Skipping (ε={})'.format(LOOKBACK_W))

        # Mark shift points
        shift_points = np.where(np.diff(true_p) != 0)[0] + 1
        for sp in shift_points[:10]:
            ax.axvline(x=sp, color='black', linestyle=':', alpha=0.25)

        # IAE annotation
        ax.text(
            0.02, 0.02,
            f"IAE  Std: {metrics['iae_std']:.1f}  |  Skip: {metrics['iae_skip']:.1f}  ({metrics['iae_improvement']:+.1f}%)",
            transform=ax.transAxes, fontsize=7.5,
            verticalalignment='bottom', fontfamily='monospace',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8),
        )

        ax.set_title(title, fontsize=11, fontweight='bold')
        ax.set_xlabel("Time Step")
        ax.set_ylabel("P(3 | [2, 1])")
        ax.set_ylim(-0.05, 1.15)
        ax.legend(fontsize=8, loc='upper right')
        ax.grid(True, linestyle=':', alpha=0.5)

    plt.tight_layout()
    plt.savefig("skipping_scenarios.png", dpi=150)
    plt.show()

    # ── Summary Table ──
    print("\n" + "=" * 120)
    print(f"{'Scenario':<45} {'IAE Std':>9} {'IAE Skip':>9} {'Δ%':>7}"
          f"  {'ISE Std':>9} {'ISE Skip':>9} {'Δ%':>7}"
          f"  {'TIAE Std':>9} {'TIAE Skip':>10} {'Δ%':>7}")
    print("-" * 120)
    for row in summary_rows:
        title = row[0]
        iae_s, iae_k, iae_imp = row[1], row[2], row[3]
        ise_s, ise_k, ise_imp = row[4], row[5], row[6]
        tiae_s, tiae_k, tiae_imp = row[7], row[8], row[9]

        def mark(imp):
            return "✓" if imp > 0 else " "

        print(f"{title:<45} {iae_s:>9.2f} {iae_k:>9.2f} {iae_imp:>+6.1f}%{mark(iae_imp)}"
              f" {ise_s:>9.2f} {ise_k:>9.2f} {ise_imp:>+6.1f}%{mark(ise_imp)}"
              f" {tiae_s:>9.2f} {tiae_k:>10.2f} {tiae_imp:>+6.1f}%{mark(tiae_imp)}")
    print("=" * 120)
