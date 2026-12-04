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

Specific models, algorithms, architectural structures, and visual designs remain open research and engineering decisions.