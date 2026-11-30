# SLWE skipping experiments

This isolated harness compares the existing `pearl.estimator.SLWE` against
`pearl.skipping.SLWESkipping` on the **same observations** from
`pearl.generator.Multinomial.sudden_drift_pd`. It does not change PeARL's
estimator, generator or existing systematic tests. No observations are skipped.
Skipping extrapolates the estimate; it is not a computational saving.

## Run

From the PeARL repository root (`C:\workspace\Thesis\pearl`), with Python 3.10+:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r experiments/slwe_skipping/requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s experiments/slwe_skipping/tests -v
.\.venv\Scripts\python.exe -m experiments.slwe_skipping.run sanity
```

Inspect the figure and `validation` / `skip_events` in
`test/systematic_tests/multinomial/batch_output/slwe_skipping/sanity/experiment_files/w_20.json`.
Then run the small five-window sensitivity experiment:

```powershell
.\.venv\Scripts\python.exe -m experiments.slwe_skipping.run sensitivity --sanity-result test/systematic_tests/multinomial/batch_output/slwe_skipping/sanity/experiment_files/w_20.json
```

Stage 2 requires a sanity artifact with successful numerical checks, at least one
skip, the same configuration and generated sequence, and matching source hashes.
There are no large parameter grids or multiple-seed sweeps in this implementation.
On Linux/macOS use `.venv/bin/python` instead.

Existing output directories are refused to preserve prior runs. For a rerun:

```powershell
.\.venv\Scripts\python.exe -m experiments.slwe_skipping.run sanity --output test/systematic_tests/multinomial/batch_output/slwe_skipping/sanity_2
.\.venv\Scripts\python.exe -m experiments.slwe_skipping.run sensitivity --sanity-result test/systematic_tests/multinomial/batch_output/slwe_skipping/sanity_2/experiment_files/w_20.json --output test/systematic_tests/multinomial/batch_output/slwe_skipping/sensitivity_2
```

## Parameters

Use `--config PATH` to supply a copy of `config.json`. All fields are required;
unknown fields are rejected. The same config must be used for both stages.

| Field | Default | Meaning |
| --- | --- | --- |
| `seed` | 1123 | Seed passed directly to PeARL's NumPy generator |
| `lambda` | 0.99 | Retention coefficient, `0 <= lambda < 1`; larger is slower |
| `theta` | 0.025 | Positive threshold; trigger at `C_t >= theta` |
| `w` | 20 | Number of probability snapshots for sanity; integer >= 2 |
| `window_sizes` | [5, 10, 20, 40, 80] | Small stage-2 sweep; only w changes |
| `probabilities` | Three 3-category vectors | Explicit regime probabilities |
| `durations` | [300, 300, 300] | Observations per regime |
| `initial_estimate` | Uniform over three categories | Same starting vector for both algorithms |
| `transition_window` | 100 | Number of post-change observations in transition IAE |
| `tolerance` | 1e-10 | Absolute tolerance for probability validity and equation checks |

Defaults have changes at zero-based observation indices 300 and 600. There is no
added observation corruption. Multinomial sampling remains stochastic but seeded.
Initial-estimate coordinates follow the generator's numeric category order.
Lambda=1 is excluded because the skip denominator would be zero. Lambda=0 is
supported. A one-snapshot window is excluded because its displacement is always zero.

## Exact update and indexing conventions

`SLWESkipping` subclasses the repository SLWE and calls `super().update_estimate`
for every observation. With `x` the observation's one-hot vector:

```text
p_current = lambda * p_previous + (1-lambda) * x
m += 1
append a copy of p_current to the rolling history
if history has w snapshots:
    C_t = max(abs(p_current - history[0]))
    if C_t >= theta:
        delta = p_current - p_ref
        p_pred = p_ref + delta / (1-lambda**m)
        p_current = p_pred
        p_ref = copy(p_pred)
        m = 0
        clear history
