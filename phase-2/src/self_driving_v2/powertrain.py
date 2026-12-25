"""Wheel-frame longitudinal force requests from actual actuator torque."""

from dataclasses import dataclass
from math import isfinite, tanh

from .kinematics import AxleVelocities
from .parameters import VehicleParameters
from .state import VehicleState


@dataclass(frozen=True, slots=True)
class AxleLongitudinalRequest:
    """Drive, signed brake, and combined longitudinal requests, N."""

    drive: float
    brake: float
    combined: float


@dataclass(frozen=True, slots=True)
class PowertrainRequests:
    """Equivalent front and rear wheel-frame longitudinal requests."""

    front: AxleLongitudinalRequest
    rear: AxleLongitudinalRequest


def powertrain_force_requests(
    state: VehicleState,
    velocities: AxleVelocities,
    parameters: VehicleParameters,
) -> PowertrainRequests:
    """Convert actual motor and brake torque into axle force requests.

    Brake direction uses each axle's signed wheel-frame longitudinal speed.
    Brake command priority acts on torque derivatives, not on these actual
    torque states; simultaneous drive and brake requests remain visible.
    """
    state.validate(parameters)

    total_drive = (
        state.motor_torque
        * parameters.motor_to_wheel_ratio
        * parameters.motor_efficiency
        / parameters.wheel_radius
    )
    brake_scale = state.brake_torque / parameters.wheel_radius

    front_drive = parameters.front_drive_fraction * total_drive
    rear_drive = parameters.rear_drive_fraction * total_drive
    front_brake = (
        -parameters.front_brake_fraction
        * brake_scale
        * tanh(velocities.front_wheel.x / parameters.brake_smoothing_speed)
    )
    rear_brake = (
        -parameters.rear_brake_fraction
        * brake_scale
        * tanh(velocities.rear_wheel.x / parameters.brake_smoothing_speed)
    )
    if not all(isfinite(value) for value in (
        total_drive, front_drive, rear_drive, front_brake, rear_brake,
        front_drive + front_brake, rear_drive + rear_brake,
    )):
        raise ValueError("powertrain force request must be finite")
    return PowertrainRequests(
        front=AxleLongitudinalRequest(
            drive=front_drive,
            brake=front_brake,
            combined=front_drive + front_brake,
        ),
        rear=AxleLongitudinalRequest(
            drive=rear_drive,
            brake=rear_brake,
            combined=rear_drive + rear_brake,
        ),
    )
