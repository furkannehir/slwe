# Trigger diagnosis (Stage 1; no estimator changes)

Actual frozen HASC parameters: lambda=0.99, w=10, h=9, theta=0.025. Bound 1-lambda^h=0.086482753; theta is 28.91% of the attainable bound. Every observed C_t obeyed it within roundoff. configuration_bounds.csv covers all saved synthetic lookback settings.

C_t exists only after w snapshots. Reset-induced missing values are excluded from density plots, not set to zero. Rates use exposed observations: raw outside-window counts are misleading because transition windows occupy only 9.14% of the recording.

| Scenario | Events/1,000 | Immediate jumps increasing error | Mean immediate TV increase | Gaps <=2w | r/rate Spearman | Block skips/excess IAE Spearman |
|---|---:|---:|---:|---:|---:|---:|
| clean | 59.284 | 51.92% | 0.04072 | 91.84% | 0.6716 | 0.8149 |
| noisy | 64.773 | 52.88% | 0.03389 | 90.24% | 0.5510 | 0.8223 |

## Evidence-supported findings

Comparing each saved ordinary pre-skip estimate with its applied prediction isolates the instantaneous jump error relative to the empirical reference. It does not establish the long-run effect of deleting an event.
Short gaps imply extrapolations based on few observations since reset. Algebraically the unchanged extrapolation is a normalized exponentially weighted frequency over those observations. For m near 10-20 its effective averaging history is far shorter than ordinary SLWE effective size (1+lambda)/(1-lambda)=199. Frequent resets can replace a smooth estimate with a noisy local frequency.
Segment interiors exclude 100 samples from both ends. Adjacent-category repetition exceeds its empirical IID expectation by an average clean: 0.3260, noisy: 0.2328. Frequent interior triggers and repetition excess support an IID-model mismatch on full-rate sensor streams.
Alphabet-rate correlations are descriptive across 18 recordings from 7 subjects. r is confounded with device, recording and clustering. No causal dimensionality effect is established. The fixed maximum has no multiplicity or coordinate-variance adjustment, but r alone is not an explanation.
Block event count versus excess IAE correlations and post-update event/error correlations (per_sequence.csv) include jump effects, not just predictive information. They are not causal long-run estimates.

## Empirical reference changes

All 195 activity changes retained. Reference TV median 0.4223, range 0.0066-0.9591. Counts below descriptive cutoffs .05/.10/.25: 3/18/54. These cutoffs are not online criteria.

## Hypotheses and limits

The strongest supported explanation is short-window absolute triggering on temporally dependent within-activity observations, followed by noisy short-history extrapolation. Statistical normalization may reduce activation but does not automatically model gait periodicity, autocorrelation, annotation coarseness or within-activity changes. Outside-window events are not all false alarms; unchanged activity labels do not prove stationarity.
No estimator was instantiated or changed. Diagnosis used all 18 previous baseline recordings, including subjects reserved from new-trigger calibration. The later comparison is exploratory held-out evaluation, not untouched confirmation. A metadata-only subject split was saved before development.

Artifacts: diagnosis/*.csv, diagnosis/summary.json and figures/diagnosis_*.png/.pdf.
