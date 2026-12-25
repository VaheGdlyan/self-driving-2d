"""Continuous-time steering, motor, and brake actuator dynamics."""

from dataclasses import dataclass

from .commands import VehicleCommand
from .parameters import VehicleParameters
from .state import VehicleState


def _clip(value: float, lower: float, upper: float) -> float:
    return min(max(value, lower), upper)


@dataclass(frozen=True, slots=True)
class ActuatorDerivatives:
    """Rates of the three actual actuator states, in SI units per second."""

    steering_rate: float  # rad/s
    motor_torque_rate: float  # N m/s, at motor shaft
    brake_torque_rate: float  # N m/s, total wheel-side torque


def actuator_derivatives(
    state: VehicleState,
    command: VehicleCommand,
    parameters: VehicleParameters,
) -> ActuatorDerivatives:
    """Compute actuator rates from the current state and held command.

    Brake command priority cancels new motor demand, but residual actual
    motor torque decays through its first-order response rather than vanishing.
    """
    state.validate(parameters)

    steering_target = _clip(
        command.steering * parameters.steering_limit,
        -parameters.steering_limit,
        parameters.steering_limit,
    )
    steering_rate = _clip(
        (steering_target - state.steering_angle)
        / parameters.steering_response_time,
        -parameters.steering_rate_limit,
        parameters.steering_rate_limit,
    )

    effective_throttle = 0.0 if command.brake > 0.0 else command.throttle
    motor_torque_rate = (
        effective_throttle * parameters.motor_torque_limit - state.motor_torque
    ) / parameters.motor_response_time
    brake_torque_rate = (
        command.brake * parameters.brake_torque_limit - state.brake_torque
    ) / parameters.brake_response_time

    return ActuatorDerivatives(
        steering_rate=steering_rate,
        motor_torque_rate=motor_torque_rate,
        brake_torque_rate=brake_torque_rate,
    )
