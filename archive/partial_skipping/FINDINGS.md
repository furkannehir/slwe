# Findings from the partial-skipping sweep

Smaller jumps reduce the severe damage caused by full skipping, and retain some faster adaptation, but **no tested positive α improves full-sequence accuracy over SLWE on any real-world dataset group**. This is an exploratory comparison, not an alpha-selection claim. All six alpha values, including the zero control, remain in the full report.

## CWRU: transition benefit is brief

| α | Full IAE | Full PRIAE % | First100 PRIAE % | First500 PRIAE % | Triggers | Executed skips | Immediately beneficial | Immediately harmful |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| — | 16973.474 | 0.000 | 0.000 | 0.000 | 0 | 0 | 0 | 0 |
| 0.000 | 16973.474 | 0.000 | 0.000 | 0.000 | 9854 | 0 | 0 | 0 |
| 0.100 | 20454.916 | -20.511 | 12.060 | -2.303 | 10147 | 10147 | 3581 | 6566 |
| 0.250 | 25887.839 | -52.519 | 12.171 | -16.396 | 10190 | 10190 | 3992 | 6198 |
| 0.500 | 34431.848 | -102.857 | 2.611 | -44.870 | 10456 | 10456 | 4398 | 6058 |
| 0.750 | 43134.498 | -154.129 | -13.795 | -71.495 | 10802 | 10802 | 4773 | 6029 |
| 1.000 | 52774.762 | -210.925 | -32.906 | -109.621 | 11288 | 11288 | 5073 | 6205 |

On the reused 2/3 HP evaluation scenarios, α=0.10 and 0.25 give first-100 PRIAE of +12.06% and +12.17%, compared with −32.91% for full skipping. However, their full-sequence PRIAE is −20.51% and −52.52%. Every positive α worsens full IAE in every one of the 14 evaluation scenarios; the pooled loss is not caused by a few isolated outliers. At α=0.50, the first-100 benefit is only +2.61%; α=0.75 and 1 are harmful even in this short window.

By 500 observations the pooled CWRU advantage has disappeared for every tested positive α: PRIAE is −2.30%, −16.40%, −44.87%, −71.50%, −109.62% in increasing-alpha order. Excluding the first 500 initialization observations makes full-sequence PRIAE −24.88%, −60.27%, −113.89%, −167.64%, −227.68%. The damage is not an initialization artifact. The development-load pattern agrees qualitatively, without making the reused evaluation independent.

### Error in different parts of the sequence

These windows are descriptive and fixed for every α. “Outside500” below means outside annotated post-change windows and after initialization; it does not prove that a real recording is stationary. The middle band is observations 101–500 after each change (zero-based offsets 100–499).

| Method | Interval | Scored observations | IAE | PRIAE % |
| --- | --- | --- | --- | --- |
| a0p00 | first100 | 2000 | 614.192 | 0.000 |
| a0p00 | outside500_excluding_initialization | 187000 | 14096.634 | 0.000 |
| a0p00 | post100_to500 | 8000 | 964.648 | 0.000 |
| a0p10 | first100 | 2000 | 540.123 | 12.060 |
| a0p10 | outside500_excluding_initialization | 187000 | 17960.200 | -27.408 |
| a0p10 | post100_to500 | 8000 | 1075.075 | -11.447 |
| a0p25 | first100 | 2000 | 539.441 | 12.171 |
| a0p25 | outside500_excluding_initialization | 187000 | 23286.008 | -65.188 |
| a0p25 | post100_to500 | 8000 | 1298.261 | -34.584 |
| a0p50 | first100 | 2000 | 598.156 | 2.611 |
| a0p50 | outside500_excluding_initialization | 187000 | 31240.842 | -121.619 |
| a0p50 | post100_to500 | 8000 | 1689.110 | -75.101 |
| a0p75 | first100 | 2000 | 698.921 | -13.795 |
| a0p75 | outside500_excluding_initialization | 187000 | 39246.400 | -178.410 |
| a0p75 | post100_to500 | 8000 | 2008.710 | -108.233 |
| a1p00 | first100 | 2000 | 816.298 | -32.906 |
| a1p00 | outside500_excluding_initialization | 187000 | 48055.507 | -240.901 |
| a1p00 | post100_to500 | 8000 | 2493.289 | -158.466 |

