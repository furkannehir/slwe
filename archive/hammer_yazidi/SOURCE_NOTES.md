# Source audit (before implementation)

Citation: Hugo Lewi Hammer and Anis Yazidi, *Parameter estimation in abruptly
changing dynamic environments using stochastic learning weak estimator*,
Applied Intelligence 48, 4096–4112 (2018),
https://doi.org/10.1007/s10489-018-1205-3.

The complete authors' manuscript inspected is **arXiv:1901.04678v1**, 21 pages,
https://arxiv.org/pdf/1901.04678v1, titled *Parameter Estimation in Abruptly
Changing Dynamic Environments*. The publisher exposes only a subscription preview;
the ResearchGate full-text endpoint is inaccessible. Consequently equation numbers
below are **manuscript numbers**, and equivalence to every detail of the final
2018 typeset article is **not verified**. Do not describe this implementation as a
certified reproduction of the inaccessible version of record.

## Transcription

- Section 3, Eq. (3), and Section 5, Eq. (9): conventional retention-lambda SLWE.
- Theorem 1, Eq. (6): variance of the difference equals p(1-p) times the squared
  difference of SLWE and sample-mean observation weights (including the special
  first-observation weight lambda^(n-1)).
- Section 4, after Theorem 2: substitute the sample mean for unknown p.
- Section 4.1: reset to the SLWE, with sample count round(1/(1-lambda)); brackets
  explicitly mean nearest integer, not floor, and not (1+lambda)/(1-lambda).
- Section 5, Eqs. (10)–(12), Theorem 3 and Algorithm 2 (p. 11): sum all K squared
  component differences divided by their marginal variances; compare strictly
  greater than the upper-tail chi-square threshold with K-1 degrees of freedom.
- Algorithm 2: initialize both vectors to first one-hot observation, count zero;
  update SLWE, increment count, update mean, test on global n mod D == 0, then
  overwrite only the mean and its effective count. SLWE and test clock continue.
- Section 4.1 discusses repeated testing and deliberately does not apply a
  Bonferroni correction. Alpha is per-test nominal significance, not a stream-wide
  false-alarm guarantee. No minimum expected-cell-count condition is specified.

## Decisions required by omissions or inconsistencies

1. **After-reset variance:** Eq. (6) is derived for an uninterrupted sample mean.
   Section 4.1 says to relate the reset estimate to a sample mean with effective
   count, but omits its recurrence and any covariance reset. We implement the
   explicit effective-sample-mean approximation: evaluate Eq. (6) at the current
   effective count, plugging in the pre-jump stationary estimate. This is not the
   exact variance conditional on data-dependent jump times. It is recorded as
   `variance_mode=effective_sample_mean` in configuration and artifacts. A version
   of record or author code is needed to settle this omission definitively.
2. **Initialization indexing:** the pseudocode initializes index 1, then loops
   from 1, referring to index 0 / an in-place SLWE. Consume the first observation
   once, set both vectors to it and effective count to 1. Subsequent observations
   use the printed recurrences. There is no uniform-prior pseudo-observation.
3. **Quantile notation:** the manuscript calls the threshold an alpha quantile,
   but its rejection direction and numerical examples require the upper tail.
   Use scipy.stats.chi2.isf(alpha, K-1).
4. **Degenerate variance:** define an exactly zero difference / zero variance
   contribution as zero; a nonzero difference / zero variance as positive infinity.
   Keep K-1 degrees of freedom even if a category has not occurred. Do not add
   epsilon smoothing, clip probabilities, or renormalize. Startup n=1 has a zero
   variance coefficient; default minimum effective count is 2 and is configurable.
   Record skipped tests and zero-variance coordinates explicitly.
5. **Nearest-integer ties:** use positive half-up rounding. The manuscript does
   not specify ties. Default lambda=.99 gives reset count 100 regardless.
6. **Calibration limitation (mathematical observation):** the printed test sums
   marginal standardized squares despite cross-category dependence. Under a
   stationary model the difference covariance is c*(diag(p)-p*p^T), whose diagonal
   is c*p_i*(1-p_i). For uniform p, the printed sum is K/(K-1) times a chi-square
   quadratic form, not that form itself. Preserve the printed test and its K-1
   threshold without silently adding a correction or substituting a Mahalanobis
   test. Nominal alpha is not established as an actual false-alarm rate.

These choices are fixed before the diagnostic. No parameters will be tuned to
the observed performance. Lambda=.99 comes from the existing skipping diagnostic;
alpha=1e-3 and D=10 follow the manuscript's Section 4.1 discussion, without claiming
they are optimal multinomial settings.
