from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np


QUERY_TICKS = np.array([3, 6, 9, 12, 15, 18], dtype=int)


@dataclass(frozen=True)
class FrozenConfig:
    """Public values frozen before the independent replay batch."""

    cutoff_m: float = 2.98
    network_weight: float = 0.85
    constant_velocity_weight: float = 0.15
    vehicle_change_gain: float = 0.15
    stationary_floor: float = 0.20
    moving_floor: float = 0.15
    speed_floor_threshold_mps: float = 2.0
    speed_floor_scale: float = 2.5
    speed_floor_offset_m: float = 0.02


def fixed_query_ticks() -> np.ndarray:
    """Return the six query ticks used by the replay protocol."""

    return QUERY_TICKS.copy()


def fuse_prediction(
    network_distance: np.ndarray | float,
    constant_velocity_distance: np.ndarray | float,
    config: FrozenConfig = FrozenConfig(),
) -> np.ndarray:
    """Fuse the two predicted separations with the frozen 0.85/0.15 weights."""

    network = np.asarray(network_distance, dtype=float)
    constant_velocity = np.asarray(constant_velocity_distance, dtype=float)
    return config.network_weight * network + config.constant_velocity_weight * constant_velocity


def dynamic_gate(
    vehicle_change: np.ndarray | float,
    forecast_disagreement: np.ndarray | float,
) -> np.ndarray:
    """Combine normalized vehicle change and predictor disagreement into ``g``.

    Inputs are expected to be nonnegative and normalized to the unit interval by
    the caller. The public implementation uses their conservative maximum.
    """

    change = np.asarray(vehicle_change, dtype=float)
    disagreement = np.asarray(forecast_disagreement, dtype=float)
    return np.clip(np.maximum(change, disagreement), 0.0, 1.0)


def dynamic_margin(
    base_scale: np.ndarray | float,
    fitted_margin: np.ndarray | float,
    forecast_error: np.ndarray | float,
    vehicle_speed_mps: np.ndarray | float,
    gate: np.ndarray | float,
    config: FrozenConfig = FrozenConfig(),
) -> np.ndarray:
    """Compute the motion-dependent reserve in metres."""

    scale = np.asarray(base_scale, dtype=float)
    fitted = np.asarray(fitted_margin, dtype=float)
    error = np.asarray(forecast_error, dtype=float)
    speed = np.asarray(vehicle_speed_mps, dtype=float)
    g = np.asarray(gate, dtype=float)

    floor_coeff = np.where(speed < 0.1, config.stationary_floor, config.moving_floor)
    floor = floor_coeff * error
    high_speed_floor = np.where(
        speed >= config.speed_floor_threshold_mps,
        config.speed_floor_scale * scale + config.speed_floor_offset_m,
        0.0,
    )
    learned = scale * np.maximum(1.0, fitted + config.vehicle_change_gain * g)
    return np.maximum.reduce((learned, floor, high_speed_floor))


def warning_cost(
    predicted_distance: np.ndarray | float,
    margin: np.ndarray | float,
    forecast_gap: np.ndarray | float = 0.0,
) -> np.ndarray:
    """Return the calibrated warning cost."""

    return (
        np.asarray(predicted_distance, dtype=float)
        + np.asarray(margin, dtype=float)
        + 0.1 * np.maximum(np.asarray(forecast_gap, dtype=float), 0.0)
    )


def first_warning_tick(
    costs: np.ndarray,
    config: FrozenConfig = FrozenConfig(),
    ticks: Iterable[int] = QUERY_TICKS,
) -> int | None:
    """Return the first fixed-clock tick whose cost is below the cutoff."""

    values = np.asarray(costs, dtype=float)
    query_ticks = np.asarray(tuple(ticks), dtype=int)
    if values.shape[-1] != query_ticks.size:
        raise ValueError("costs must have one value per fixed query tick")
    eligible = np.any(values < config.cutoff_m, axis=tuple(range(values.ndim - 1)))
    if not np.any(eligible):
        return None
    return int(query_ticks[np.flatnonzero(eligible)[0]])


def controls_unchanged(
    incumbent_first_ticks: np.ndarray,
    candidate_first_ticks: np.ndarray,
    control_mask: np.ndarray,
) -> bool:
    """Check the first-alert-time constraint on selected controls."""

    incumbent = np.asarray(incumbent_first_ticks)
    candidate = np.asarray(candidate_first_ticks)
    mask = np.asarray(control_mask, dtype=bool)
    if incumbent.shape != candidate.shape or incumbent.shape != mask.shape:
        raise ValueError("all control arrays must have the same shape")
    return bool(np.array_equal(incumbent[mask], candidate[mask]))
