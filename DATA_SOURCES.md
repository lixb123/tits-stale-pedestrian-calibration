# Data-source provenance

This file records the public landing pages used to locate the source datasets
referenced by the manuscript. The repository provides links and protocol context
only. It does not redistribute raw trajectories, videos, maps, private track
identifiers, source manifests, or held-out replay outputs.

| Source | Public entry point | Role in the manuscript |
| --- | --- | --- |
| Argoverse 2 | <https://www.argoverse.org/av2> | Motion-forecasting development, primary held-out, and frozen validation scenes |
| FLUID | <https://doi.org/10.6084/m9.figshare.29974954.v1> | Signalized-intersection trajectory calibration and occlusion example |
| VDC Trajectory Dataset | <https://github.com/KAIST-VDCLab/VDC-Trajectory-Dataset> | Vehicle-trajectory calibration source |
| Stanford Drone Dataset | <https://cvgl.stanford.edu/projects/uav_data/> | Pedestrian and vehicle trajectory source with scene-scale processing |
| SinD | <https://github.com/SOTIF-AVLab/SinD> | Signalized-intersection trajectory source |
| OpenDD | <https://l3pilot.eu/data/opendd.html> | Roundabout trajectory source and site-held-out checks |
| KITTI | <https://www.cvlibs.net/datasets/kitti/eval_tracking.php> | Tracking and occlusion checks |
| LADDMS Stage-1 SMART Grant data | <https://doi.org/10.5281/zenodo.16415608> | Nashville lidar trajectory validation source |
| nuScenes | <https://www.nuscenes.org/> | Visibility-based occlusion analysis |
| PoDIUM-Dataset-UC2-2025 | <https://doi.org/10.5281/zenodo.17986728> | Connected-vehicle and roadside timing logs |

Users must obtain each dataset from its own landing page, satisfy any
registration or access requirements, and follow the dataset-specific license.
The reported held-out manifests and private replay archive remain outside this
public repository.
