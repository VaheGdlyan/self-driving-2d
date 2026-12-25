"""Rigid-body axle velocities and the front wheel-frame rotation."""

from dataclasses import dataclass
from math import cos, sin

from .parameters import VehicleParameters
from .state import VehicleState


@dataclass(frozen=True, slots=True)
class PlanarVelocity:
    """Signed longitudinal and leftward velocity components, m/s."""

    x: float
    y: float


@dataclass(frozen=True, slots=True)
class AxleVelocities:
    """Axle velocities in body and wheel coordinates, m/s."""

    front_body: PlanarVelocity
    rear_body: PlanarVelocity
    front_wheel: PlanarVelocity
    rear_wheel: PlanarVelocity


def axle_velocities(
    state: VehicleState, parameters: VehicleParameters
) -> AxleVelocities:
    """Return signed axle velocities using actual front steering angle.

    The rear wheel frame coincides with the body frame. Local reverse
    velocities are preserved for later domain diagnostics.
    """
    state.validate(parameters)

    front_body = PlanarVelocity(
        x=state.v_x,
        y=state.v_y + state.yaw_rate * parameters.front_axle_distance,
    )
    rear_body = PlanarVelocity(
        x=state.v_x,
        y=state.v_y - state.yaw_rate * parameters.rear_axle_distance,
    )
    cos_delta = cos(state.steering_angle)
    sin_delta = sin(state.steering_angle)
    front_wheel = PlanarVelocity(
        x=cos_delta * front_body.x + sin_delta * front_body.y,
        y=-sin_delta * front_body.x + cos_delta * front_body.y,
    )
    return AxleVelocities(
        front_body=front_body,
        rear_body=rear_body,
        front_wheel=front_wheel,
        rear_wheel=rear_body,
    )
