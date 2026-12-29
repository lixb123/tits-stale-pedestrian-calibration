# First-Alert-Constrained Stale-Track Calibration

This repository contains the public reference implementation and frozen protocol
for the paper **Safety--Performance Frontiers for First-Alert-Constrained Calibration
of Stale Pedestrian Tracks** submitted to IEEE Transactions on Intelligent
Transportation Systems.

Version 0.2.0 implements the Uniform, Dynamic and Fusion11 decision rules.
See [the changes](CHANGELOG.md) before upgrading. The floor selector uses
pedestrian speed and the fusion gate multiplies two clipped factors.

## Scope

The public code starts with two position histories and forecast outputs.
It computes the eligibility screen, motion features, gated distance,
margin, first requests and evaluation counts. Supply the network forecasts,
projected scales, incumbent ticks and source data separately. This repository
excludes trained network weights, source datasets, replay manifests, manuscript
files and window-level results. See [the protocol](protocol11.md).

## Source-data links

The manuscript draws on public trajectory and autonomous-driving sources. The
links below point to the official or publisher-maintained landing pages used to
locate the source data. They are provided for provenance and access instructions,
not as a redistribution of the data.

- Argoverse 2 motion forecasting: <https://www.argoverse.org/av2>
- FLUID: <https://doi.org/10.6084/m9.figshare.29974954.v1>
- VDC Trajectory Dataset: <https://github.com/KAIST-VDCLab/VDC-Trajectory-Dataset>
- Stanford Drone Dataset: <https://cvgl.stanford.edu/projects/uav_data/>
- SinD: <https://github.com/SOTIF-AVLab/SinD>
- OpenDD: <https://l3pilot.eu/data/opendd.html>
- KITTI tracking benchmark: <https://www.cvlibs.net/datasets/kitti/eval_tracking.php>
- LADDMS Stage-1 SMART Grant data: <https://doi.org/10.5281/zenodo.16415608>
- nuScenes: <https://www.nuscenes.org/>
- PoDIUM-Dataset-UC2-2025: <https://doi.org/10.5281/zenodo.17986728>

Access, registration, and license conditions remain those of each source. The
paper's held-out manifests and private replay archive are not included here.

## Quick start

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell
# .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python smoke_test.py
python -m unittest discover -s tests -v
```

The smoke test prints the six query ticks, the fused prediction, the dynamic
margin, and the first warning tick. It also checks that the control comparison
preserves the incumbent first-alert time.

## Public reference components

- `src/stale_track_calibration.py` implements the fixed-clock calibration,
  predictor fusion, dynamic error margin, warning cost, and control audit.
- `frozen_parameters.json` records the public parameter values used by the
  reference implementation.
- `protocol11.md` records the frozen replay protocol and acceptance conditions.
- `smoke_test.py` runs a dataset-free numerical check.

## API overview

Call `score_query` separately at each source age with the matching histories
and forecast outputs. Stack the returned costs in chronological order along
axis 1, then pass this (N,6) matrix and the incumbent ticks to
`combined_first_ticks`. Use `entry_steps` only for offline scoring. The
`summarize` function counts recovered entries among all hits. See
[the numerical tests](tests/test_reference.py) for small synthetic examples.

## License

The source code is released under the MIT License. Source datasets remain under
their original licenses.
