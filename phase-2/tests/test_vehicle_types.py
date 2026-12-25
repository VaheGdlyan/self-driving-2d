"""E1 boundary checks for vehicle state, commands, and parameters."""

import unittest
from dataclasses import FrozenInstanceError, fields, replace
from math import inf, nan, pi

from self_driving_v2 import VehicleCommand, VehicleParameters, VehicleState


class VehicleTypesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.parameters = VehicleParameters.reference_configuration()
        self.state = VehicleState(
            x=1.0, y=-2.0, heading=8.0, v_x=3.0, v_y=-0.2,
            yaw_rate=0.4, steering_angle=0.1, motor_torque=0.05,
            brake_torque=0.02,
        )

    def test_reference_configuration_matches_specification(self) -> None:
        expected = (
            1.5, 0.030, 0.16, 0.14, 9.81, 12.0, 14.0, 0.8, 0.8,
            0.030, 4.0, 0.8, 0.0, 1.0, 0.5, 0.5, 0.015, 1.2, 0.8,
            0.0375, 0.45, 2.0, 0.12, 0.15, 0.10, 0.15, 0.25,
            0.20, 0.10, 0.10,
        )
        self.assertEqual(
            tuple(getattr(self.parameters, field.name) for field in fields(self.parameters)),
            expected,
        )
        self.assertEqual(len(fields(self.parameters)), 30)

    def test_all_nine_state_values_are_preserved(self) -> None:
        self.assertEqual(
            tuple(getattr(self.state, field.name) for field in fields(self.state)),
            (1.0, -2.0, 8.0, 3.0, -0.2, 0.4, 0.1, 0.05, 0.02),
        )
        self.state.validate(self.parameters)  # Unwrapped heading is valid.

    def test_command_boundaries_and_simultaneous_inputs(self) -> None:
        for steering in (-1.0, 1.0):
            for throttle in (0.0, 1.0):
                for brake in (0.0, 1.0):
                    with self.subTest(steering=steering, throttle=throttle, brake=brake):
                        command = VehicleCommand(steering, throttle, brake)
                        self.assertEqual(
                            (command.steering, command.throttle, command.brake),
                            (steering, throttle, brake),
                        )

    def test_invalid_and_nonfinite_commands(self) -> None:
        base = VehicleCommand(0.0, 0.0, 0.0)
        for name, value in (
            ("steering", -1.01), ("steering", 1.01),
            ("throttle", -0.01), ("throttle", 1.01),
            ("brake", -0.01), ("brake", 1.01),
        ):
            with self.subTest(name=name, value=value):
                with self.assertRaisesRegex(ValueError, name):
                    replace(base, **{name: value})
        for name in ("steering", "throttle", "brake"):
            for value in (nan, inf, -inf):
                with self.subTest(name=name, value=value):
                    with self.assertRaisesRegex(ValueError, "finite"):
                        replace(base, **{name: value})

    def test_invalid_physical_parameters(self) -> None:
        invalid = {
            "mass": 0.0,
            "yaw_inertia": -1.0,
            "front_axle_distance": 0.0,
            "rear_axle_distance": 0.0,
            "gravity": 0.0,
            "front_cornering_stiffness": -1.0,
            "rear_cornering_stiffness": -1.0,
            "front_friction": -0.1,
            "rear_friction": -0.1,
            "wheel_radius": 0.0,
            "motor_to_wheel_ratio": 0.0,
            "motor_efficiency": 0.0,
            "rolling_coefficient": -0.1,
            "air_density": -0.1,
            "drag_coefficient": -0.1,
            "drag_area": -0.1,
            "steering_limit": pi / 2.0,
            "steering_rate_limit": 0.0,
            "steering_response_time": 0.0,
            "motor_response_time": 0.0,
            "brake_response_time": 0.0,
            "motor_torque_limit": -0.1,
            "brake_torque_limit": -0.1,
            "slip_regularization_speed": 0.0,
            "brake_smoothing_speed": 0.0,
            "rolling_smoothing_speed": 0.0,
        }
        for name, value in invalid.items():
            with self.subTest(name=name):
                with self.assertRaisesRegex(ValueError, name):
                    replace(self.parameters, **{name: value})
        for name, value in (
            ("motor_efficiency", 1.01), ("steering_limit", 0.0),
            ("front_drive_fraction", -0.1), ("rear_drive_fraction", 1.1),
            ("front_brake_fraction", -0.1), ("rear_brake_fraction", 1.1),
        ):
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    replace(self.parameters, **{name: value})

    def test_allocation_sums_and_nonfinite_parameters(self) -> None:
        for changes in (
            {"front_drive_fraction": 0.2},
            {"front_brake_fraction": 0.4},
        ):
            with self.subTest(changes=changes):
                with self.assertRaisesRegex(ValueError, "sum to one"):
                    replace(self.parameters, **changes)
        # Nontrivial complementary fractions and zero-valued admissible limits.
        replace(
            self.parameters,
            front_drive_fraction=0.3, rear_drive_fraction=0.7,
            front_brake_fraction=0.2, rear_brake_fraction=0.8,
            front_friction=0.0, motor_torque_limit=0.0,
        )
        for field in fields(self.parameters):
            for value in (nan, inf, -inf):
                with self.subTest(name=field.name, value=value):
                    with self.assertRaisesRegex(ValueError, "finite"):
                        replace(self.parameters, **{field.name: value})

    def test_invalid_and_nonfinite_state_is_preserved_for_diagnostics(self) -> None:
        for field in fields(self.state):
            for value in (nan, inf, -inf):
                with self.subTest(name=field.name, value=value):
                    computed = replace(self.state, **{field.name: value})
                    self.assertIs(getattr(computed, field.name), value)
                    with self.assertRaisesRegex(ValueError, field.name):
                        computed.validate(self.parameters)
        # Reverse-motion domain checks are reserved for dynamics diagnostics.
        reverse_state = replace(self.state, v_x=-0.01)
        reverse_state.validate(self.parameters)
        self.assertEqual(reverse_state.v_x, -0.01)

    def test_actuator_bounds_use_selected_parameters(self) -> None:
        replace(
            self.state, steering_angle=-self.parameters.steering_limit,
            motor_torque=0.0, brake_torque=self.parameters.brake_torque_limit,
        ).validate(self.parameters)
        replace(
            self.state, steering_angle=self.parameters.steering_limit,
            motor_torque=self.parameters.motor_torque_limit, brake_torque=0.0,
        ).validate(self.parameters)
        for name, value in (
            ("steering_angle", 0.46), ("steering_angle", -0.46),
            ("motor_torque", -0.01), ("motor_torque", 0.16),
            ("brake_torque", -0.01), ("brake_torque", 0.26),
        ):
            with self.subTest(name=name, value=value):
                with self.assertRaisesRegex(ValueError, name):
                    replace(self.state, **{name: value}).validate(self.parameters)
        tighter = replace(self.parameters, steering_limit=0.05)
        with self.assertRaisesRegex(ValueError, "steering_angle"):
            self.state.validate(tighter)

    def test_types_are_immutable(self) -> None:
        for instance, name in (
            (self.state, "x"),
            (VehicleCommand(0.0, 0.0, 0.0), "steering"),
            (self.parameters, "mass"),
        ):
            with self.subTest(type=type(instance).__name__):
                with self.assertRaises(FrozenInstanceError):
                    setattr(instance, name, 99.0)


if __name__ == "__main__":
    unittest.main()
