
# Step 4 — Autoware System Teardown

## 1. Basics — Autoware

- Developer: Autoware Foundation and open-source contributors.
- Purpose: Open-source, full-stack autonomous-driving development framework.
- SAE level: No fixed level; depends on the implemented vehicle's capabilities, ODD, and human responsibilities.
- Full-stack software is not necessarily end-to-end neural-network learning.

Source: https://github.com/autowarefoundation/autoware

## 2. Hardware — AutoSDV 360° LiDAR Variant

- Reference platform: NEWSLab, National Taiwan University; 1/10-scale research vehicle.
- Computer: NVIDIA Jetson AGX Orin 64GB.
- LiDAR: 1 × Velodyne VLP-32C.
- Camera: 1 × ZED X Mini stereo unit (two imaging sensors).
- Navigation sensors: Configuration-dependent IMU and GNSS; the `vlp32c_zed` suite documents the ZED IMU and u-blox ZED-F9R.
- Computing consideration: Real-time sensor processing and driving decisions require sufficient computational capacity and low latency.
- Sensor complementarity: LiDAR supplies 3D geometric measurements; cameras supply visual information including color and texture.
- Radar: Not verified for this variant.

The cited AutoSDV overview does not establish the specific ZED IMU and ZED-F9R suite detail above; that configuration detail still requires verification against the suite documentation.

Source: https://docs.autoware.org/2.0.0/reference-design/get-started/AutoSDV/

## 3. Autonomous-Driving Architecture

- Sense: Sensor measurements and driver processing.
- Perceive: Environmental understanding and object detection.
- Localization: Vehicle pose and motion estimation.
- Map: Reference information for localization and planning.
- Plan: Driving decisions and desired trajectories.
- Act: Control commands, vehicle interface, and physical actuation.
- Feedback: New measurements update subsequent decisions.

![Autoware architecture with AutoSDV](assets/autoware-autosdv-architecture.png)

*Figure 1. Autoware's modular architecture and the AutoSDV research platform.*

Source: https://docs.autoware.org/main/design/autoware-architecture-v1/

## 4. Design Style

- Predominantly modular architecture.
- Architecture 2.0 introduces learned trajectory generation alongside conventional planning.
- Generator–selector: Proposed selection among candidate trajectories from different generators.
- Important qualification: Full multi-generator selection was not active by default in Autoware 2.0.0.
- AutoSDV's documented software configuration must not be assumed to include these newer capabilities.

Source: https://docs.autoware.org/main/design/autoware-architecture-v2/

## 5. Operational Design Domain

- Intended use: Outdoor autonomous-navigation research.
- Evidence: Documented outdoor, daytime, and nighttime operation.
- Not established: Complete geographic and road restrictions, maximum autonomous speed, severe-weather capability, or formal SAE classification.
- Demonstrated navigation does not establish unrestricted Level 4 or Level 5 capability.

Source: https://newslabntu.github.io/AutoSDV-book/0.1/

## 6. Source-Code Modules

- `autoware_ndt_scan_matcher` — LiDAR scan matching against map data for pose estimation. [Module documentation](https://autowarefoundation.github.io/autoware_core/main/localization/autoware_ndt_scan_matcher/).
- `autoware_ground_filter` — Ground versus non-ground separation in LiDAR point clouds. [Module documentation](https://autowarefoundation.github.io/autoware_core/main/perception/autoware_ground_filter/).
- `autoware_motion_velocity_planner` — Planned velocity adjustments based on driving constraints. [Module documentation](https://autowarefoundation.github.io/autoware_core/main/planning/motion_velocity_planner/autoware_motion_velocity_planner/).

Source: https://github.com/autowarefoundation/autoware_core

## 7. Engineering Judgment

- Strength: Modular components, defined interfaces, replaceability, extensibility.
- Weakness (engineering inference): Inter-module communication overhead, latency risks, integration complexity.
- Promising direction: Combining conventional and learned trajectory generators.
- Evidence limitation: Proposed architecture is not proof of improved real-world safety or performance.

Source: https://docs.autoware.org/main/design/

## References

- [Autoware Foundation, Autoware repository](https://github.com/autowarefoundation/autoware)
- [Autoware Foundation, AutoSDV reference design](https://docs.autoware.org/2.0.0/reference-design/get-started/AutoSDV/)
- [Autoware Foundation, Architecture 1.0](https://docs.autoware.org/main/design/autoware-architecture-v1/)
- [Autoware Foundation, Architecture 2.0](https://docs.autoware.org/main/design/autoware-architecture-v2/)
- [NEWSLab NTU, AutoSDV documentation](https://newslabntu.github.io/AutoSDV-book/0.1/)
- [Autoware Foundation, Autoware Core repository](https://github.com/autowarefoundation/autoware_core)
- [Autoware Foundation, architecture design documentation](https://docs.autoware.org/main/design/)

## AI Assistance

The existing project record identifies conceptual tutoring, source identification, and grammar review. In the final documentation pass, AI was asked to verify the cited Autoware architecture, hardware, and module sources; it identified direct module documentation and an unresolved sensor-suite detail.
