# Configuration decisions made before final evaluation

This specification and `config.json` are fixed before processing evaluation seeds.
The `freeze` command records their SHA-256 hashes, all estimator/helper/harness
source hashes, package versions and a UTC timestamp. `evaluate` checks those hashes
and refuses changes. No evaluation outputs informed these choices. One parameter
set is used in both scenarios. PeARL is not an estimator in this comparison.

## Data and seeds

Three categories; regimes `[.8,.15,.05]`, `[.1,.8,.1]`, `[.15,.1,.75]`; durations
300 each; 900 observations; changes at zero-based indices 300 and 600. These are
the validated skipping experiment's regime probabilities and durations. Uniform
initialization applies to SLWE, skipping and ALM. Hammer–Yazidi retains its paper
first-observation initialization. All metric rows are post-observation estimates.
Transition windows are `[300,400)` and `[600,700)`; tolerance is 1e-10.

Evaluation seeds, selected as a fixed consecutive list without inspecting outcomes:

```text
2000 2001 2002 2003 2004 2005 2006 2007 2008 2009
2010 2011 2012 2013 2014 2015 2016 2017 2018 2019
2020 2021 2022 2023 2024 2025 2026 2027 2028 2029
```

Seed 1123 is development only and is excluded. Representative figures use seed
2000, fixed here in advance, irrespective of its subsequent performance. Each
generator is seeded once; the clean sequence is copied before noise injection.
The same generator RNG then injects noise into that clean realization. Every
method receives the identical scenario sequence; actual consumed inputs are
audited. There are 30 independent seed pairs and 60 scenario sequences.

## Estimators

| Method | Frozen settings | Source |
| --- | --- | --- |
| SLWE | retention lambda=.99 | task and validated skipping experiment |
| SLWE + Skipping | retention lambda=.99, theta=.025, w=10 | existing validated implementation; development sensitivity on seed 1123 |
| SLWE-ALM | observation rates .05 exploration, .02 exploitation (retentions .95/.98); window 10; stationarity threshold .005; severity threshold 3.291; count threshold 1 | original paper Section 5.2.2, p.16 |
| Hammer–Yazidi | retention lambda=.99; alpha=.001; D=10; minimum effective count 2; reset round-half-up(1/(1-lambda))=100 | previously validated manuscript implementation/configuration |

**Skipping selection:** w=10 is selected from the earlier completed sensitivity
experiment, exclusively on development seed 1123. Its saved IAE was 59.4785889873,
the smallest of the five evaluated windows (5,10,20,40,80). This selection uses
development information, not final benchmark seeds, and will not change for noise.
This is not an assertion that one development sequence determines an optimal w.

**ALM source:** Kutalmış Coşkun and Borahan Tümer (2022), *An adaptive estimation
method with exploration and exploitation modes for non-stationary environments*,
Pattern Recognition 129, 108702, https://doi.org/10.1016/j.patcog.2022.108702.
The full published paper was inspected at
https://openaccess.marmara.edu.tr/bitstreams/518b3923-51ab-4b94-88d0-cd9aea06d93f/download.
Section 5.2.2 specifies all six selected values for multinomial experiments. The
local constructor takes **observation weights**, so its two learning rates are
1 minus the paper's retention coefficients. These settings override local optional
defaults; neither mandatory learning rate had a local default. This supplies a
defensible complete configuration without tuning on evaluation seeds.

The existing `slwe_alm.py` imports a missing `emc.tools.stats.MovingStatistics`.
An isolated loader redirects exactly that import to the repository's
`pearl.tools.stats.MovingStatistics`, which implements population Welford add,
rolling replacement and reset. Batch-statistic oracle tests validate the helper.
No estimator source or core helper is edited, and no external package with a
coincidentally matching name is installed. This dependency substitution is part of
the benchmark implementation, not a claim that the unavailable EMC version is
byte-identical. Core ALM control flow is preserved, including its existing
pre-reset stationarity log and resulting coefficient-switch timing. Effective
coefficient switches and actual post-update mode are recorded separately. Existing
guards (rtc>10), deviation denominator addition 1e-6, and severity cap 20 remain.
There is no probability clipping in ALM; clipping its change score is not clipping
its probability vector.

**Hammer–Yazidi limitation retained:** Eq. (6) is evaluated at the effective count
with the pre-jump stationary estimate plugged in; this is the documented
`effective_sample_mean` post-reset variance interpretation. Both trajectories
initialize from the first observation. The printed marginal-variance statistic,
K-1 degrees of freedom, upper-tail chi-square threshold, zero-variance conventions,
global test clock and exact stationary-vector copy at jumps remain unchanged.
See `../hammer_yazidi/SOURCE_NOTES.md`. The full final 2018 version and exact
post-reset covariance remain unverified; results refer to this implemented version.
HY's .99 setting is the previous validated diagnostic setting, not the .95 setting
reported for HY in the ALM paper. Neither is selected using final seeds here.

## Noise semantics and fixed level

Use the existing `Multinomial.inject_white_noise` in `pearl/generator.py`.
At each observation the generator draws a uniform number and, if it is <= rho,
replaces the label with a uniformly selected **different** label. Thus a flagged
observation always changes; it is not replacement from all labels including itself.
The generator changes `o_sequence` and `noise_flags`, leaving `p_sequence` intact.

Prior multinomial configurations (`fixed_omega_c4.json` and `fixed_omega_c8.json`)
use a noise grid 0..1 in .05 increments; they do not designate a unique standard
fixed rate for this three-category experiment. We select **rho=.20** as one moderate
design choice on that existing grid, before evaluation. No noise-level sweep is
performed. Actual per-seed corruption counts/rates are reported.

The observed marginal distribution is `(1-rho)*p_i + rho*(1-p_i)/(K-1)`;
here it is `.7*p_i+.1`. This is provided for interpretation only. **All IAE metrics
use latent clean p_sequence**, not this corrupted marginal. Consequently the
noisy experiment measures latent-distribution tracking under biased observations;
none of the methods is given the latent probabilities or a de-noising correction.

## Reporting decisions

Reuse the existing total-variation error and transition-window metric functions.
Report sample standard deviations (ddof=1), median and IQR (linear quantiles),
per-seed PRIAE and its arithmetic mean, paired method-minus-SLWE differences, and
relative transition reduction. Report mechanism-specific events separately. A
missing event after a change is censored; it does not by itself establish a failure
to track, since estimates update continuously. No significance tests are added.
Save all trajectories, raw validity diagnostics, event details and paired values.
