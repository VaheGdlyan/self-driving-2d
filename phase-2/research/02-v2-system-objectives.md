
# Phase II — System Objectives and Research Direction

## 1. Purpose

Phase II aims to evolve the completed V1 line-following simulator into a more capable, physically meaningful, and extensible autonomous-driving simulation platform.

The objective is not complexity for its own sake, but a deeper understanding of autonomous vehicle mechanisms through research, implementation, and experimental evaluation.

The [V1 System Assessment](01-v1-system-assessment.md) establishes the initial motivation for this development by identifying limitations in vehicle motion, sensing, control, safety, and experimental evaluation.

## 2. System-Level Objectives

Phase II will pursue five principal objectives:

1. **Greater behavioral realism:** Represent vehicle motion, environmental interactions, and autonomous responses using more meaningful engineering assumptions.
2. **More capable autonomy:** Investigate and develop mechanisms for vehicle control, environmental understanding, navigation, and safe decision-making.
3. **Modular and extensible design:** Establish a system in which major functional components can be developed, evaluated, and improved independently while remaining integrated.
4. **Measurable and reproducible performance:** Support controlled experiments, meaningful performance metrics, and comparisons with the preserved V1 baseline.
5. **Effective visualization:** Develop a visually coherent simulation environment that communicates vehicle behavior, autonomous decisions, and experimental results clearly.

## 3. Research Domains

Development will be organized around seven interconnected engineering domains:

| Domain | Research focus |
|---|---|
| Vehicle dynamics | Vehicle movement, steering, acceleration, braking, and physical constraints |
| Control | Translating desired vehicle behavior into motion commands |
| Perception and estimation | Environmental observations, vehicle state, and uncertainty |
| Planning and navigation | Path selection, trajectory generation, and obstacle-aware decisions |
| Safety | Hazard detection, operational constraints, and safe responses |
| Environment and visualization | Track design, surroundings, interactive scenarios, and technical visualization |
| Simulation and evaluation | Simulation execution, experimental reproducibility, measurements, and comparison |

These domains define research responsibilities rather than predetermined software modules.

## 4. Development Approach

Phase II will follow a research-driven engineering process:

**Problem definition → Theoretical investigation → Alternative evaluation → Design decision → Implementation → Validation.**

Each major development decision should be supported by its purpose, relevant technical foundations, considered alternatives, and evaluation criteria.

System-level design will maintain coherence between domains, while domain-level investigations will determine their specific mechanisms and implementations.

The completed V1 simulator will remain preserved on the `main` branch. Phase II development will proceed independently on `phase-2-autonomous-systems`.

## 5. Intended Outcomes and Scope

The intended result is a functioning second-generation simulation that demonstrates more meaningful vehicle behavior, increasingly capable autonomous decision-making, and clear experimental evidence of its capabilities and limitations.

Success will be assessed through correctness, observable behavior, reproducibility, system integration, and justified improvements over V1—not simply the number or sophistication of implemented algorithms.

Phase II remains a **2D educational and engineering research simulation**. It is not intended to establish real-world autonomous-driving safety or substitute for validation on physical hardware.

---

## 6. Vehicle Dynamics — Model Selection

### 6.1. Problem Definition

The V1 vehicle motion model directly modifies vehicle heading through a normalized steering command and advances its position according to a frame-dependent speed value. Although sufficient for the initial line-following task, this representation does not establish physically meaningful relationships between steering geometry, propulsion, braking, tire forces, and rotational motion.

Phase II requires a vehicle model that provides a stronger physical foundation for autonomous control, motion planning, obstacle avoidance, and eventual hardware integration.

### 6.2. Explored Alternatives

The vehicle dynamics investigation covered steering geometry, vehicle kinematics, longitudinal dynamics, propulsion, braking, tire grip, and rotational behavior.

The following modeling approaches were considered:

| Model | Assessment |
|---|---|
| Point-mass model | Insufficient representation of vehicle orientation and steering constraints. |
| Unicycle model | Retains motion simplifications similar to V1 and does not explicitly represent car-like steering geometry. |
| Kinematic bicycle model | Provides physically meaningful steering geometry but assumes idealized rolling behavior without explicit lateral tire dynamics. |
| Dynamic bicycle model | Represents longitudinal, lateral, and rotational motion through physical forces, tire behavior, mass, and inertia. |
| Multi-body model | Introduces mechanical detail beyond the current requirements and scope of the simulation. |

### 6.3. Visual Comparison of Vehicle Models

The following conceptual illustrations introduce the differences between the four principal modeling approaches. They are intended to communicate modeling abstractions rather than serve as formal mathematical or geometrical references.

#### Point-Mass Model

<p align="center">
  <img src="../assets/Point-Mass.png" alt="Point-mass vehicle model" width="500">
</p>

<p align="center">
  <em>Figure 1. Point-mass abstraction representing vehicle position and translational motion without explicit steering geometry.</em>
</p>

#### Unicycle Model

<p align="center">
  <img src="../assets/Unicycle-Model.png" alt="Unicycle vehicle model" width="500">
</p>

<p align="center">
  <em>Figure 2. Unicycle abstraction representing vehicle position, orientation, forward velocity, and directly controlled angular velocity.</em>
</p>

#### Kinematic Bicycle Model

<p align="center">
  <img src="../assets/Kinematic-Bicycle-Model.png" alt="Kinematic bicycle vehicle model" width="500">
</p>

<p align="center">
  <em>Figure 3. Single-track kinematic abstraction introducing wheelbase, front-wheel steering, and geometric turning behavior.</em>
</p>

#### Dynamic Bicycle Model

<p align="center">
  <img src="../assets/Dynamic-Bicycle-Model.png" alt="Dynamic bicycle vehicle model" width="500">
</p>

<p align="center">
  <em>Figure 4. Dynamic single-track abstraction introducing longitudinal and lateral motion, tire forces, and yaw dynamics.</em>
</p>

### 6.4. Longitudinal Modeling Alternatives

Two approaches to longitudinal motion were additionally considered:

- **Acceleration-based modeling:** Acceleration is directly specified and constrained by predefined physical limits.
- **Force-based modeling:** Acceleration results from the physical forces acting on the vehicle, including propulsion, braking, and resistance.

The force-based approach provides a more explicit connection between actuator behavior, physical vehicle parameters, and resulting motion.

### 6.5. Selected Modeling Direction

**Decision date:** 2026-12-05

**Selected model: Force-Based Dynamic Bicycle Model.**

Phase II will pursue a force-based dynamic bicycle model as its primary vehicle motion representation.

The force-based approach was selected to establish a stronger connection between simulated vehicle behavior and the physical mechanisms encountered in hardware development. The dynamic bicycle model extends this approach to lateral and rotational motion, enabling investigation of tire forces, sideslip, yaw inertia, and vehicle stability.

Despite its greater mathematical and engineering complexity, this approach is aligned with the project's objectives of physical understanding, meaningful simulation, and preparation for real autonomous vehicle development.

Development will concentrate on a single primary dynamic vehicle model rather than implementing multiple independent vehicle models.

### 6.6. Scope and Further Investigation

This decision establishes the modeling direction, not the final mathematical formulation or implementation specification.

The detailed physical equations, modeling assumptions, actuator representations, tire models, numerical methods, operating limitations, and validation requirements will be investigated in [Vehicle Dynamics Research](03-vehicle-dynamics.md).

Until physical hardware specifications and experimental measurements become available, the simulation will represent a physically grounded reference vehicle rather than a validated model of the competition hardware.
