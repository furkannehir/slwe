# Categorical adaptive-window timing

The ADWIN principle is to retain a growing suffix while older/recent means remain compatible, then discard an older part when evidence of change appears. We use that principle, not River's scalar ADWIN on category IDs and not the compressed ADWIN2 implementation. References: [Bifet and Gavalda, original manuscript](https://www.cs.upc.edu/~gavalda/papers/adwin06.pdf), [published paper](https://doi.org/10.1137/1.9781611972771.42), and [River documentation](https://riverml.xyz/latest/api/drift/ADWIN/). The original independence assumption does not automatically hold for vibration symbols.

## Observations and test

Each category becomes a 27-dimensional one-hot vector. Each consecutive, nonoverlapping block of five observations becomes their mean vector, with coordinates in [0,1]. No observations are discarded; category relabeling cannot change distances or split choices. The detector stores at most 500 or 2,000 observations, expressed as 100 or 400 blocks. Checks occur after observation indices 9,19,... . Only completed blocks enter a check.

Every admissible cut leaves at least 25 or 100 observations on either side. Cuts advance by ten observations; the last admissible cut is also included.

The minimum total size for an eligible test is therefore50 or200 observations. A retained window can be smaller during startup or immediately after a cut; no test is made until both sides can meet the minimum.

At a check, let n0,n1 count **blocks** on either side. For coordinate j, compare the absolute difference of the two block-vector means to

`epsilon = sqrt(0.5*(1/n0+1/n1)*log(2*K*M/delta))`.

Here K=27 and M=Bmax*(Bmax-1)/2, with Bmax the maximum number of blocks. This conservatively covers all possible suffix starts and splits in the maximum horizon, including data-dependent retained-window starts. For independent bounded blocks with the same expectation, weighted Hoeffding plus a union bound controls the probability that any such coordinate/cut exceeds its bound at a fixed check by delta. It is a nominal **per-check** bound, not a sequential run-level false-alarm guarantee. Scores are the largest coordinate difference divided by its epsilon. Strict score>1 declares change. The largest-score cut estimates the first recent observation r; ties use the earliest tested cut and then category index.

After a significant test, the adaptive window drops the older side once, keeping the recent side; otherwise it grows up to its cap. Detection continues while the tracker is waiting or unarmed, so changes may be logged but suppressed. No labels, true boundaries, empirical regime targets, future symbols, or skipped estimates enter the detector. A precomputed monitor stream is just a causal prefix function; controllers read the packet for their current observation only. This sharing is tested against processing a truncated prefix.

The simple fixed-window comparator waits for a full 500-observation window, compares its two equal halves, and never shrinks. It uses the same block size, bound, historical-reference controller, anchor sensitivity/evidence/rearming and delays. It is a predeclared baseline, not separately optimized. It therefore does not isolate every window-management effect of the separately optimized adaptive configuration.

## Historical reference and unchanged skipping

All trackers use the existing ScheduledSkipping adapter: only its boolean gate schedules the original skip body; ordinary SLWE updates, extrapolation arithmetic and post-skip reference/history/counter behavior are unchanged. Lambda=.99 throughout. Conventional SLWE, original threshold skipping (w=10,theta=.025) and previous selected Hellinger outputs are reused exactly.

A detection after observation t proposes r, the first recent observation. Its reference is the causally stored tracker estimate **after x[r-1]**, including any earlier skip strictly before r. A proposal must satisfy `last_completed_skip < r <= t`. Otherwise it is rejected: a historical reference cannot be combined with a current estimate that had an intervening jump under the ordinary recurrence.

For an accepted proposal, assign `p_ref=stored_p[r-1]` and `m=t-r+1` without changing the current estimate. Set the due time to `max(t+d, r+minimum_evidence-1)`, with d=20 or50 **additional post-detection observations**, and evidence minimum 50 or200 observations since r. Thus actual m at the skip is `due-r+1`, not d. Every intervening observation is counted. If the minimum-evidence guard postpones the skip beyond t+d, the actual delay is logged explicitly. The unchanged formula is applied once:

`p_new = p_ref + (p_current-p_ref)/(1-lambda**m)`.

All observations between r and the skip follow ordinary SLWE with no other jumps. Consequently the result equals their normalized exponentially weighted categorical histogram; an independent check verifies this identity. Refreshing a historical reference never rewinds the current estimate. No retrospective application changes earlier outputs. Storage uses the original model's causal estimate history; only indices already processed can be read. This implementation retains full histories for audits; a bounded snapshot buffer could reduce memory but is outside this experiment.

## Re-arming

Only one skip may be pending and its reference/due time cannot be replaced. After a skip, require at least 100 observations and two or four consecutive eligible nonsignificant checks before re-arming. Ineligible warmup checks do not count as quiet evidence. Every subsequent proposed reference must follow the last skip, preventing reuse of an interval that already contained a jump. Each accepted episode yields at most one skip. Without ground truth, this cannot guarantee one event per physical change; repeated accepted/raw entries and skips near annotated boundaries remain measured offline.

## Frozen development search

The complete 2^5 grid has 32 configurations, each evaluated at both delays: minimum segment25/100, maximum window500/2000, delta .01/.1, minimum evidence50/200, and quiet checks2/4. The first combination is the anchor. One configuration is chosen for both delays on 0/1 HP; loads2/3 are not opened until the choice and development artifacts are hashed. Recordings have been seen previously, so this is exploratory.

Each load/delay cell contributes equally. Utility is `.4*PRIAE100 + .4*PRIAE500 + .2*PRIAE_excluding_startup - .25*skips_per1000 - .25*immediate_worse_per1000 - 1.0*skip_pairs_le100_per1000`. Activity requires at least one completed skip in every development load/delay cell. A zero-event configuration is reported as inactive, never successful acceleration. If every candidate fails the activity rule, the top utility is still reported with that limitation. A nonpositive best utility is not called development success. Ties within1e-9 use higher first500, higher startup-excluded accuracy, lower harmful-event rate, then candidate ID. No delay, equation, block size or objective is changed after results.

## Dependence, targets and controls

Five-observation blocking reduces the number of nominal independent units and is more conservative than counting all symbols as independent. Adjacent blocks can still be strongly dependent. Positive autocorrelation reduces effective evidence and can produce nominally significant distribution fluctuations without a lasting regime change. Neither the Hoeffding guarantee nor delta can be interpreted as a calibrated false-positive rate on CWRU. Blocking can also delay detection, making an inferred reference old and extrapolation weak. We report per-regime one-hot and block-vector autocorrelation, and a fixed synthetic IID/persistent-stream diagnostic; neither changes detector parameters.

Empirical per-regime references and true boundaries enter offline scoring only. IAE sums post-observation total variation; PRIAE is percentage reduction relative to SLWE. Windows of100/500 start at the true change, independently of detected timing. Initialization exclusion removes the first500 samples from both scores. Immediate change compares pre/post jump at the same sample/target. Window cuts are approximate onset estimates, not physically labeled changes in the original recordings; CWRU joins are artificial.

Five random controls per selected adaptive/fixed configuration match, per scenario, event count, ordered reference-to-skip ages m, and reference-to-detection ages. Nonoverlapping intervals are placed without labels by uniformly composing remaining slack into gaps. The same historical-reference restoration and skip formula are then replayed. These are offline controls using the online run's final counts/ages, not deployable detectors. Unlike a count-only control, they preserve extrapolation strength; spacing and monitor states still differ. Oracle comparisons are contextual and use labels only for those earlier oracle schedules. No alternative approach follows this experiment automatically.
