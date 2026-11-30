# Early categorical drift detection and reference-age scheduling

This experiment changes detection, reference choice and scheduling only. The categorical input/preprocessing, lambda=.99 SLWE recurrence, original extrapolation and original post-skip behavior are unchanged. The existing ScheduledSkipping adapter only substitutes a scheduling boolean for the original threshold gate; its arithmetic AST remains identical. The original threshold baseline still uses w=10 and theta=.025. Previous adaptive-window outputs are reused without modification.

## Shared causal distributions

For each recent length w in10/20/30, keep the latest w categorical observations and a disjoint historical window of250 observations immediately preceding them. Counts yield normalized27-category distributions p and q, with no numerical meaning assigned to the category IDs. Hellinger distance is `H=sqrt(.5*sum((sqrt(p)-sqrt(q))**2))`. Empirical zeros are valid; no smoothing is needed for this distance. Warmup requires250+w observations. Every new observation updates counts and is checked, not just every25 observations.

The historical window rolls normally, including during detected drift; it is never reset using annotated boundaries. Monitors never ingest skipped estimates. A causal score stream is shared across policies and both reference-age targets. Only the packet for the current observation is available to a controller; prefix tests verify that future observations cannot change it. Arrays are retained for audits, but an online implementation needs only bounded observation/count buffers plus causal estimator snapshots. Original estimator histories are retained here for reproducibility.

Per-observation score/onset work is O(K+w), with O(K+250+w) observation/count storage for fixed K and w; each detector's episode/accumulator update is O(1). Full stored score/state/estimator trajectories are audit output overhead, not an online decision requirement. No speedup benchmark is claimed from these structural costs.

## Two predeclared detector families

