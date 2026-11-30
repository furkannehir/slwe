# Implementation report

## 1. Which estimator was implemented?

The multinomial **sample mean with jumps**, Algorithm 2 of the complete authors'
manuscript arXiv:1901.04678v1. It lives in `pearl/hammer_yazidi.py` independently of
the existing estimators. The source/version limitation in [SOURCE_NOTES.md](SOURCE_NOTES.md)
is material: the full 2018 published version was not accessible, and the post-reset
variance interpretation is explicitly approximate. Published-version fidelity
remains to be confirmed before treating this as a frozen final benchmark baseline.

## 2. Which equations and algorithm numbers?

Manuscript Algorithm 2; Section 4.1 for reset mechanics and effective count;
Theorem 1 / Eq. (6) for difference variance; Eq. (9) for multinomial SLWE;
Eqs. (10)–(12) / Theorem 3 for the printed marginal-variance chi-square test.
The variance plug-in is described after Theorem 2. Numbers refer to the manuscript,
not independently verified typeset article numbering.

## 3. What is reported?

The stationary/sample-mean vector after any current-observation jump. All HY
error metrics use this vector. Histories have one row per consumed observation.

## 4. What does the internal SLWE do?

It tracks recent observations, supplies the discrepancy for detection, and supplies
the reset destination. Every update uses retention lambda. Jumps never change it.

## 5. What triggers a jump?

On global `n mod D == 0`, once the effective count satisfies the configured minimum,
the sum of squared coordinate differences divided by their plug-in marginal
variances must be **strictly greater** than `chi2.isf(alpha,K-1)`.
For this run: K=3, alpha=.001, threshold=13.815510557964274, D=10.

## 6. What happens during a jump?

Copy the current SLWE vector into the reported vector, record the event and
pre/post state, and reset the effective sample count. Global time and SLWE continue.

## 7. How is the count initialized after a jump?

Nearest integer to `1/(1-lambda)`, with half-up ties documented. Lambda=.99 gives
100; the next observation averages with count 101. Startup consumes the first
observation once and ends with effective count 1.

## 8. Were source details ambiguous?

Yes. The manuscript omits the post-jump variance recurrence, has inconsistent
initialization indices, uses ambiguous alpha-quantile wording, and leaves degenerate
variance and rounding ties unspecified. Its multinomial calibration argument also
does not account adequately for cross-coordinate dependence. The printed statistic
is preserved; no unannounced covariance-inverse test or correction is substituted.
The full final published article remains an additional verification dependency.

## 9. Which assumptions were necessary?

Evaluate Eq. (6) at the effective mean count after resets; plug in the current
pre-jump mean. Use upper-tail chi-square significance; consume the first observation
once; minimum count 2 by default; define zero/zero contributions as zero and nonzero
discrepancy/zero variance as infinity; keep K-1 degrees of freedom. These choices
were documented before coding, exposed where appropriate, and saved in artifacts.
The variance approximation is not an exact adaptive-history covariance calculation.

## 10. Did the diagnostic behave as expected?

Yes in its mechanics: averaging between events, exact copying at jumps, ordinary
SLWE throughout, correct counter updates and global test schedule. The original
skipping artifact and regenerated sequence matched exactly. There were 900 samples,
90 evaluated tests, and four jumps at **319, 489, 629, 789**. First jumps after the
true changes at 300 and 600 had delays 19 and 29 observations. Two later jumps
occurred outside the 100-sample transition windows; this is not proof of false alarms.

| Metric | Conventional SLWE | Reported Hammer–Yazidi |
| --- | ---: | ---: |
| IAE | 168.7285562308 | 164.4221419899 |
| Transition-window IAE | 84.8795297376 | 92.6772816230 |
| PRIAE relative to SLWE | — | +2.5522735079% |
| Transition PRIAE | — | -9.1868462390% |

The modest overall improvement coexists with worse transition-window performance.
Lambda=.99 is slow for change tracking; copying an SLWE still adapting to the new
regime can leave subsequent averaging lagging. No parameters were adjusted after
seeing these results. The comparison baseline keeps its existing uniform prior;
HY's paper initialization is the first observation. This is a diagnostic, not a
controlled claim of superiority or empirical calibration of alpha.

Validation: **14 new unit/integration tests passed**, including hand-calculated
statistic, explicit observation-weight variance oracle, threshold equality, jumps,
count resets, schedule, degeneracies, simplex, and exact artifact/metric checks.
**14 existing skipping-harness tests passed**. The diagnostic SLWE unrolling error
was at most 9.99e-16; the mean recurrence discrepancy was at most 2.22e-16. All reset
checks passed. The diagnostic figure was visually inspected.

## 11. Did an estimate leave the simplex?

No invalid vectors were found in the reported, internal SLWE, or pre-jump mean
trajectories, with absolute validation tolerance 1e-10. Raw bounds and sum errors
are retained for every row; vectors were never clipped or normalized.

## 12. What must be tuned or frozen before comparison?

Verify the version-of-record algorithm, especially post-jump variance handling,
and freeze that interpretation first. Then choose lambda, nominal alpha and D;
freeze startup/degenerate-variance conventions, minimum count, count rounding, and
paper initialization versus the conventional baseline's prior. Keep the printed
reset-count formula tied to lambda unless an explicitly named variant is studied.
Freeze all four methods' parameters, observation sequences/seeds, category order,
time alignment, transition window, metric definitions and tolerances before a final
comparison. A later stationary control is needed to assess actual alarm behavior.
No sweeps, multi-seed comparison or final four-method benchmark were run here.
