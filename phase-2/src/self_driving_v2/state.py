"""Nine-state vehicle representation in SI units and radians."""

from dataclasses import dataclass, fields
from math import isfinite

from .parameters import VehicleParameters


@dataclass(frozen=True, slots=True)
class VehicleState:
    """CG pose, body motion, and actual actuator states.

    Construction preserves numerical results, including invalid ones, so callers
    can record them before explicitly checking the model's admissible bounds.
    """

    x: float  # World-frame CG X, m
    y: float  # World-frame CG Y, m
    heading: float  # Counterclockwise from world X, rad; may be unwrapped
    v_x: float  # Body-frame forward velocity, m/s
    v_y: float  # Body-frame leftward velocity, m/s
    yaw_rate: float  # Counterclockwise yaw rate, rad/s
    steering_angle: float  # Actual front steering angle, rad
    motor_torque: float  # Actual motor-shaft torque, N m
    brake_torque: float  # Actual total wheel-side brake torque, N m

    def validate(self, parameters: VehicleParameters) -> None:
        """Raise ValueError for nonfinite state or out-of-bounds actuators.

        Forward-domain checks on velocity and local tire slip belong to later
        dynamics diagnostics; this method does not modify any state value.
        """
        for field in fields(self):
            value = getattr(self, field.name)
            if not isfinite(value):
                raise ValueError(f"{field.name} must be finite")

        if abs(self.steering_angle) > parameters.steering_limit:
            raise ValueError("steering_angle exceeds steering_limit")
        if not 0.0 <= self.motor_torque <= parameters.motor_torque_limit:
            raise ValueError("motor_torque is outside [0, motor_torque_limit]")
        if not 0.0 <= self.brake_torque <= parameters.brake_torque_limit:
            raise ValueError("brake_torque is outside [0, brake_torque_limit]")
