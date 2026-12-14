# ADR 0002 — Initial physical force model

**Date:** 2026-12-14

**Status:** Accepted

## Problem

The selected dynamic bicycle needs a closed, consistent mapping from commands and vehicle state to axle forces and external resistance. The initial simulation has no measured tire curves, wheel speeds, or actuator response data.

## Alternatives

Fiala or Magic Formula tires, wheel-rotation dynamics, load transfer, and detailed motor or brake maps could resolve more effects, but require additional parameters or measurements. Independent longitudinal and lateral force caps would allow a combined request to exceed an axle's grip budget.

## Decision and rationale

Use axle-level linear cornering stiffness and project each axle's **combined** longitudinal and lateral request independently onto a friction circle with static normal loads. Convert actual motor torque into a drive-force request; allocate total effective wheel-side brake torque across axles and oppose each axle's local longitudinal motion with a smoothed signed brake request. Add drive and brake requests before grip projection. Model steering, motor torque, and brake torque as actuator states; braking takes command priority while residual motor torque decays. Apply signed planar drag and signed rolling resistance once as external forces, outside tire projection, with zero external yaw moment. The [physical-model research](../research/04-vehicle-physical-model.md) explains alternatives; the [specification](../engineering/vehicle-model-specification.md) fixes the computational contract.

## Consequences

The model has transparent force limits and avoids double-counting resistance. It cannot predict wheelspin, lockup, load-transfer effects, or hardware torque limits. Friction, stiffness, geometry, actuator constants, and reference values remain assumptions pending experiments or hardware data.
