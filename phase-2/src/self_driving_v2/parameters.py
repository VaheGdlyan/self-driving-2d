"""Validated physical constants for the initial vehicle model."""

from dataclasses import dataclass, fields
from math import isclose, isfinite, pi


@dataclass(frozen=True, slots=True)
class VehicleParameters:
    """Physical and actuator parameters in SI units.

    Physics/controller periods are simulation settings. CG height is deferred
    until a load-transfer model is introduced.
    """

    mass: float  # m, kg
    yaw_inertia: float  # I_z, kg m^2
    front_axle_distance: float  # l_f, m
    rear_axle_distance: float  # l_r, m
    gravity: float  # g, m/s^2
    front_cornering_stiffness: float  # C_f, N/rad
    rear_cornering_stiffness: float  # C_r, N/rad
    front_friction: float  # mu_f, dimensionless
    rear_friction: float  # mu_r, dimensionless
    wheel_radius: float  # r_w, m
    motor_to_wheel_ratio: float  # G, dimensionless
    motor_efficiency: float  # eta, dimensionless
    front_drive_fraction: float  # q_d,f, dimensionless
    rear_drive_fraction: float  # q_d,r, dimensionless
    front_brake_fraction: float  # q_b,f, dimensionless
    rear_brake_fraction: float  # q_b,r, dimensionless
    rolling_coefficient: float  # C_rr, dimensionless
    air_density: float  # rho, kg/m^3
    drag_coefficient: float  # C_d, dimensionless
    drag_area: float  # A, m^2
    steering_limit: float  # delta_max, rad
    steering_rate_limit: float  # dot(delta)_max, rad/s
    steering_response_time: float  # T_delta, s
    motor_response_time: float  # T_m, s
    brake_response_time: float  # T_b, s
    motor_torque_limit: float  # tau_m,max, N m at motor shaft
    brake_torque_limit: float  # tau_b,max, N m total at wheels
    slip_regularization_speed: float  # v_epsilon, m/s
    brake_smoothing_speed: float  # v_b, m/s
    rolling_smoothing_speed: float  # v_rr, m/s

    def __post_init__(self) -> None:
        for field in fields(self):
            if not isfinite(getattr(self, field.name)):
                raise ValueError(f"{field.name} must be finite")

        positive = (
            "mass", "yaw_inertia", "front_axle_distance", "rear_axle_distance",
            "gravity", "wheel_radius", "motor_to_wheel_ratio",
            "steering_rate_limit", "steering_response_time",
            "motor_response_time", "brake_response_time",
            "slip_regularization_speed", "brake_smoothing_speed",
            "rolling_smoothing_speed",
        )
        for name in positive:
            if getattr(self, name) <= 0.0:
                raise ValueError(f"{name} must be positive")

        nonnegative = (
            "front_cornering_stiffness", "rear_cornering_stiffness",
            "front_friction", "rear_friction", "rolling_coefficient",
            "air_density", "drag_coefficient", "drag_area",
            "motor_torque_limit", "brake_torque_limit",
        )
        for name in nonnegative:
            if getattr(self, name) < 0.0:
                raise ValueError(f"{name} must be nonnegative")

        if not 0.0 < self.motor_efficiency <= 1.0:
            raise ValueError("motor_efficiency must be within (0, 1]")
        if not 0.0 < self.steering_limit < pi / 2.0:
            raise ValueError("steering_limit must be within (0, pi/2)")

        for name in (
            "front_drive_fraction", "rear_drive_fraction",
            "front_brake_fraction", "rear_brake_fraction",
        ):
            if not 0.0 <= getattr(self, name) <= 1.0:
                raise ValueError(f"{name} must be within [0, 1]")
        for kind in ("drive", "brake"):
            total = (getattr(self, f"front_{kind}_fraction")
                     + getattr(self, f"rear_{kind}_fraction"))
            if not isclose(total, 1.0, rel_tol=0.0, abs_tol=1e-12):
                raise ValueError(f"{kind} fractions must sum to one")

    @classmethod
    def reference_configuration(cls) -> "VehicleParameters":
        """Return the specification's provisional, uncalibrated reference car."""
        return cls(
            mass=1.5,
            yaw_inertia=0.030,
            front_axle_distance=0.16,
            rear_axle_distance=0.14,
            gravity=9.81,
            front_cornering_stiffness=12.0,
            rear_cornering_stiffness=14.0,
            front_friction=0.8,
            rear_friction=0.8,
            wheel_radius=0.030,
            motor_to_wheel_ratio=4.0,
            motor_efficiency=0.8,
            front_drive_fraction=0.0,
            rear_drive_fraction=1.0,
            front_brake_fraction=0.5,
            rear_brake_fraction=0.5,
            rolling_coefficient=0.015,
            air_density=1.2,
            drag_coefficient=0.8,
            drag_area=0.0375,
            steering_limit=0.45,
            steering_rate_limit=2.0,
            steering_response_time=0.12,
            motor_response_time=0.15,
            brake_response_time=0.10,
            motor_torque_limit=0.15,
            brake_torque_limit=0.25,
            slip_regularization_speed=0.20,
            brake_smoothing_speed=0.10,
            rolling_smoothing_speed=0.10,
        )
