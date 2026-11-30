# Findings

The prespecified setting **w=200, θ=0.30, α=0.25, λ=0.99** greatly reduced late harmful jumps and reproduced conventional SLWE accuracy closely. The **w=40, θ=0.10** setting had lower full-sequence IAE in both conditions and both subject splits. [Full numerical results](RESULTS.md)

## 1. Did it outperform w=40, θ=0.10?

Across all 18 recordings, the long-window method added **214.538 clean IAE** and **491.965 noisy IAE** relative to w=40, θ=0.10. This is 1.16% and 1.53% more IAE, respectively. Clean PRIAE was +0.241% versus +1.384%, and noisy PRIAE was +0.073% versus +1.579%. The long-window setting beat the earlier θ=0.05 setting on pooled clean IAE by 402.770 but added 126.689 noisy IAE. [All scoring scopes](results/summary.csv)

## 2. Did it improve full-sequence accuracy against conventional SLWE?

The pooled improvement was **45.327 IAE clean** and **23.857 IAE noisy**, over 213,305 scored observations per condition. The corresponding full-sequence PRIAEs were +0.241% and +0.073%. After excluding the first 500 recording observations, the gains were +0.210% and +0.054%. Outside the first 500 after actual changes, with recording initialization also excluded, PRIAE was −0.0317% clean and −0.00173% noisy. [Full and initialization-excluded scores](results/summary.csv)

## 3. How much early adaptation benefit was preserved?

| Strict post-transition window | Clean long PRIAE | Clean θ=.10 PRIAE | Share of clean gain | Noisy long PRIAE | Noisy θ=.10 PRIAE | Share of noisy gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| First 100 | +0.00423% | +7.573% | 0.056% | +0.000720% | +5.021% | 0.014% |
| First 200 | +0.0561% | +10.795% | 0.52% | +0.0225% | +6.278% | 0.36% |
| First 500 | +0.343% | +6.485% | 5.29% | +0.0983% | +3.289% | 2.99% |

The development split had first-100 PRIAE of −0.00231% clean and −0.00652% noisy. In pooled age bins 0–99 and 100–199, both 40-observation methods led by wide margins. At ages 200–299, the long-window setting beat θ=.05 in both conditions and trailed θ=.10 on pooled data. At ages 300–499, it beat both partial baselines and slightly beat conventional SLWE. At ages 500–999 and 1000–1999, it outperformed both partial baselines while IAE was slightly above SLWE. The age-2000+ bin has only 75 observations per condition, all in development. There the long-window result was essentially equal to SLWE and slightly behind θ=.10, with zero long-window or θ=.10 jumps. [Age bins by split and role](results/age_summary.csv)

The loss of early accuracy gain coincided with fewer and smaller jumps. There were 84 clean and 65 noisy executed skips within the first 100 observations, versus 253 and 223 at θ=.10. Mean applied TV in that window fell from 0.05666 to 0.000267 clean and from 0.04628 to 0.0000708 noisy. Median reference age in the same window rose from 40 to 866 clean and from 52 to 954 noisy. [Early event distributions](results/distributions.csv)

## 4. Were harmful late jumps reduced?

At age **500+** within genuine activity-change segments, harmful jumps fell to **21 clean** and **12 noisy**. The θ=.10 counts were 629 and 419, and the θ=.05 counts were 1,362 and 1,157. The long-window incidence was 0.217 clean and 0.124 noisy per 1,000 scored observations in those ages, reductions of 96.7% and 97.1% from θ=.10. Relative to conventional SLWE, late PRIAE was still −0.0340% clean and −0.00472% noisy. [Late error and incidence](results/summary.csv) · [Event outcome figure](plots/skip_outcomes.png)

Over the whole scored sequence, the long-window setting executed 233 clean skips and 170 noisy skips. Of these, 163 and 106 were immediately beneficial, 60 and 44 were harmful, and 10 and 20 were neutral. There were 236 clean and 176 noisy triggers, including three and six triggers with zero applied displacement. Those triggers still cleared the history. [Skip events](results/skip_events.csv) · [Schedule counts](results/schedule_summary.csv)

