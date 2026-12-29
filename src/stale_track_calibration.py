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


def dynamic_gate(vehicle_change, forecast_disagreement):
    """Product of normalized cues. The second cue can reach two."""
    return np.clip(vehicle_change, 0., 1.) * np.clip(forecast_disagreement, 0., 2.)


def dynamic_margin(base_scale, fitted_margin, forecast_error, pedestrian_speed_mps,
                   gate=0., config=FrozenConfig()):
    """Apply the pedestrian floors. fitted_margin includes the frozen 0.10 reserve."""
    scale, fitted, error, speed, g = np.broadcast_arrays(*[
        np.asarray(x, dtype=float) for x in
        (base_scale, fitted_margin, forecast_error, pedestrian_speed_mps, gate)
    ])
    if (scale < 0).any() or (error < 0).any() or (speed < 0).any():
        raise ValueError("scale, error and pedestrian speed must be nonnegative")
    floor = np.where(speed < .1, config.stationary_floor, config.moving_floor) * error
    fast = config.speed_floor_scale * scale + config.speed_floor_offset_m
    floor = np.where(speed >= config.speed_floor_threshold_mps, np.maximum(floor, fast), floor)
    return np.maximum(floor, scale * np.maximum(1., fitted + config.vehicle_change_gain * g))


def warning_cost(predicted_distance, margin, forecast_gap=0.):
    """forecast_gap is the time-weighted distance minus the active forecast."""
    return np.asarray(predicted_distance) + np.asarray(margin) + .1 * np.maximum(forecast_gap, 0.)


SOURCE_AGES = np.array([1, 2, 3, 5, 6, 7])
SILENT = 99


def _speed(track, length):
    return (track[:, -1] - track[:, -1 - length]) / length


def _norm(z):
    return np.linalg.norm(z, axis=-1)


def _unit(z):
    return np.clip(z, 0., 1.)


def score_query(pedestrian, vehicle, age, network_distance, scale, pedestrian_scale,
                *, variant="fusion11", config=FrozenConfig()):
    """Return one minimum cost per window for a single source age.

    Coordinates are in metres, with shape (N,16,2). The two tracks end at
    the last pedestrian update and at the vehicle query respectively.
    Forecast distances, joint scales and pedestrian projections have shape
    (N,10-age). An ineligible query receives infinite cost. No labels enter.
    """
    if not isinstance(age, (int, np.integer)) or age not in SOURCE_AGES:
        raise ValueError("invalid source age")
    if variant not in ("uniform", "dynamic", "fusion11"):
        raise ValueError("unknown variant")
    p, v, D, S, ep = [np.asarray(x, dtype=float) for x in
                      (pedestrian, vehicle, network_distance, scale, pedestrian_scale)]
    if p.ndim != 3 or p.shape[1:] != (16, 2) or p.shape != v.shape:
        raise ValueError("expected two (N,16,2) histories")
    if any(t.shape != (len(p), 10-age) for t in (D, S, ep)):
        raise ValueError("expected three (N,10-age) arrays")
    if not all(np.isfinite(x).all() for x in (p, v, D, S, ep)):
        raise ValueError("non-finite input")
    if np.any(S <= 0) or np.any(D < 0) or np.any(ep < 0):
        raise ValueError("expected positive scales and nonnegative distances and projections")
    j = np.arange(1, 11-age)[None, :]
    l = age + j
    u3, u5, u10 = [_speed(p, i) for i in (3, 5, 10)]
    v2, v3, v5, v10 = [_speed(v, i) for i in (2, 3, 5, 10)]
    w = (u3 + u5 + u10) / 3
    ps = _norm(w)[:, None]
    vs = _norm((v3 + v5 + v10) / 3)[:, None]
    delta = p[:, -1] - v[:, -1]
    rel = delta[:, None] + l[..., None] * w[:, None]
    b1 = _norm(rel - j[..., None] * (.6 * v3 + .4 * v5)[:, None])
    b2 = _norm(rel - j[..., None] * _speed(v, age)[:, None])
    B = .5 * (b1 + b2)
    cv = _norm(delta[:, None] + l[..., None] * u5[:, None] - j[..., None] * v5[:, None])
    active = (_norm(v[:, -1-age] - v[:, -6-age]) * 9.99 / 5 >= .5)
    active &= (_norm(delta) < 4.5) | (cv.min(axis=1) <= 4.5)
    if variant == "uniform":
        return np.where(active, warning_cost(D, 2*S, B-D).min(1), np.inf)

    drift = l * _norm(u3-u10)[:, None]
    error = drift + j * _norm(v3-v10)[:, None]
    past = _norm(p[:, -6] - v[:, -6-age]) - _norm(p[:, -1] - v[:, -1-age])
    bend = _norm(v3 - (v[:, -4]-v[:, -7])/3)
    multiplier = (
        .25
        + .26154169023487017 * _unit(bend[:, None] / .05)
        + .22773841032987335 * _unit(drift / (3*S))
        + .1 * (1 - _unit(past[:, None] / (5*(ps+vs+.001))))
        + .5006447779668282 * (j/9)
        + .9025458338757242 * _unit(vs/.9)
        + .43542111283381935 * _unit(ep/S)
        + .32647409680741646 * _unit(np.abs(b1-b2)/(2*S))
        + .10
    )
    g = 0.
    if variant == "fusion11":
        accel = np.diff(np.diff(v, axis=1)[:, :-2], axis=1)
        noise = np.median(_norm(accel), axis=1) + .006
        g = dynamic_gate((_norm(v2-v3)/noise/3)[:, None], _norm(v3-v5)[:, None]/(S+.03))
        D = fuse_prediction(D, cv, config)
    M = dynamic_margin(S, multiplier, error, ps*9.99, g, config)
    return np.where(active, warning_cost(D, M, B-D).min(1), np.inf)


