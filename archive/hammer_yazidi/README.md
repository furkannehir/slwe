# Hammer–Yazidi multinomial sample mean with jumps

An independent `pearl.hammer_yazidi.HammerYazidi` estimator and a single-sequence
diagnostic. Existing SLWE, SLWE+Skipping, SLWE-ALM, PeARL and generators are unchanged.

**Source status:** implemented from the full authors' manuscript,
[arXiv:1901.04678v1](https://arxiv.org/pdf/1901.04678v1), Algorithm 2.
Citation: Hammer, H. L. and Yazidi, A. (2018), *Parameter estimation in abruptly
changing dynamic environments using stochastic learning weak estimator*, Applied
Intelligence 48, 4096–4112, [DOI](https://doi.org/10.1007/s10489-018-1205-3).
The full typeset 2018 article was inaccessible. Its equivalence to the manuscript
has not been verified. The manuscript also omits an explicit post-jump variance
recurrence. Read [SOURCE_NOTES.md](SOURCE_NOTES.md) for the decisions documented
before implementation. This is an auditable manuscript-based baseline with a
declared variance approximation, not a claim of unqualified published-code fidelity.

## Equations and output

Let `s` be the internal SLWE, `q` the reported mean, `x_n` the current one-hot
observation, `n` the global observation count, and `m` the effective mean count.
The first observation initializes `s=q=x_1`, `n=m=1`. There is no prior vector or
extra pseudo-observation. On every subsequent observation (Eq. (9), Algorithm 2):

```text
n += 1
s = lambda*s + (1-lambda)*x_n
m += 1
q = ((m-1)/m)*q + x_n/m
```

The externally reported estimate is `q`, including any same-observation jump.
The internal SLWE supplies change-detection evidence and the jump destination.
It always follows ordinary SLWE and is never extrapolated or reset at a jump.

At `n % D == 0`, provided `m >= min_samples`, compute the manuscript's Theorem 3,
Eq. (11) statistic. Eq. (6), evaluated at effective count `m`, supplies:

```text
c(m) = (1/m - lambda**(m-1))**2
       + sum(j=2..m, (1/m - (1-lambda)*lambda**(m-j))**2)
v_i  = q_i*(1-q_i)*c(m)
T    = sum(i=1..K, (s_i-q_i)**2 / v_i)
h    = chi2.isf(alpha, K-1)
jump iff T > h
```

Use the **current, pre-jump stationary estimate** in `v_i`. Before any reset this
is the sample-mean plug-in specified after Theorem 2. The weight-difference formula
includes the covariance between SLWE and mean; adding their variances as if
independent would be wrong. For long histories the equivalent constant-time formula
is `lambda**(2*(m-1)) + (1-lambda)/(1+lambda)*(1-lambda**(2*(m-1))) - 1/m`.
Short histories use the nonnegative sum directly to avoid cancellation.

For fixed weights under a stationary multinomial model the full covariance is
`c(m)*(diag(p)-p*p.T)`. **The printed test uses marginal variances**, not the inverse
of that matrix. We retain its sum over all K categories and K-1 threshold. The
statistical calibration caveat in the source audit remains; nominal alpha should
not be read as an established actual false-alarm rate. No Bonferroni correction,
expected-cell-count filter, ad hoc distance threshold, or chi-square rescaling is
added. Test scheduling uses global `n` and does not restart after jumps.

At a jump (Algorithm 2, lines 10–11; Section 4.1):

```text
q = copy(s)
m = round_half_up(1/(1-lambda))
```

The following observation increments this reset count before averaging. For
lambda=.99 the jump sets `m=100`, and the next update uses `m=101`. This count is
the paper's update-rate matching count; it is not the variance-equivalent ESS
`(1+lambda)/(1-lambda)`. The event records both counts and both probability vectors.

After reset, treating `q` as a sample mean of `m` observations when evaluating
Eq. (6) is an **explicit implementation assumption**, motivated by Section 4.1.
It does not reproduce exact covariance conditional on adaptive jump history.
Configuration records this choice as `effective_sample_mean`.

## Parameters and numerical conventions

| Configuration | Default | Meaning |
| --- | --- | --- |
| `lambda` | .99 | Retention coefficient, `0 <= lambda < 1`; copied from skipping diagnostic |
| `alpha` | .001 | Nominal upper-tail significance per scheduled test, `0 < alpha < 1` |
| `D` | 10 | Positive integer testing interval, measured in global observations |
| `min_samples` | 2 | Minimum effective count to evaluate; implementation startup guard |
| `initialization` | `first_observation` | Required Algorithm 2 initialization; other values rejected |
| `variance_mode` | `effective_sample_mean` | Documented post-jump variance interpretation; other values rejected |
| `tolerance` | 1e-10 | Reporting/validation tolerance; does not modify the test or vectors |

At zero marginal variance, an exact zero discrepancy contributes zero; a nonzero
discrepancy contributes infinity. Degenerate coordinates are recorded, with K-1
degrees of freedom retained. No epsilon, smoothing, clipping, or renormalization
is applied. The first-observation case may be evaluated with `min_samples=1` using
the same convention. `min_samples` is not an expected-cell-frequency requirement.
Alpha=.001 and D=10 are untuned diagnostic choices based on Section 4.1's
discussion, not optimal multinomial parameters.

`update(index)` accepts integer categories `0..K-1` and returns a copy of `q`.
`process_sequence(indices)` supports incremental calls. All histories have **T
post-observation rows**, unlike the existing baseline's native T+1 format; row `t`
includes observation `t` and is compared with truth row `t`. There is no fabricated
pre-observation initialization row. Events use zero-based `t`; `n=t+1`.

## Run

From `C:\workspace\Thesis\pearl`:

```powershell
.\.venv\Scripts\python.exe -m pip install -r experiments/hammer_yazidi/requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s experiments/hammer_yazidi/tests -v
.\.venv\Scripts\python.exe -m experiments.hammer_yazidi.run
```

By default the runner reads the existing skipping sanity artifact
`test/systematic_tests/multinomial/batch_output/slwe_skipping/sanity/experiment_files/w_20.json`.
It checks exact equality with the unchanged generator and the saved source config.
This reuses seed 1123, all 900 observations, and the same truth vectors, with
regime changes at indices 300 and 600. To use another existing artifact, pass
`--sequence-artifact PATH`. If artifacts are unavailable on a fresh checkout,
use `--regenerate` explicitly to regenerate from the skipping config.

Outputs go to
`test/systematic_tests/multinomial/batch_output/hammer_yazidi/diagnostic/`.
Existing output directories are refused. For subsequent runs:

```powershell
.\.venv\Scripts\python.exe -m experiments.hammer_yazidi.run --output test/systematic_tests/multinomial/batch_output/hammer_yazidi/diagnostic_2
```

Use `--config PATH` for a copy of this directory's `config.json`; unknown keys are
rejected. No tuning, multi-seed study, or four-method benchmark is implemented.

## Artifacts and metrics

- `diagnostic.json`: exact truth and observations, source configuration and hash,
  reported and internal trajectories, pre-jump mean, effective counts, scheduled
  and evaluated tests, raw test statistic (null off schedule), variances, threshold,
  jump events, all parameters, per-vector validity, metrics, package/source hashes.
- `trajectory.csv`: aligned truth, observations, both trajectories, statistic,
  threshold, evaluated/jump flags, count, and instantaneous TV errors.
- `summary.json`: scalar/per-change metrics and numerical validation.
- `diagnostic.png` and `diagnostic.pdf`: one figure showing every probability
  component, both estimates, true-change/jump markers, and test versus threshold.

Artifacts reside in the repository's existing ignored `batch_output` tree.
JSON is strict; exceptional infinities are encoded as `"inf"`, not nonstandard
JSON numeric constants. Null statistics mean unevaluated tests, not zero evidence.

Metrics call the existing `experiments.slwe_skipping.metrics.compare` unchanged;
only its legacy result-key labels are renamed. They use the **reported q**:
`e_t=.5*sum(abs(p_true-q))`, `IAE=sum(e_t)`, and
`PRIAE=100*(IAE_SLWE-IAE_HY)/IAE_SLWE`. Transition IAE uses the union of the existing
100-observation windows `[300,400)` and `[600,700)`. A zero baseline IAE gives null
PRIAE. The conventional baseline retains the original .99 coefficient and uniform
initialization, and matches the saved baseline trajectory exactly. HY follows the
paper's first-observation initialization, so its internal SLWE differs initially
from that conventional comparison baseline. This distinction must be frozen and
reported in future comparisons.

See [IMPLEMENTATION_REPORT.md](IMPLEMENTATION_REPORT.md) for the diagnostic results
and answers to all twelve implementation questions.
