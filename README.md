# First-Alert-Constrained Stale-Track Calibration

This repository contains the public reference implementation and frozen protocol
for the paper **Safety--Performance Frontiers for First-Alert-Constrained Calibration
of Stale Pedestrian Tracks** submitted to IEEE Transactions on Intelligent
Transportation Systems.

The code exposes the fixed six-query clock, the frozen 0.85/0.15 predictor blend,
the vehicle-change and forecast-disagreement margin gate, and the first-alert
control check. It includes a small synthetic smoke test that runs without any
research dataset.

## Scope and data policy

This repository does not redistribute Argoverse 2, KITTI, nuScenes, FLUID, VDC,
SDD, openDD, PoDIUM, or any other source data. It also does not contain private
track identifiers, raw trajectory files, or unpublished evaluation outputs. The
paper reports the dataset versions, splits, hashes, and replay protocol. Users
must obtain public datasets from their official sources and follow their licenses.

The repository is a compact reference implementation and protocol companion. The
full internal replay workspace used for the manuscript is not published as a data
archive.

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

## Relation to the manuscript

The public implementation is linked from the manuscript for reproducibility. It
is intended to make the decision rule and safety constraint inspectable. It does
not claim to replace the licensed source datasets or to reproduce the complete
held-out tables without downloading those datasets and reconstructing the
manifest described in the paper.

## License

The source code is released under the MIT License. Source datasets remain under
their original licenses.
