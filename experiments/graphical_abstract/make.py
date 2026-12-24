"""Graphical abstract for the FA-SLWE paper.

Left: one abrupt change in a synthetic stream of three categories (the
observed symbols on top), the SLWE estimate, the equilibrium it is heading
for, and FA-SLWE jumping there (HASC settings; seed 28 is the median of seeds
0-39 both in IAE reduction, +23.9%, and in the predicted target, 0.80). Right: the test-set error reductions of Table 2.

    python -m experiments.graphical_abstract.make [OUTDIR] [SEED]
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import numpy as np

from slwe.estimators import slwe
from slwe.skipping import run_skipping

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "results"
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 28

regimes = [(0.10, 0.75, 0.15), (0.80, 0.05, 0.15), (0.15, 0.70, 0.15)]
length = 800
lam = 0.99
rng = np.random.default_rng(SEED)
obs = np.concatenate([rng.choice(3, size=length, p=p) for p in regimes])
P = np.repeat(np.array(regimes), length, axis=0)
base = slwe(obs, 3, lam)
run = run_skipping(obs, 3, lam, w=69, theta=0.2, lam_slow=0.995)
fa = run.estimates
ib = 0.5 * np.abs(base - P).sum(1)[300:].sum()
ia = 0.5 * np.abs(fa - P).sum(1)[300:].sum()
print(f"PRIAE of this example (from t=300): {100 * (ib - ia) / ib:.1f}%")

jumps = [e for e in run.events if e.executed and length < e.t < 2 * length]
big = max(jumps, key=lambda e: abs(e.p_after[0] - e.p_before[0]))
lo, hi = 650, 1350
t = np.arange(lo, hi)

RED, GREY, BLUE, NAVY = "#c0392b", "#7f8c8d", "#2c5d8f", "#1f3a5f"
CAT = ListedColormap([BLUE, "#d5d8dc", "#f0e0b0"])
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13})
fig = plt.figure(figsize=(13, 5.2))
gs = fig.add_gridspec(2, 2, width_ratios=[1.9, 1], height_ratios=[0.09, 1], hspace=0.06, wspace=0.42,
                      left=0.085, right=0.985, top=0.83, bottom=0.17)

# observed stream
ax0 = fig.add_subplot(gs[0, 0])
ax0.imshow(obs[lo:hi][None, :], aspect="auto", cmap=CAT, vmin=0, vmax=2,
           extent=(lo, hi, 0, 1), interpolation="nearest")
ax0.tick_params(bottom=False, labelbottom=False, left=False, labelleft=False)
ax0.set_title("Input: a stream of categories whose frequencies change abruptly", fontsize=12.5, loc="left", pad=6)

ax = fig.add_subplot(gs[1, 0], sharex=ax0)
ax.plot(t, P[lo:hi, 0], color="black", lw=1.5, ls="--", label="true frequency")
ax.plot(t, base[lo:hi, 0], color=GREY, lw=2.2, label="SLWE (existing estimator)")
ax.plot(t, fa[lo:hi, 0], color=RED, lw=2.5, label="FA-SLWE (ours)")
# where SLWE is heading: its expected path from the jump time onward
target = big.p_full[0]
s = np.arange(0, hi - big.t)
ax.plot(big.t + s, target + (base[big.t, 0] - target) * lam ** s, color=GREY, lw=1.4, ls=":")
ax.axhline(target, xmin=(big.t - lo) / (hi - lo), color=NAVY, lw=1.0, ls=(0, (6, 3)), alpha=0.8)
ax.annotate("", xy=(big.t, big.p_after[0]), xytext=(big.t, big.p_before[0]),
            arrowprops=dict(arrowstyle="-|>", color=RED, lw=2.2, mutation_scale=18))
ax.annotate("where SLWE is heading,\npredicted from its last steps", xy=(1240, target), xytext=(1240, 0.905),
            fontsize=11.5, color=NAVY, ha="center", va="bottom",
            arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.0, mutation_scale=10))
ax.text(1175, 0.60, "SLWE forgets the old\nregime only gradually", fontsize=11.5, color=GREY, va="top")
ax.annotate("FA-SLWE detects the change\nand jumps there at once",
            xy=(big.t - 3, 0.5 * (big.p_before[0] + big.p_after[0])), xytext=(big.t + 25, 0.38),
            fontsize=11.5, color=RED, ha="left", va="center",
            arrowprops=dict(arrowstyle="-", color=RED, lw=1.0))
ax.set_xlim(lo, hi)
ax.set_ylim(0, 1.08)
ax.set_xlabel("Time (observations)")
ax.set_ylabel("Estimated frequency\nof the blue category")
ax.legend(loc="lower right", fontsize=10.5, frameon=False)
ax.spines[["top", "right"]].set_visible(False)

ax2 = fig.add_subplot(gs[:, 1])
names = ["Synthetic data", "Human activity\n(HASC)", "Human activity\n(HAPT)", "Machine vibration\n(CWRU)"]
vals = [29.4, 15.3, 10.5, 54.5]
bars = ax2.barh(names[::-1], vals[::-1], color=RED, height=0.6)
for b, v in zip(bars, vals[::-1]):
    ax2.text(v + 1.5, b.get_y() + b.get_height() / 2, f"{v:.0f}%", va="center", fontsize=12.5)
ax2.set_xlim(0, 68)
ax2.tick_params(axis="y", labelsize=11.5)
ax2.set_xlabel("Lower cumulative error than SLWE (%)")
ax2.set_title("Result on unseen test data", fontsize=12.5, loc="left", pad=6)
ax2.spines[["top", "right"]].set_visible(False)

fig.suptitle("Faster adaptation of a probability estimator after abrupt changes",
             fontsize=16, fontweight="bold", y=0.975)
fig.text(0.5, 0.025, "The jump helps only when a change is large compared with the estimator's own fluctuation;"
         " on EEG data, where changes are small, it does not.", fontsize=11.5, color=NAVY, ha="center")
OUT.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT / "graphical_abstract.png", dpi=300)
fig.savefig(OUT / "graphical_abstract.pdf")
print("saved", OUT, "jump at", big.t, "target", round(target, 3))
