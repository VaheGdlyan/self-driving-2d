# ADR 0003 — Initial numerical strategy

**Date:** 2026-12-14

**Status:** Accepted

## Problem

The coupled vehicle and actuator equations require a repeatable physics clock, a defined slip angle at rest, and stopping behavior that does not hide real lateral or yaw motion. Controller and rendering rates must not alter the physics step.

## Alternatives

Forward Euler is simpler but has lower accuracy and a narrower useful stability margin. An implicit method may improve difficult low-speed cases but requires coupled solves. Switching to a kinematic bicycle near rest adds a second motion law and transition rules. Unconditional velocity clipping or a general stationary snap could suppress genuine motion.

## Decision and rationale

Use fixed-step classical RK4, recomputing the **complete** state-dependent derivative at every intermediate stage while holding each controller command through its physics step. Start with a provisional 5 ms step and render independently. Regularize slip in wheel coordinates with a positive speed scale. Support forward driving, stopping, and restarting; report unexpected reverse motion. Do not apply a general stationary snap. Permit only the explicit, logged straight-line brake-only zero-crossing correction specified in the [implementation contract](../engineering/vehicle-model-specification.md). The [numerical research](../research/05-numerical-dynamics.md) documents the stability considerations.

## Consequences

RK4 costs four derivative evaluations per step and is not unconditionally stable. The 5 ms step, regularization scales, diagnostic tolerances, and correction are provisional, not validated results. Test rest, stopping, grip, finite states, render independence, and timestep convergence before accepting the numerical settings.
