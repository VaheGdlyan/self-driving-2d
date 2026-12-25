"""Reference cases and geometric checks for axle velocity transforms."""

import unittest
from dataclasses import replace
from math import hypot

from self_driving_v2 import VehicleParameters, VehicleState
from self_driving_v2.kinematics import PlanarVelocity, axle_velocities


class AxleKinematicsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.parameters = VehicleParameters.reference_configuration()
        self.state = VehicleState(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)

    def test_stationary_vehicle(self) -> None:
        result = axle_velocities(self.state, self.parameters)
        for velocity in (
            result.front_body, result.rear_body,
            result.front_wheel, result.rear_wheel,
        ):
            self.assertEqual(velocity, PlanarVelocity(0.0, 0.0))

    def test_straight_longitudinal_motion_and_zero_angle(self) -> None:
        state = replace(self.state, v_x=2.0, v_y=0.3)
        result = axle_velocities(state, self.parameters)
        expected = PlanarVelocity(2.0, 0.3)
        self.assertEqual(result.front_body, expected)
        self.assertEqual(result.rear_body, expected)
        self.assertEqual(result.front_wheel, expected)
        self.assertEqual(result.rear_wheel, expected)

    def test_pure_positive_and_negative_yaw(self) -> None:
        for yaw_rate, front_y, rear_y in (
            (0.5, 0.08, -0.07),
            (-0.5, -0.08, 0.07),
        ):
            with self.subTest(yaw_rate=yaw_rate):
                result = axle_velocities(
                    replace(self.state, yaw_rate=yaw_rate), self.parameters
                )
                self.assertEqual(result.front_body.x, 0.0)
                self.assertEqual(result.rear_body.x, 0.0)
                self.assertAlmostEqual(result.front_body.y, front_y)
                self.assertAlmostEqual(result.rear_body.y, rear_y)

    def test_combined_motion_reference_case_c(self) -> None:
        state = replace(self.state, v_x=2.0, v_y=0.3, yaw_rate=0.5)
        result = axle_velocities(state, self.parameters)
        self.assertEqual(result.front_body.x, 2.0)
        self.assertEqual(result.rear_body.x, 2.0)
        self.assertAlmostEqual(result.front_body.y, 0.38)
        self.assertAlmostEqual(result.rear_body.y, 0.23)
        self.assertEqual(result.front_wheel, result.front_body)
        self.assertEqual(result.rear_wheel, result.rear_body)

    def test_positive_and_negative_steering_reference_values(self) -> None:
        # cos(0.3) = 0.9553364891; sin(0.3) = 0.2955202067.
        for angle, expected_y in (
            (0.3, -0.5910404133),
            (-0.3, 0.5910404133),
        ):
            with self.subTest(angle=angle):
                state = replace(self.state, v_x=2.0, steering_angle=angle)
                result = axle_velocities(state, self.parameters)
                self.assertAlmostEqual(result.front_wheel.x, 1.9106729783, places=9)
                self.assertAlmostEqual(result.front_wheel.y, expected_y, places=9)
                self.assertEqual(result.rear_wheel, PlanarVelocity(2.0, 0.0))

    def test_rotation_preserves_front_velocity_magnitude(self) -> None:
        state = replace(
            self.state, v_x=2.0, v_y=0.3, yaw_rate=0.5,
            steering_angle=0.3,
        )
        result = axle_velocities(state, self.parameters)
        self.assertAlmostEqual(
            hypot(result.front_body.x, result.front_body.y),
            hypot(result.front_wheel.x, result.front_wheel.y),
        )
        self.assertAlmostEqual(result.front_wheel.x, 2.0229706568, places=9)
        self.assertAlmostEqual(result.front_wheel.y, -0.2280125475, places=9)

    def test_signed_local_velocities_are_preserved(self) -> None:
        state = replace(
            self.state, v_x=0.01, v_y=-1.0, steering_angle=0.3,
        )
        result = axle_velocities(state, self.parameters)
        self.assertLess(result.front_wheel.x, 0.0)
        self.assertLess(result.front_wheel.y, 0.0)
        self.assertEqual(result.rear_wheel.x, 0.01)
        self.assertEqual(result.rear_wheel.y, -1.0)
        reverse = axle_velocities(replace(self.state, v_x=-0.2), self.parameters)
        self.assertEqual(reverse.front_wheel.x, -0.2)
        self.assertEqual(reverse.rear_wheel.x, -0.2)

    def test_actual_steering_is_used_without_changing_state(self) -> None:
        state = replace(self.state, v_x=2.0, steering_angle=0.3)
        result = axle_velocities(state, self.parameters)
        self.assertLess(result.front_wheel.y, 0.0)
        self.assertEqual(state.steering_angle, 0.3)

    def test_invalid_state_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "steering_angle"):
            axle_velocities(
                replace(self.state, steering_angle=0.46), self.parameters
            )


if __name__ == "__main__":
    unittest.main()
