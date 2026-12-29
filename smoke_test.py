"""Dataset-free check for the public reference implementation."""

from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).parent / "src"))
from stale_track_calibration import (  # noqa: E402
    FrozenConfig,
    controls_unchanged,
    dynamic_gate,
    dynamic_margin,
    first_warning_tick,
    fixed_query_ticks,
    fuse_prediction,
    warning_cost,
)


cfg = FrozenConfig()
assert np.array_equal(fixed_query_ticks(), np.array([3, 6, 9, 12, 15, 18]))
assert np.isclose(fuse_prediction(2.0, 3.0, cfg), 2.15)
gate = dynamic_gate(np.array([0.2]), np.array([0.6]))
margin = dynamic_margin(
    base_scale=np.array([0.40]),
    fitted_margin=np.array([0.25]),
    forecast_error=np.array([0.80]),
    pedestrian_speed_mps=np.array([1.0]),
    gate=gate,
    config=cfg,
)
costs = warning_cost(
    np.array([3.20, 3.05, 2.50, 2.80, 2.90, 3.00]),
    margin[0],
)
assert first_warning_tick(costs, cfg) == 9
assert controls_unchanged(
    np.array([3, 9, 99]), np.array([3, 9, 99]), np.array([True, True, False])
)
assert np.isclose(gate[0], .12)
print("smoke test passed")
print("query_ticks:", fixed_query_ticks().tolist())
print("fused_distance:", float(fuse_prediction(2.0, 3.0, cfg)))
print("gate:", gate.tolist())
print("margin:", margin.tolist())
print("first_warning_tick:", first_warning_tick(costs, cfg))