def first_warning_tick(costs, config=FrozenConfig(), ticks: Iterable[int] = QUERY_TICKS):
    """One window. Reduce a (6,) cost vector after minimization over horizons."""
    values = np.asarray(costs, dtype=float)
    ticks = np.asarray(tuple(ticks))
    if values.ndim != 1 or values.shape != ticks.shape:
        raise ValueError("pass one cost vector or use combined_first_ticks for batches")
    active = np.flatnonzero(values < config.cutoff_m)
    return int(ticks[active[0]]) if active.size else None


def combined_first_ticks(costs, incumbent_ticks, *, entry_steps=None, config=FrozenConfig()):
    """Combine supplementary and incumbent requests independently across N windows.

    The optional entry steps are for offline scoring only. Use 11 for no entry.
    This function expects non-centered costs in metres, and 99 for silence.
    """
    values = np.asarray(costs, dtype=float)
    incumbent = np.asarray(incumbent_ticks)
    if incumbent.ndim != 1 or values.shape != (incumbent.size, 6):
        raise ValueError("expected costs (N,6) and incumbent ticks (N,)")
    if not np.isin(incumbent, np.r_[QUERY_TICKS, SILENT]).all():
        raise ValueError("invalid incumbent tick")
    if np.any(np.isnan(values) | np.isneginf(values)):
        raise ValueError("use positive infinity for an ineligible query")
    requests = (values < config.cutoff_m) | (incumbent[:, None] == QUERY_TICKS)
    if entry_steps is not None:
        entry = np.asarray(entry_steps)
        if entry.shape != incumbent.shape or not np.isin(entry, np.arange(1, 12)).all():
            raise ValueError("expected one offline entry step from 1 to 11 per row")
        requests &= SOURCE_AGES < entry[:, None]
    return np.where(requests, QUERY_TICKS, SILENT).min(axis=1)


def summarize(incumbent, combined, entry_steps, moving):
    """Report first requests. All entries form the denominator of hits and half."""
    old, new, step, moving = map(np.asarray, (incumbent, combined, entry_steps, moving))
    if old.ndim != 1 or not (old.shape == new.shape == step.shape == moving.shape):
        raise ValueError("expected equal length vectors")
    ticks = np.r_[QUERY_TICKS, SILENT]
    if not np.isin(step, np.arange(1,12)).all() or not np.isin([old,new], ticks).all():
        raise ValueError("invalid tick or entry step")
    deadline = np.ceil(2.4*step)
    if (new > old).any() or ((old < SILENT) & (old >= deadline)).any():
        raise ValueError("expected pre-entry incumbent and monotonically combined first ticks")
    pos = step < 11
    shared = pos & moving.astype(bool) & (old < SILENT)
    hit = pos & (new < SILENT)
    if (hit & (new >= deadline)).any():
        raise ValueError("score first ticks strictly before entry")
    def count(z):
        return int(np.count_nonzero(z))
    return dict(entries=count(pos), early=count(shared & (new < old)),
                recovered=count(hit & (old == SILENT)), hits=count(hit),
                half=count(hit & (deadline - new >= 12)),
                added=count(~pos & (old == SILENT) & (new < SILENT)),
                shifted=count(~pos & (old < SILENT) & (new < old)),
                changed=count(~pos & (new != old)))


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
