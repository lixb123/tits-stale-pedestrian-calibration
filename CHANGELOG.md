# Changes

## 0.2.0

- Correct the floor selector to use pedestrian speed. Replace the former
  vehicle_speed_mps keyword with pedestrian_speed_mps. Check positional inputs too.
- Multiply the two clipped gate factors and retain the upper limit of two
  on the second factor. Version 0.1.0 used a clipped maximum.
- Add score_query for Uniform, Dynamic and Fusion11, including the range and
  speed screen, fitted coefficients and horizon minimum.
- Keep independent windows separate. Use first_warning_tick for a single
  vector and combined_first_ticks for an array of shape (N,6).
- Add a summary that includes recovered entries in hits. Keep advances,
  newly alerted controls and shifted requests separate.
- Add dataset-free tests of boundary cases, eligibility and window isolation.

These corrections concern the public decision reference and its documentation.
The fitted motion weights and the replay clock are unchanged.

## 0.1.0

Initial public reference and data-source links.
