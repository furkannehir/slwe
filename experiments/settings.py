"""Settings used for the paper's results, selected on development data by
experiments/baselines (the fair comparison; see results/selected.csv there).

    FA_SLWE        the method (with the learning-rate schedule)
    FA_SLWE_NO_SCHEDULE   the ablation without the schedule (selected in the same way)
    SLWE_LAMBDA    the SLWE baseline
HAPT and EEG use the HASC settings (no development data of their own).
"""

FA_SLWE = {
    "Synthetic": dict(lam=0.97, w=11, theta=0.1, lam_slow=0.995, catch_up=None),
    "HASC": dict(lam=0.99, w=69, theta=0.2, lam_slow=0.995, catch_up=None),
    "CWRU": dict(lam=0.995, w=69, theta=0.1, lam_slow=0.9999, catch_up=0.1),
}
FA_SLWE_NO_SCHEDULE = {
    "Synthetic": dict(lam=0.97, w=11, theta=0.1),
    "HASC": dict(lam=0.995, w=69, theta=0.1),
    "CWRU": dict(lam=0.998, w=173, theta=0.05),
}
SLWE_LAMBDA = {"Synthetic": 0.95, "HASC": 0.99, "CWRU": 0.995}
GROUP = {"Synthetic": "Synthetic", "HASC": "HASC", "HAPT": "HASC", "EEG": "HASC", "CWRU": "CWRU"}


def fa_slwe(dataset):
    return dict(FA_SLWE[GROUP[dataset]])


def slwe_lambda(dataset):
    return SLWE_LAMBDA[GROUP[dataset]]
