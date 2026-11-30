# Theory established before normalized-trigger experiments

## Ordinary stationary SLWE

Use retention lambda in [0,1), X_t a one-hot IID categorical observation and p its constant probability vector. The recurrence is P_t=lambda P_(t-1)+(1-lambda)X_t. After centering, independent innovations give

`V = lambda^2 V + (1-lambda)^2 diag(p_i(1-p_i))`, hence

`Var(P_i) = c p_i(1-p_i), c=(1-lambda)/(1+lambda)`.

The full covariance is `c*(diag(p)-p p^T)`, so coordinates are not independent. Autocovariance at lag h is `lambda^h V`. Therefore

`Var(P_t,i-P_(t-h),i) = 2c(1-lambda^h)p_i(1-p_i)`.

This is the stationary asymptotic formula in the brief. It assumes ordinary updates without intervening jumps, IID observations, fixed p, and stationarity of the estimator state. It is not the variance of an arbitrary adaptively skipped trajectory. NIST gives the equivalent EWMA variance using **observation weight** rather than retention: [EWMA control charts](https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc324.htm). The derivations here are direct recurrence calculations.

## Finite age and skipping invalidate unqualified use

For deterministic reset estimate R followed by m ordinary observations, `P_m=lambda^m R+(1-lambda)*sum_(j=1)^m lambda^(m-j) X_j`. With a=m-h>=0:

`E(delta | R) = (1-lambda^h)*lambda^a*(p-R)`.

`Var(delta | R) = c*[(1-lambda^h)^2*(1-lambda^(2a)) + (1-lambda^(2h))]*p_i(1-p_i)`.

As a grows, this approaches the stationary formula. Immediately after a skip, the mean displacement need not be zero, and the random reset estimate need not have stationary variance. Under IID data, future innovations after a stopping time remain IID, but pooling adaptively selected eligible times creates further selection effects. Treating the original raw displacement as a zero-mean normal statistic after each reset is therefore unjustified. We retain that direct proposal as a development **ablation**, named `stationary_delta`.

## Defensible correction: lagged predictive innovation

Let Q=P_(t-h) be the oldest eligible post-update snapshot, A=1-lambda^h and

`Y = P_t-lambda^h Q = (1-lambda)*sum_(j=0)^(h-1) lambda^j X_(t-j)`.

There are h ordinary updates between the snapshots, and reset history prevents crossing a skip. Thus Y is exactly independent of the value of the previous skipped state for a fixed observation window. This identity holds even when the reset was inaccurate. We test the residual

`R_t = Y - A*p_tilde_(t-h)`.

`p_tilde_(t-h)` uses only a rolling buffer of at most B=200 **raw category observations ending at t-h**. It is snapshotted alongside the trigger history. No observations in the last h are used to estimate its reference probability, and it is never given activity labels or empirical/known references. With b available observations, Jeffreys pseudocount beta=0.5 per category gives `(counts_i+beta)/(b+r*beta)`. The buffer is trigger-only state, does not affect the estimator or skip reference, and is not selectively reset at detected changes.

For fixed windows under IID p, past counts and the last h observations are independent. The residual variance is

`v_i = [c*(1-lambda^(2h)) + A^2*b/(b+r*beta)^2] * p_i*(1-p_i)`.

The second term accounts for sampling variability of the lagged probability estimate. Smoothing introduces bias `E(R_i)=A*beta*(r*p_i-1)/(b+r*beta)`; this is not silently assumed zero. We plug in the lagged smoothed probability for p. Studentization, finite b, category selection and short h still make this an approximation. We call this correction `conditional_innovation`; it is not the original uncentered Z formula, and will be reported separately from it.

The numerator can be evaluated stably as `(P_t-Q)+A*(Q-p_tilde)`; this avoids subtracting two near-unit states before a second cancellation. The correction retains the exact w snapshots/h=w-1 semantics, ordinary update, update counter, skip reference, extrapolation and resets. It changes only the information used by the trigger. The identity also explains why a poor reset estimate should not itself be evidence for another regime change.

## Threshold and numerical floors

For both statistical variants, `Z=max_i abs(residual_i)/sqrt(max(v_i, coefficient*1e-6, 1e-30))` and `gamma=norm.isf(alpha/(2*r))`; equality triggers. For `stationary_delta`, residual is the uncentered delta and coefficient is 2cA. For `conditional_innovation`, use the coefficient above. The scale-aware Bernoulli-variance floor 1e-6 and absolute variance floor 1e-30 are fixed before development. Floors only affect the decision, never the applied estimate. Jeffreys smoothing also prevents exact zero/one plug-in probabilities. Both floor-hit counts and eligible statistics are logged.

Compute `1-lambda^h` with `-expm1(h*log(lambda))`, explicitly handle lambda=0, and use the same stable expression for twice h. Lambda=1 is invalid. At floating-point values extremely close to 1, the absolute floor can dominate; this is documented numerical suppression rather than a claimed calibrated test. Normal inverse survival is computed directly, avoiding loss in `1-alpha/(2*r)`; see [SciPy norm.isf](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.norm.html).

Bonferroni would control simultaneous coordinate tests at a **single fixed time** if every marginal tail probability were valid. It does not require independent coordinates, but their normal approximations are weak for h=9, rare categories and sparse observations. It does not provide a sequential per-run false-alarm guarantee. Overlapping windows, eligibility/reset selection, estimated p, observation autocorrelation and nonstationarity further invalidate a literal alpha interpretation. Under full-rate HASC observations, normal/IID assumptions are particularly questionable.

## Predeclared development experiment and safeguards

Candidates: `stationary_delta` and `conditional_innovation`, each at alpha in {0.05,0.01,0.001,0.0001}. B=200, beta=.5, both floors, lambda=.99 and w=10 are not tuned. Conventional SLWE and exact original fixed_absolute trigger are controls. Only the 3 development subjects (7 sequences) inform selection; both saved clean/noisy streams are used. No HASC performance has been computed for a statistical candidate when this specification is written.

First aggregate within subject/scenario so recordings do not become independent subjects. For each candidate calculate ratios to SLWE for full IAE and total transition-window IAE, rate ratio to original skipping, and the fraction of transitions without an event before the next change. A candidate is eligible if numerically valid, its mean event-rate ratio is <=0.5, its worst-scenario mean transition-IAE ratio is <=1.10, and its worst-scenario missed-transition fraction is <=0.5. Among eligible candidates minimize equal-weight mean(full IAE ratio, transition IAE ratio), with candidate name as deterministic tie-breaker. This is a predeclared compromise, not minimum IAE alone. If none qualifies, select the smallest sum of normalized guardrail violations, then the same compromise score, and explicitly label it a failed-guardrail exploratory candidate. Do not expand the grid after seeing outcomes.

Synthetic calibration: IID uniform, dominant and rare-category distributions at r=3,8,16; compare realized events/eligible decision and probability of at least one event per run with nominal alpha. Also verify variance by independent weight algebra and Monte Carlo. Synthetic regression after freeze: new seeds 8000-8029, r=3,4,8,16, 3x300 matched abrupt regimes; r=3 uses original probabilities exactly, higher r embed the three category probabilities with 10% total uniform tail mass. Retain repository synthetic white-noise semantics for a secondary synthetic noisy scenario only. HASC noise always reuses saved continuous-corruption observations.
