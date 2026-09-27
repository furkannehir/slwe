"""
Integral-Based Comparison Metrics for SLWE vs. SLWE with Skipping
=================================================================
Provides numerical integration metrics (IAE, ISE, Transition IAE) to
quantify the area between estimated probability curves and ground-truth
curves.  All integrals use the trapezoidal rule with unit step size.
"""

import numpy as np


def compute_iae(estimated: np.ndarray, true_probs: np.ndarray) -> float:
    """Integrated Absolute Error over the full time range.

    IAE = ∫₀ᵀ |p̂(t) − p_true(t)| dt

    Parameters
    ----------
    estimated : np.ndarray
        Estimated probability at each time step.
    true_probs : np.ndarray
        Ground-truth probability at each time step.

    Returns
    -------
    float
        The integrated absolute error (area between curves).
    """
    abs_error = np.abs(np.asarray(estimated) - np.asarray(true_probs))
    return float(np.trapezoid(abs_error, dx=1.0))


def compute_ise(estimated: np.ndarray, true_probs: np.ndarray) -> float:
    """Integrated Squared Error over the full time range.

    ISE = ∫₀ᵀ (p̂(t) − p_true(t))² dt

    Penalises large deviations more heavily than IAE.

    Parameters
    ----------
    estimated : np.ndarray
        Estimated probability at each time step.
    true_probs : np.ndarray
        Ground-truth probability at each time step.

    Returns
    -------
    float
        The integrated squared error.
    """
    sq_error = (np.asarray(estimated) - np.asarray(true_probs)) ** 2
    return float(np.trapezoid(sq_error, dx=1.0))


def compute_transition_iae(
    estimated: np.ndarray,
    true_probs: np.ndarray,
    shift_points: np.ndarray,
    window: int = 150,
) -> float:
    """Sum of IAE in a window after each regime-change point.

    TIAE = Σᵢ ∫_{tᵢ}^{tᵢ+W} |p̂(t) − p_true(t)| dt

    Parameters
    ----------
    estimated : np.ndarray
        Estimated probability at each time step.
    true_probs : np.ndarray
        Ground-truth probability at each time step.
    shift_points : np.ndarray
        Indices where the ground-truth probability changes.
    window : int
        Number of steps after each shift point to integrate over.

    Returns
    -------
    float
        Total transition IAE summed across all shift points.
    """
    estimated = np.asarray(estimated)
    true_probs = np.asarray(true_probs)
    total = 0.0
    for sp in shift_points:
        end = min(int(sp) + window, len(estimated))
        if end - int(sp) < 2:
            continue
        segment_error = np.abs(estimated[int(sp):end] - true_probs[int(sp):end])
        total += float(np.trapezoid(segment_error, dx=1.0))
    return total


def compute_cumulative_iae(
    estimated: np.ndarray, true_probs: np.ndarray
) -> np.ndarray:
    """Running integral of absolute error: cumulative_iae[t] = ∫₀ᵗ |error| dτ.

    Uses the cumulative trapezoidal rule so the result is a smooth curve
    that can be plotted over time.

    Parameters
    ----------
    estimated : np.ndarray
        Estimated probability at each time step.
    true_probs : np.ndarray
        Ground-truth probability at each time step.

    Returns
    -------
    np.ndarray
        Array of same length as *estimated* containing the running integral.
    """
    abs_error = np.abs(np.asarray(estimated) - np.asarray(true_probs))
    # cumulative_trapezoid returns len(y)-1 elements; prepend 0 for alignment
    cumulative = np.concatenate(
        [[0.0], np.cumsum((abs_error[:-1] + abs_error[1:]) / 2.0)]
    )
    return cumulative


def improvement_ratio(metric_std: float, metric_skip: float) -> float:
    """Percentage improvement of skipping over standard.

    A positive value means skipping is better (lower error).

    Parameters
    ----------
    metric_std : float
        Metric value for standard SLWE.
    metric_skip : float
        Metric value for SLWE with skipping.

    Returns
    -------
    float
        Percentage improvement (0–100 scale).  Returns 0 if metric_std is 0.
    """
    if metric_std == 0:
        return 0.0
    return (metric_std - metric_skip) / metric_std * 100.0


def compute_all_metrics(
    h_std: np.ndarray,
    h_skip: np.ndarray,
    true_probs: np.ndarray,
    shift_points: np.ndarray | None = None,
    window: int = 150,
) -> dict:
    """Convenience wrapper returning all metrics for both estimators.

    Parameters
    ----------
    h_std : np.ndarray
        Standard SLWE estimates over time.
    h_skip : np.ndarray
        Skipping SLWE estimates over time.
    true_probs : np.ndarray
        Ground-truth probability at each time step.
    shift_points : np.ndarray or None
        Indices where the ground-truth probability changes.
        If None, shift points are auto-detected from true_probs.
    window : int
        Window size for transition IAE.

    Returns
    -------
    dict
        Keys: iae_std, iae_skip, ise_std, ise_skip, tiae_std, tiae_skip,
              iae_improvement, ise_improvement, tiae_improvement,
              cumulative_std, cumulative_skip
    """
    h_std = np.asarray(h_std)
    h_skip = np.asarray(h_skip)
    true_probs = np.asarray(true_probs)

    if shift_points is None:
        shift_points = np.where(np.diff(true_probs) != 0)[0] + 1

    iae_std = compute_iae(h_std, true_probs)
    iae_skip = compute_iae(h_skip, true_probs)
    ise_std = compute_ise(h_std, true_probs)
    ise_skip = compute_ise(h_skip, true_probs)
    tiae_std = compute_transition_iae(h_std, true_probs, shift_points, window)
    tiae_skip = compute_transition_iae(h_skip, true_probs, shift_points, window)

    cumulative_std = compute_cumulative_iae(h_std, true_probs)
    cumulative_skip = compute_cumulative_iae(h_skip, true_probs)

    return {
        "iae_std": iae_std,
        "iae_skip": iae_skip,
        "ise_std": ise_std,
        "ise_skip": ise_skip,
        "tiae_std": tiae_std,
        "tiae_skip": tiae_skip,
        "iae_improvement": improvement_ratio(iae_std, iae_skip),
        "ise_improvement": improvement_ratio(ise_std, ise_skip),
        "tiae_improvement": improvement_ratio(tiae_std, tiae_skip),
        "cumulative_std": cumulative_std,
        "cumulative_skip": cumulative_skip,
    }
