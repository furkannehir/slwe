"""Detector definitions, parameter validation, and adapters to existing models."""

from dataclasses import dataclass, field
from itertools import product
from math import expm1, isfinite, log, prod
from numbers import Integral, Real

import numpy as np

from slwe import run_skipping, slwe

ESTIMATORS = {"slwe": "Conventional SLWE", "full": "SLWE with full skipping",
              "partial": "SLWE with partial skipping"}
TOLERANCE = 1e-10


@dataclass(frozen=True)
class Parameter:
    key: str
    label: str
    default: float
    valid: str
    explanation: str
    minimum: float
    maximum: float | None = None
    integer: bool = False
    open_range: bool = False
    inclusive_maximum: bool = False

    def parse(self, raw):
        try:
            if isinstance(raw, bool):
                raise ValueError
            if self.integer and not isinstance(raw, (str, Integral)):
                raise ValueError
            value = int(raw) if self.integer else float(raw)
            if not isfinite(value):
                raise ValueError
            if self.open_range:
                above = self.maximum is not None and (
                    value > self.maximum if self.inclusive_maximum else value >= self.maximum
                )
                if value <= self.minimum or above:
                    raise ValueError
            elif value < self.minimum or (self.maximum is not None and value > self.maximum):
                raise ValueError
            return value
        except (TypeError, ValueError, OverflowError):
            raise ValueError(f"{self.label} requires {self.valid}. Received {raw!r}.") from None


RETENTION = Parameter(
    "retention", "Learning coefficient (λ)", .99, "a number strictly between 0 and 1",
    "Controls how much previous information the estimator retains. Values closer to 1 produce smoother but slower "
    "adaptation; smaller values respond faster to new observations. λ affects both the ordinary update and the "
    "skipping extrapolation.", 0, 1, open_range=True,
)
ALPHA = Parameter(
    "alpha", "Partial skipping strength (α)", .25, "a number from 0 to 1, inclusive",
    "Determines how much of the proposed extrapolation is applied. α=0 means no jump; α=1 means the full "
    "extrapolated jump. Intermediate values apply a fraction of the proposed change.", 0, 1,
)
WINDOW = Parameter(
    "w", "Detection window size (w)", 40, "an integer of at least 2 observations",
    "Number of recent estimates retained by the detector. It compares the newest and oldest, spanning w−1 updates. "
    "Larger windows observe change over a longer interval and take longer to refill after a reset.", 2, integer=True,
)
THRESHOLD = Parameter(
    "theta", "Detection threshold (θ)", .10, "a dimensionless number greater than 0 and at most 1",
    "Minimum value of the detector statistic Cₜ required to trigger a skip. Increasing θ generally makes detection "
    "more selective; decreasing it allows more frequent triggers.", 0, 1, open_range=True, inclusive_maximum=True,
)
H_WINDOW = Parameter(
    "H_window", "Observation window per block (h)", 20, "a positive integer in observations",
    "Each of two adjacent blocks contains h categorical observations. Increasing h smooths their frequencies "
    "and requires more observations before the gate is available.", 1, integer=True,
)
TAU = Parameter(
    "tau", "Hellinger threshold (τ)", .10, "a dimensionless number from 0 to 1, inclusive",
    "Minimum Hellinger distance required to authorize a candidate. Higher values require stronger evidence "
    "from the observed symbols; lower values authorize more candidates.", 0, 1,
)
C_EXPLANATION = ("Detector statistic (Cₜ) · Largest absolute change in any estimated category probability between "
                 "the oldest and newest estimates in the current detection window. Available when the window is full.")
M_EXPLANATION = ("Skipping-reference age (m) · Number of observations since the reference estimate used for "
                 "extrapolation. A larger m generally reduces the remaining extrapolation multiplier when λ is fixed. "
                 "The estimator tracks m independently of the configured history window w.")


def original(config, observations, k):
    p = config.parameters
    return run_skipping(observations, k, config.retention, p["w"], p["theta"], alpha=config.strength)


def gated(config, observations, k):
    p = config.parameters
    return run_skipping(observations, k, config.retention, p["w"], p["theta"], alpha=config.strength,
                        gate=(p["H_window"], p["tau"]))


@dataclass(frozen=True)
class Statistic:
    key: str
    label: str
    threshold_key: str
    threshold_symbol: str
    candidates_only: bool = False


ORIGINAL_STATISTICS = (Statistic("C_t", "Cₜ", "theta", "θ"),)
GATED_STATISTICS = (*ORIGINAL_STATISTICS, Statistic("H", "H", "tau", "τ", candidates_only=True))