The **short-window** detector enters drift after H exceeds .35/.50/.65 for1 or3 consecutive observations. The **sequential** detector accumulates `S[t]=max(0,S[t-1]+H[t]-.30)` while steady, entering when S exceeds .5/1/2 and there have been1 or3 consecutive positive increments. S can therefore cross even when no individual H is as large as its decision limit. This is a rectified accumulation of distribution distance, not a likelihood-ratio CUSUM with known error guarantees. Inspiration: [Page (1954)](https://doi.org/10.1093/biomet/41.1-2.100) and [NIST's CUSUM description](https://itl.nist.gov/div898/software/dataplot/refman1/auxillar/cusum.htm). Their classical calibration does not apply to these overlapping categorical-window scores.

Each family latches its drift episode after entry. Exit requires10 consecutive quiet observations: H<=.7*entry threshold for short-window detection, or H<=.30 for sequential detection. The accumulator is frozen during drift and reset on exit. The short positive-run count resets on exit. A new detector entry is required for a new episode. Adjacent rolling windows overlap strongly;3 consecutive crossings are not3 independent confirmations.

## Common onset estimate

At each eligible observation t, use the last2w observed symbols as possible onset history. Current recent/historical histograms are smoothed with a **total** uniform pseudocount of1 solely for this log calculation, avoiding infinite log ratios for unseen symbols. For every candidate suffix with at least5 observations, sum `log(p_smoothed[x]/q_smoothed[x])` over it. Choose the suffix with the largest score; its first observation is r, the estimated change start. Ties select the earliest candidate. This is a bounded retrospective heuristic using current observations, not a statistical onset-confidence interval. The current data also fit p, so its fit score must not be interpreted as a calibrated test statistic. It can precede or follow the true boundary.

The same onset heuristic applies to both detector families. Decisions use H or S only; the onset score is not an additional threshold tuned on targets. No true boundaries, regime targets, load labels or future data enter online decisions.

## Immediate eligibility and unchanged skip mathematics

Target ages M=20/50 mean minimum **observations since r**, not an additional wait after detection. At t, the detector first reads x[t]. If an entry is accepted, restore the causally stored tracker snapshot p[r-1] **before the tracker processes x[t]**, leave its current p[t-1] unchanged, and set its counter to `m_before=t-r`. Only references with `last_completed_skip<r<=t` are allowed; otherwise the interval contains a prior jump and the ordinary recurrence would not connect that reference to the current estimate.

Set `due=max(t,r+M-1)`. Then process x[t] exactly once through the original recurrence. If due==t, the unchanged skip body executes in that same call; otherwise it remains pending. At a skip, actual `m=skip_t-r+1>=M`, including every observation since r. It is never silently capped at M. For an onset25 observations old, M20 skips immediately with m25; M50 waits25 more observations. No observation is updated twice, no earlier output is rewritten, and refreshing the reference itself does not change the estimate.

The original formula remains `p_new=p_ref+(p_current-p_ref)/(1-.99**m)`, with its original numerically stable denominator calculation and post-skip reset/history clearing. For an interval with no intervening jump, this equals its normalized exponentially weighted symbol histogram. Independent validation checks that identity and the stored historical snapshot. Using the wrong m would break the equation; no deliberately incorrect-counter variant is introduced.

Only one skip may be pending; its reference/time cannot be replaced. After completion, require the detector to be steady, no pending skip, and at least100 observations since that skip before re-arming. A later entry still needs a reference after the previous skip. This prevents multiple skips within one accepted episode, not every possible repeated alarm around a physical transition. Such events are measured offline.

## Frozen development selection

Each family has18 settings:3 recent lengths x3 thresholds/limits x2 persistence requirements. Each runs at both M20/M50. One configuration per family is selected on loads0/1, equally weighting all four load/age cells. There is no post-evaluation choice of the best family or age. The utility is `.4*PRIAE100+.3*PRIAE500+.2*PRIAE_excluding_startup+.1*hit30_percent-.5*outside_post100_per1000-.5*immediate_worse_per1000-skip_pairs_le100_per1000`. The early-hit term uses accepted entries within the first30 true post-change observations. Scoring labels enter this offline development objective only.

Activity requires a completed skip in every development load/age cell. If no candidate qualifies, report the best inactive result as inactivity, not acceleration. Ties within1e-9 utility prefer higher first100 accuracy, lower outside-window rate, lower harmful-event rate, then ID. If selected accuracy remains negative or events remain frequent, report that plainly; activity alone is not success. Freeze both selected configurations and hashed audited development artifacts before opening loads2/3. These loads were examined in earlier work, so evaluation is exploratory.

## False alarms, dependence, metrics and controls

All thresholds are empirical tuning parameters, not nominal IID significance levels. Within-regime temporal dependence, overlapping windows and the sparse27-category alphabet can create large distances and sustained accumulations under an unchanged generating process. Report outside-post100/500 counts and rates, initialization events, repeated-event counts, and first10/20/30 hits separately. Outside-window events are diagnostics, not verified physical false positives: the CWRU regimes are artificial joins and can fluctuate internally. A fixed IID versus persistent stationary-stream stress diagnostic and the previously measured categorical/block autocorrelations illustrate these limits without retuning anything.

IAE sums post-observation total variation against existing empirical full-regime references; PRIAE=100*(IAE_SLWE-IAE_method)/IAE_SLWE. All timing/error windows align to true boundaries offline. “Within B observations” uses offsets0..B-1; delay offset9 is the tenth new observation. Excluding initialization drops indices0..499 from both scores. Immediate error compares pre/post jump at the same observation/target.

Five random controls per selected family/age match per-scenario completed counts, ordered actual m values and reference-to-detection ages. They randomly place nonoverlapping intervals without labels and use the same age-eligible scheduling/formula, including immediate jumps. They are offline diagnostics using event counts/ages from a completed run, not online competitors; spacing/cooldown states differ. Matching m helps avoid confusing weaker extrapolation with better timing. Earlier oracle reset results provide contextual upper-performance references only; they are neither online competitors nor universal mathematical upper bounds on error improvement.

No further detector family, threshold search, estimator equation or alternative algorithm follows this experiment automatically.
