# Frozen configuration

Frozen at 2026-10-09T11:56:56.660749+00:00 before new-trigger held-out evaluation.

Selected normalized configuration: `{'name': 'conditional_innovation_a0.0001', 'strategy': 'normalized_statistical', 'variant': 'conditional_innovation', 'alpha': 0.0001, 'probability_window': 200, 'pseudocount': 0.5, 'bernoulli_floor': 1e-06, 'absolute_variance_floor': 1e-30}`.
Development guardrails passed: False.

Shared estimator settings: `{'lambda': 0.99, 'theta': 0.025, 'w': 10, 'tolerance': 1e-10, 'transition_window': 100}`. The original skip operation hash is `24248c5eb12a5d05718eb7d6f10bb7e813b959759a7e679b5199604faea80564`.

Unknown probabilities use a lagged B=200 raw-observation count buffer with beta=.5 pseudocount per category. The two variance floors remain 1e-6 times the coefficient and 1e-30 absolute. Uniform initialization, original reference/counter/history resets and no selective forgetting are retained.

Development: person101, person102, person103; sequences HASC1001, HASC1002, HASC1003, HASC1004, HASC1005, HASC1006, HASC1007.
Evaluation: person104, person105, person106, person107; sequences HASC1008, HASC1009, HASC1010, HASC1011, HASC1012, HASC1013, HASC1014, HASC1015, HASC1016, HASC1017, HASC1018.

Previous baseline artifacts, clean/noisy categorical observations, cluster representations, empirical references and transition windows are reused unchanged. This preserves continuous accelerometer noise rather than injecting category flips on HASC. Full-sequence clean clustering is transductive. Held-out subjects were previously diagnosed under the old method; they are held out only from new-trigger calibration.

Held-out stage refuses a second execution once started. Source, selected config, environment, split and prior files are verified before and after. No candidate replacement is allowed after held-out observations.

Synthetic regression: {'seeds': [8000, 8001, 8002, 8003, 8004, 8005, 8006, 8007, 8008, 8009, 8010, 8011, 8012, 8013, 8014, 8015, 8016, 8017, 8018, 8019, 8020, 8021, 8022, 8023, 8024, 8025, 8026, 8027, 8028, 8029], 'r': [3, 4, 8, 16], 'durations': [300, 300, 300], 'noise_rate': 0.2, 'tail_mass_higher_r': 0.1}. The r=3 clean case exactly retains original probabilities; for r>3 the leading probabilities receive 90% mass and remaining categories share 10%. Every method receives the same generated sequence and regime timing. These are fresh seeds, not the previous 2000-2029 evaluation seeds.
