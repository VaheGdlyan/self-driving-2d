"""Regularized axle slip and independent combined-force grip projection."""

from dataclasses import dataclass
from math import atan2, hypot, isfinite

from .kinematics import PlanarVelocity, axle_velocities
from .parameters import VehicleParameters
from .powertrain import AxleLongitudinalRequest, powertrain_force_requests
from .state import VehicleState


@dataclass(frozen=True, slots=True)
class ProjectedForce:
    """Applied wheel-frame force after an axle's radial grip projection, N."""

    x: float
    y: float
    saturated: bool


@dataclass(frozen=True, slots=True)
class AxleForce:
    """Wheel-frame inputs, requests, limits, and applied forces for one axle."""

    wheel_velocity: PlanarVelocity  # m/s
    slip_angle: float  # rad
    normal_load: float  # N
    grip_limit: float  # N
    drive_request: float  # N
    brake_request: float  # N, signed
    longitudinal_request: float  # N, drive plus brake
    lateral_request: float  # N
    longitudinal_force: float  # N, after grip projection
    lateral_force: float  # N, after grip projection
    saturated: bool


@dataclass(frozen=True, slots=True)
class TireForces:
    """Independent front and rear equivalent-axle results."""

    front: AxleForce
    rear: AxleForce


def regularized_slip_angle(
    wheel_velocity: PlanarVelocity, regularization_speed: float
) -> float:
    """Return local velocity direction relative to the wheel, in radians."""
    if not isfinite(regularization_speed) or regularization_speed <= 0.0:
        raise ValueError("regularization_speed must be finite and positive")
    if not isfinite(wheel_velocity.x) or not isfinite(wheel_velocity.y):
        raise ValueError("wheel_velocity must be finite")
    return atan2(
        wheel_velocity.y,
        hypot(wheel_velocity.x, regularization_speed),
    )


def project_to_grip_circle(
    longitudinal_request: float, lateral_request: float, grip_limit: float
) -> ProjectedForce:
    """Radially project one axle's combined request onto its grip circle."""
    if not isfinite(grip_limit) or grip_limit < 0.0:
        raise ValueError("grip_limit must be finite and nonnegative")
    if not isfinite(longitudinal_request) or not isfinite(lateral_request):
        raise ValueError("force request must be finite")
    magnitude = hypot(longitudinal_request, lateral_request)
    if magnitude == 0.0 or magnitude <= grip_limit:
        return ProjectedForce(longitudinal_request, lateral_request, False)
    scale = grip_limit / magnitude
    return ProjectedForce(
        longitudinal_request * scale,
        lateral_request * scale,
        True,
    )


def _axle_force(
    velocity: PlanarVelocity,
    longitudinal: AxleLongitudinalRequest,
    cornering_stiffness: float,
    normal_load: float,
    friction: float,
    regularization_speed: float,
) -> AxleForce:
    slip = regularized_slip_angle(velocity, regularization_speed)
    lateral_request = -cornering_stiffness * slip
    grip_limit = friction * normal_load
    applied = project_to_grip_circle(
        longitudinal.combined, lateral_request, grip_limit
    )
    return AxleForce(
        wheel_velocity=velocity,
        slip_angle=slip,
        normal_load=normal_load,
        grip_limit=grip_limit,
        drive_request=longitudinal.drive,
        brake_request=longitudinal.brake,
        longitudinal_request=longitudinal.combined,
        lateral_request=lateral_request,
        longitudinal_force=applied.x,
        lateral_force=applied.y,
        saturated=applied.saturated,
    )


def tire_forces(state: VehicleState, parameters: VehicleParameters) -> TireForces:
    """Compute axle requests and apply each axle's own static-load grip cap.

    External drag and rolling resistance are deliberately excluded; E2.3
    will add them once after transforming tire forces to the body frame.
    """
    velocities = axle_velocities(state, parameters)
    longitudinal = powertrain_force_requests(state, velocities, parameters)
    wheelbase = parameters.front_axle_distance + parameters.rear_axle_distance
    front_load = parameters.mass * parameters.gravity * parameters.rear_axle_distance / wheelbase
    rear_load = parameters.mass * parameters.gravity * parameters.front_axle_distance / wheelbase
    return TireForces(
        front=_axle_force(
            velocities.front_wheel,
            longitudinal.front,
            parameters.front_cornering_stiffness,
            front_load,
            parameters.front_friction,
            parameters.slip_regularization_speed,
        ),
        rear=_axle_force(
            velocities.rear_wheel,
            longitudinal.rear,
            parameters.rear_cornering_stiffness,
            rear_load,
            parameters.rear_friction,
            parameters.slip_regularization_speed,
        ),
    )