The first-100 gains coexist with losses later in the transition and outside annotated transition windows. α=0.10 still executes 10,147 skips across just 20 evaluation transitions; 10,029 occur outside their first-100 windows, and 6,566 immediately increase TV error versus 3,581 that decrease it. Full skipping executes 11,288 skips. Attenuating jumps has not removed excessive triggering.

## Other datasets and retained synthetic adaptation

HASC clean gives first-100 PRIAE +13.94%, +15.97%, +7.91%, −3.13%, −17.42% for α=0.10, 0.25, 0.50, 0.75, 1. Full PRIAE remains negative for every positive α (−17.97% through −254.85%). HASC noisy has the same short-window pattern; α=0.10 gives a small first-500 benefit of +0.19%, while full IAE is still 5.65% worse. This small exploratory difference is not evidence of a robust improvement. EEG gives negative full, first-100 and first-500 PRIAE for every positive α, including inherited sensitivity masks.

For synthetic clean data, full PRIAE is +32.51%, +49.78%, +59.53%, +61.26%, +58.52%; first-100 PRIAE is +24.76%, +44.57%, +58.74%, +64.40%, +63.42%. For synthetic noisy data, full PRIAE is +18.13%, +28.90%, +36.64%, +38.32%, +36.24%, while first-100 PRIAE is +17.75%, +32.59%, +44.93%, +49.84%, +51.73%. Thus α=0.10 retains meaningful estimation improvement but sacrifices much of full skipping’s transition advantage. Intermediate attenuation retains more of it. Some intermediate values have lower full IAE than α=1 in this sweep, but no winner is adopted or treated as confirmatory.

The transition curves show the distinction: synthetic skips shorten the initial error decay, while real-data skips continue to introduce fluctuations after conventional SLWE has settled. This describes faster adaptation, not measured wall-clock acceleration. No observations or SLWE updates were omitted.

## Individual jumps: less overshoot can also mean less correction

At the reproduced original t=3894 state, the pre-jump TV is 0.015898433. Hypothetical α=0.10, 0.25, 0.50, 0.75 and 1 produce TV 0.081458590, 0.179798825, 0.343699216, 0.507599608 and 0.671500000. Attenuation reduces the overshoot, but every tested positive jump still worsens this already accurate state. In actual free-running replays, all alpha values trigger here but arrive with different before vectors.

At t=6001, the original ordinary TV 0.670308272 falls to 0.491405612 after the full jump, narrowly worse than SLWE’s 0.487231057. Interpolating that fixed original state with α=0.10, 0.25, 0.50 and 0.75 gives after-TV 0.652418006, 0.625582607, 0.580856942 and 0.536131277. Smaller jumps sacrifice this local correction. In actual replays only α=1 triggers at exactly t=6001; forcing the same event in other runs would answer a different question. See the complete vectors in [EVENT_ANALYSIS.md](EVENT_ANALYSIS.md).

## What this establishes

The controlled implementation shows that jump magnitude matters: reducing it reduces losses relative to full skipping and permits short-lived transition gains on CWRU and HASC. It does not establish that aggressive magnitude is the sole cause of real-data failures. The online trajectory feeds the unchanged detector, so event counts and timing also change. The fixed-state diagnostics isolate only the immediate effect of magnitude; the free-running comparison measures the combined closed-loop consequence.

The full destination is an exponentially weighted histogram over the interval since the last skip reference. With real temporal dependence, short observed runs can yield destinations far from the segment-wide empirical frequencies. Scaling does not make those destinations accurate, nor does it distinguish drift from ordinary within-recording fluctuations. This is a plausible explanation consistent with these traces, not a causal proof that autocorrelation alone explains the cross-dataset difference.

All 750 probability trajectories pass the inherited 1e−10 simplex tolerance. No clipping or normalization is used. Raw floating-point excursions are logged rather than hidden: the global minimum is −3.774758283725532e−15, maximum 1.0000000000000033, and maximum normalization error 4.440892098500626e−15. There are 1,826,412 out-of-bound coordinate entries across all repeated trajectories, all within that tolerance; these are not 1,826,412 materially invalid probability vectors.

The result supports attenuation as a way to limit damage, not as a successful general real-world fix under the original trigger. Retain conventional SLWE as the overall real-data accuracy baseline. Any future fixed-alpha study should choose its candidate using development data and assess new recordings, explicitly checking both short-transition gains and accumulated within-regime costs. No detector or further algorithm is implemented here.