```

History starts empty, both initially and after each skip. Thus w snapshots span
**w-1 ordinary updates**, and the first possible trigger occurs after w observations
in a tracking interval. The skipped vector is not inserted into the new lookback
history. The rolling buffer can discard old snapshots without changing p_ref or m;
m counts all updates since initialization or the most recent skip, not just w.

Arrays named `estimates` contain T+1 rows, with the initial estimate in row 0,
matching the repository. Row `t+1` is compared with `p_sequence[t]` and includes a
skip if one occurred on observation t. `ordinary_estimates[t]` is the pre-skip
estimate. Events and change points use zero-based observation indices. `C_t[t]`
is JSON null when the window is not yet full. The threshold is evaluated before
the jump.

## Saved evidence and metrics

Outputs use the systematic pipeline's `experiment_info`, `parameters`,
`sequence_info`, `algorithms_to_run` and `results` sections, under its already
ignored `batch_output` tree. Added metrics are deliberately separate from its MAE
analyzer; the old analyzer/summarizer is not used for these new experiment files.

Each run saves:

- `experiment_files/w_*.json`: observations, generator `p_sequence`, initial and
  subsequent estimates, ordinary estimates, every C_t, skip timestamps and full
  event records. Each event contains m, reference, pre-skip vector, predicted
  equilibrium, remaining displacement, lambda**m, denominator and validity.
- `figures/w_*.png` and `.pdf`: all probability components, both estimators,
  skip markers and predicted values, true change markers, and C_t versus theta.
- `summary.json` and `run_logs.csv`: comparison metrics per w.
- `config.json`, `provenance.json`: parameters, Python/package versions,
  PeARL commit and SHA-256 hashes of the experiment and upstream core source.
- Stage 2 also saves `figures/sensitivity.png` and `.pdf`.

The primary per-observation error is `0.5 * sum(abs(p_true - p_estimate))`.
IAE is its discrete sum at unit sampling interval, not a trapezoidal integral.
PRIAE is `100 * (IAE_SLWE - IAE_SKIP) / IAE_SLWE`; negative values mean worse
performance. A zero denominator produces null rather than a misleading zero.

Transition IAE uses the union of `[change, change + transition_window)` intervals,
clipped to the sequence end. Overlapping windows are counted once in the total;
individual per-change IAE values are also saved. Initialization is not a change.
First-skip delay includes skips on the change observation (delay zero). A change
with no skip before the next change or sequence end is marked censored, with null
delay. Mean delay includes detected changes only; always report missed counts too.
`skips_outside_transition_windows` is descriptive evidence, not a proven false-alarm
classification; it includes startup.

## Numerical validation and interpretation

The denominator uses `-expm1(m * log(lambda))` for numerical stability near one.
The two skip equations are compared and an independent weighted-observation
oracle validates each event. Ordinary updates are checked against the specified
recurrence, and all resulting probability vectors are checked.

Every prediction records finiteness, minimum/maximum, sum and sum error, strict
negative/above-one flags, and validity within absolute tolerance. Tiny floating
point excursions remain visible in raw flags even if within tolerance. Invalid
vectors are warned about and **applied unchanged for diagnosis**, never clipped or
normalized. Raw traces are written before deciding validation success; the command
exits unsuccessfully on invalid results and does not proceed to another w. This
is a diagnostic behavior, not a proposed formal overshoot policy. Nonfinite values
are encoded as strings (`nan`, `inf`, `-inf`) so diagnostic JSON stays standards
compliant. The error formula for invalid vectors is only a diagnostic L1 quantity,
not total variation between valid distributions.

In exact arithmetic, unrolling the recurrence gives:

```text
p_pred = (1-lambda)/(1-lambda**m) * sum(j=1..m, lambda**(m-j) * x_j)
```

This is a convex combination of observations. With consistent references and m,
predictions stay on the simplex; a wrong estimate can still overshoot the *true
probability* without being an invalid probability vector. It is an empirical
equilibrium estimate, not knowledge of the true current distribution. If a tracking
interval crosses a regime change, its weighted observations can mix regimes.

The proposed w hypothesis is not guaranteed by this trigger: it compares endpoints
and does not average w samples. Also `C_t <= 1-lambda**(w-1)` in valid states. A
threshold above that bound makes skips impossible (the runner warns). For example,
lambda=.99, w=5 gives a bound of about .0394, below theta=.05. The chosen theta=.025
permits all five default windows without assuming a monotonic delay relationship.

## Differences from existing code and next stage

- The original SLWE assigns columns by symbol arrival order. This harness pins
  known generated labels `"0".."K-1"` to matching probability columns for both
  estimators, including categories absent from a sample. No core code is changed.
- Existing analysis uses component-mean absolute error; this experiment uses
  total variation and discrete IAE. Its estimate/truth offset is preserved.
- The parent Thesis prototype uses lambda as the observation weight and resets
  unobserved contexts. Neither behavior is used here: this is an unconditional
  multinomial estimator with retention lambda and no selective forgetting.

After manual sanity review, the next useful stage is a small paired-seed replication
plus a stationary control to estimate fluctuation-triggered skips. Then vary drift
magnitude and regime duration, checking whether each (lambda, theta, w) combination
can trigger. Report uncertainty before claiming improvement or a monotonic w trend.
PeARL can be added as an adaptive baseline later. Those larger studies are not
implemented here.
