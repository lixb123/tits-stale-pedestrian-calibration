"""Synthetic public checks, with no recordings or model checkpoints."""
from pathlib import Path
import sys
import unittest
import json
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import stale_track_calibration as ref


class DecisionTest(unittest.TestCase):
    def test_gate_product_and_caps(self):
        np.testing.assert_allclose(ref.dynamic_gate([.8, .6, 2, -.1], [.2, 3, 3, 2]),
                                   [.16, 1.2, 2, 0])

    def test_pedestrian_floors_and_endpoints(self):
        m = ref.dynamic_margin(.03, 1., .2, np.array([.05, .1, 1.99, 2., 5.]))
        np.testing.assert_allclose(m, [.04, .03, .03, .095, .095])
        self.assertLess(ref.warning_cost(2.92, m[0]), 2.98)
        self.assertGreater(ref.warning_cost(2.92, m[-1]), 2.98)

    def test_cost_equality_and_window_separation(self):
        grid = np.full((3, 6), 2.98)
        grid[0, 2] = 2.9
        grid[1, 4] = 2.2
        self.assertIsNone(ref.first_warning_tick(grid[2]))
        with self.assertRaises(ValueError):
            ref.first_warning_tick(grid)
        np.testing.assert_array_equal(ref.combined_first_ticks(grid, [99, 6, 99]), [9, 6, 99])
        np.testing.assert_array_equal(ref.combined_first_ticks(grid, [99, 99, 99],
                                      entry_steps=[3, 7, 11]), [99, 15, 99])

    def test_recovered_entries_and_control_times(self):
        old = np.array([6, 99, 99, 18, 99])
        cur = np.array([3, 3, 6, 12, 99])
        result = ref.summarize(old, cur, [8, 2, 11, 11, 4], [True]*5)
        self.assertEqual(result, dict(entries=3, early=1, recovered=1, hits=2,
                                     half=1, added=1, shifted=1, changed=2))
        self.assertFalse(ref.controls_unchanged(old, cur, [0, 0, 1, 1, 0]))

    def test_query_uses_pedestrian_speed_and_vehicle_gate(self):
        p = np.zeros((2, 16, 2))
        v = p.copy()
        v[0, :, 0] = .5 * np.arange(-15, 1)
        D = np.full((2, 9), 2.92)
        S = np.full_like(D, .03)
        E = .0 * S
        # The car is moving, the pedestrian is stationary. A vehicle-speed
        # floor would give a different result even on constant motion.
        y = ref.score_query(p, v, 1, D, S, E, variant="dynamic")
        m = .25 + .10 * (1 - .5/.501) + .5006447779668282/9 + .9025458338757242*.5/.9 + .10
        self.assertAlmostEqual(y[0], 2.92+max(1, m)*.03)
        self.assertTrue(np.isinf(y[1]))
        mixed = ref.score_query(p, v, 1, D, S, E)
        self.assertAlmostEqual(mixed[0], .85*2.92+.15*.5+max(1, m)*.03)

    def test_scope_and_metadata(self):
        params = json.loads((ROOT / "frozen_parameters.json").read_text())
        self.assertEqual(params["query_ticks"], ref.fixed_query_ticks().tolist())
        self.assertEqual(params["source_ages"], ref.SOURCE_AGES.tolist())
        self.assertEqual(params["speed_source"], "pedestrian")
        self.assertEqual(params["cutoff_m"], ref.FrozenConfig().cutoff_m)
        with self.assertRaises(ValueError):
            ref.combined_first_ticks(np.full((1, 6), np.nan), [99])


if __name__ == "__main__":
    unittest.main()