## 5. How did the changes affect detection delays and jump sizes?

First-100 coverage fell from **147 to 84 of 195 clean transitions** and from **133 to 65 of 195 noisy transitions** compared with θ=.10. Median first-skip age among segments reached rose from 31 to 81 clean and from 32 to 89 noisy. On the transitions reached by both within their segment, the paired median delay increased by 38.5 clean and 52 noisy observations. The long-window method missed the entire segment at 48 clean and 73 noisy transitions. It had no eligible detector check in the first 100 at 19 clean and 11 noisy transitions. Early coverage and accuracy both fell substantially under the stricter setting. [Transition timing](results/timing_summary.csv) · [Paired timing](results/paired_timing.csv)

Median gaps between executed skips rose from 55 to 798 observations clean and from 60 to 892 noisy. The smallest observed gap was 200 in both conditions, consistent with the 199 unavailable checks after each trigger. The two methods shared only five clean and three noisy executed indices across all paired streams. Despite the longer refill, more checks were eligible over the whole stream because triggers were rarer. The eligibility share rose from 66.6% to 76.3% clean and from 73.3% to 81.9% noisy. [Skip spacing and overlap](results/distributions.csv) · [Schedule overlap](results/schedule_overlap.csv)

Among eligible checks, median C rose from 0.0347 to 0.0595 clean and from 0.0381 to 0.0621 noisy. Among executed jumps, median C rose from 0.1056 to 0.3049 and from 0.1048 to 0.3040. Mean reference age rose from 113.2 to 751.6 clean and from 141.2 to 950.0 noisy. Mean full extrapolation TV fell from 0.16687 to 0.02404 clean and from 0.13884 to 0.01501 noisy. The applied jump is one quarter of the full extrapolation, so mean jump TV fell from 0.04172 to 0.00601 clean and from 0.03471 to 0.00375 noisy. The existing extrapolation scales the displacement from the reference by `λ^m / (1 − λ^m)` to obtain the increment beyond the ordinary update. This factor shrinks with reference age, so a high detector statistic can still produce a small jump. [Distributions](results/distributions.csv) · [Detector figure](plots/detector_distribution.png)

## 6. Did both conditions improve?

Both improved slightly over conventional SLWE on pooled full-sequence IAE in both splits. Development PRIAE was +0.215% clean and +0.070% noisy. Exploratory validation PRIAE was +0.272% clean and +0.076% noisy. The θ=.10 values were +0.600% and +1.366% in development and +2.285% and +1.788% in exploratory validation. Relative to SLWE, the long-window method improved all 18 clean recordings and 15 of 18 noisy recordings. The three noisy losses were HASC1006, HASC1009, and HASC1014. [Per-recording scores](results/per_recording.csv)

## 7. Were the results consistent across subjects and activities?

Full-sequence IAE improved slightly versus SLWE for all seven subjects in both conditions. Relative to θ=.10, the long-window method improved one of seven clean subject totals (person103) and zero of seven noisy subject totals. It beat θ=.10 on 6 of 18 clean recordings and 0 of 18 noisy recordings. [Subject summaries](results/per_subject.csv) · [Direct recording comparison](plots/w40_t100_vs_w200_t300.png)

By activity, the long-window setting beat θ=.10 on clean `stDown`, `stUp`, and `walk`, and on noisy `stDown` and `stUp`. It still trailed conventional SLWE on both stair activities in both conditions. The largest loss against θ=.10 was clean `stay`, where PRIAE dropped from +24.94% to +1.95%. Under noise, only `stay` and `walk` improved over SLWE in the pooled activity totals. [Activity summaries](results/per_activity.csv)

The experiment measures the combined effect of changing the window and threshold. It uses previously studied subjects and a single saved noise realization per recording. The subject split supports an exploratory consistency check within these data.
