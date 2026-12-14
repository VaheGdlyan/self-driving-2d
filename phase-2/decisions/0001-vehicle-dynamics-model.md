# ADR 0001 — Force-based dynamic bicycle model

**Date:** 2026-12-05

**Status:** Accepted

## Problem

The V1 simulator changes heading and speed directly. Phase II needs a single vehicle-motion model that connects steering, propulsion, braking, tire forces, and yaw response while remaining practical for a 2D educational simulator. The [Phase II objectives](../research/02-v2-system-objectives.md) record the original selection on the date above.

## Alternatives

Point-mass and unicycle models omit car-like steering or lateral tire behavior. A kinematic bicycle captures wheelbase and steering geometry but assumes idealized rolling. An acceleration-command model bypasses the forces producing motion. A multibody model adds detail and parameters beyond the present scope.

## Decision and rationale

Use one **force-based dynamic bicycle model** with longitudinal, lateral, and yaw dynamics. Its equivalent front and rear axles make force and moment effects inspectable without requiring suspension or individual-wheel states. The accepted decision is the model class and force-based motion principle. The [mechanical research](../research/03-vehicle-dynamics.md) defines the frame and sign conventions; the [implementation specification](../engineering/vehicle-model-specification.md) is the current contract for equations and interfaces.

## Consequences

This supports explicit grip, sideslip, braking, and actuator experiments, but requires uncertain physical parameters and careful numerical treatment. The specification's reference-vehicle values are hypothetical and unvalidated; they are not part of the 2026-12-05 decision or claims about competition hardware. Validate analytical identities and measured behavior before claiming physical fidelity.