@dataclass(frozen=True)
class Detector:
    name: str
    description: str
    parameters: tuple
    equation: str
    reset: str
    factory: object
    statistics: tuple = ORIGINAL_STATISTICS
    gate: bool = False

    def validate_length(self, values, n):
        if values["w"] > n:
            raise ValueError(f"Detection window w={values['w']} exceeds the shortest selected sequence ({n:,} observations).")
        if self.gate and 2 * values["H_window"] > n:
            raise ValueError(f"Two Hellinger blocks require {2 * values['H_window']:,} observations. Shortest sequence has {n:,}.")

    def reachable(self, retention, values):
        return -expm1((values["w"] - 1) * log(retention))

    def capture(self, run, n):
        """Detector statistics as observation-indexed series."""
        series = {"C_t": np.asarray(run.statistic, dtype=float)}
        if self.gate:
            h = np.full(n, np.nan)
            for e in run.events:
                if e.H is not None:
                    h[e.t] = e.H
            series["H"] = h
        return series


ORIGINAL_EQUATION = r"C_t=\max_j|p^-_{t,j}-p^-_{t-w+1,j}|"
REGISTRY = {
    "original": Detector(
        "Original SLWE detector", "Proposes a skip from the largest change in the ordinary category probabilities.",
        (WINDOW, THRESHOLD), ORIGINAL_EQUATION,
        "A full history and Cₜ ≥ θ trigger extrapolation. The history clears and the applied estimate becomes the next reference.",
        original,
    ),
    "hellinger_gate": Detector(
        "Original detector with Hellinger gate",
        "Adds the existing observation-count gate. It authorizes original detector candidates only after comparing "
        "two adjacent categorical blocks.",
        (WINDOW, THRESHOLD, H_WINDOW, TAU),
        ORIGINAL_EQUATION + r",\qquad H=\sqrt{\tfrac12\sum_j(\sqrt{a_j}-\sqrt{b_j})^2}",
        "The gate checks distance H at original candidates. It requires two full blocks and H ≥ τ. "
        "Rejected candidates leave estimator history and reference intact. Authorized skips reset the ordinary "
        "history and reference. The observation blocks continue rolling.", gated, GATED_STATISTICS, gate=True,
    ),
}


@dataclass(frozen=True)
class Configuration:
    estimator: str = "partial"
    retention: float = .99
    alpha: float | None = .25
    detector: str | None = "original"
    parameters: dict = field(default_factory=lambda: {"w": 40, "theta": .10})

    @property
    def strength(self):
        return 1.0 if self.estimator == "full" else self.alpha

    def validate(self, n):
        if self.estimator not in ESTIMATORS:
            raise ValueError(f"Unsupported estimator {self.estimator!r}.")
        if isinstance(n, bool) or not isinstance(n, Integral) or n < 1:
            raise ValueError("Select a nonempty input sequence.")
        if not isinstance(self.retention, Real):
            raise ValueError("Learning coefficient (λ) must be numeric.")
        RETENTION.parse(self.retention)
        if self.estimator == "slwe":
            if self.detector is not None or self.alpha is not None or self.parameters:
                raise ValueError("Conventional SLWE takes only the learning coefficient.")
            return
        if self.estimator == "partial":
            if not isinstance(self.alpha, Real):
                raise ValueError("Partial skipping strength (α) must be numeric.")
            ALPHA.parse(self.alpha)
        elif self.alpha is not None:
            raise ValueError("Full skipping uses a fixed strength of 1.")
        detector = REGISTRY.get(self.detector)
        if detector is None:
            raise ValueError(f"Unsupported detector {self.detector!r}.")
        if set(self.parameters) != {p.key for p in detector.parameters}:
            raise ValueError("Detector parameters do not match the selected detector.")
        for p in detector.parameters:
            if not isinstance(self.parameters[p.key], Real):
                raise ValueError(f"{p.label} must be numeric.")
            p.parse(self.parameters[p.key])
        detector.validate_length(self.parameters, n)

    @property
    def unreachable(self):
        if self.detector is None:
            return False
        detector = REGISTRY[self.detector]
        bound = detector.reachable(self.retention, self.parameters)
        return bound is not None and self.parameters[detector.statistics[0].threshold_key] > bound

    def run(self, observations, k):
        """SkipRun for skipping estimators; (n, K) estimates for conventional SLWE."""
        if self.estimator == "slwe":
            return slwe(observations, k, self.retention)
        return REGISTRY[self.detector].factory(self, observations, k)


def grid(estimator, detector, values, sequence_count, limit):
    if limit < 1 or sequence_count < 1 or not values or any(not v for v in values.values()):
        raise ValueError("Sweep requires values, selected sequences and a positive execution limit.")
    count = prod(map(len, values.values()))
    if count * sequence_count > limit:
        raise ValueError(f"{count:,} configurations × {sequence_count:,} sequences exceed the {limit:,}-execution limit.")
    configs = []
    for combination in product(*values.values()):
        p = dict(zip(values, combination))
        retention, alpha = p.pop("retention"), p.pop("alpha", None)
        configs.append(Configuration(estimator, retention, alpha, detector, p))
    return configs
