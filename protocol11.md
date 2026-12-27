# V11 public replay protocol

The deployed decision is queried at ticks 3, 6, 9, 12, 15, and 18 after the
last pedestrian-track update. The reference predictor is the frozen blend

```text
p_mix = 0.85 p_network + 0.15 p_constant_velocity.
```

The dynamic reserve uses a nonnegative vehicle-change and forecast-disagreement
gate `g`:

```text
margin = max(base_scale * max(1, fitted_margin + 0.15 g), error_floor).
```

The stationary error floor is `0.20 * forecast_error`; the moving error floor is
`0.15 * forecast_error`. A high-speed floor is applied at vehicle speeds of at
least 2 m/s. A warning is issued when the calibrated cost is below the frozen
2.98 m cutoff.

For every nonentering control, the candidate first warning time must equal the
incumbent first warning time. Silent controls must remain silent, and existing
false warnings must not move earlier. These checks are performed at the fixed
six-query clock.

Raw trajectories and source-specific manifests are intentionally excluded from
this repository.
