"""Slip, static load, and independent combined-grip checks."""

import unittest
from dataclasses import FrozenInstanceError, replace
from math import atan, hypot, inf, pi

from self_driving_v2 import VehicleParameters, VehicleState
from self_driving_v2.kinematics import PlanarVelocity
from self_driving_v2.tires import (
    project_to_grip_circle,
    regularized_slip_angle,
    tire_forces,
)


class TireForceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.parameters = VehicleParameters.reference_configuration()
        self.state = VehicleState(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)

    def test_exact_rest_has_zero_slip_and_force(self) -> None:
        result = tire_forces(self.state, self.parameters)
        for axle in (result.front, result.rear):
            self.assertEqual(axle.wheel_velocity, PlanarVelocity(0.0, 0.0))
            self.assertEqual(axle.slip_angle, 0.0)
            self.assertEqual(axle.longitudinal_request, 0.0)
            self.assertEqual(axle.lateral_request, 0.0)
            self.assertEqual(axle.longitudinal_force, 0.0)
            self.assertEqual(axle.lateral_force, 0.0)
            self.assertFalse(axle.saturated)

    def test_signed_slip_and_opposing_lateral_request(self) -> None:
        for lateral_speed, expected_slip in ((0.1, atan(0.5)), (-0.1, -atan(0.5))):
            with self.subTest(lateral_speed=lateral_speed):
                result = tire_forces(
                    replace(self.state, v_y=lateral_speed), self.parameters
                )
                self.assertAlmostEqual(result.front.slip_angle, expected_slip)
                self.assertAlmostEqual(result.rear.slip_angle, expected_slip)
                self.assertAlmostEqual(
                    result.front.lateral_request, -12.0 * expected_slip
                )
                self.assertAlmostEqual(
                    result.rear.lateral_request, -14.0 * expected_slip
                )
        # With zero longitudinal speed, 0.2 m/s lateral speed and 0.2 m/s
        # regularization give exactly pi/4, rather than an undefined angle.
        self.assertAlmostEqual(
            regularized_slip_angle(PlanarVelocity(0.0, 0.2), 0.2), pi / 4
        )

    def test_signed_reverse_wheel_speed_is_not_clipped(self) -> None:
        result = tire_forces(replace(self.state, v_x=-0.2), self.parameters)
        self.assertEqual(result.front.wheel_velocity.x, -0.2)
        self.assertEqual(result.rear.wheel_velocity.x, -0.2)
        self.assertEqual(result.front.slip_angle, 0.0)

    def test_static_normal_load_and_grip_reference(self) -> None:
        result = tire_forces(self.state, self.parameters)
        self.assertAlmostEqual(result.front.normal_load, 6.867)
        self.assertAlmostEqual(result.rear.normal_load, 7.848)
        self.assertAlmostEqual(
            result.front.normal_load + result.rear.normal_load, 14.715
        )
        self.assertAlmostEqual(result.front.grip_limit, 5.4936)
        self.assertAlmostEqual(result.rear.grip_limit, 6.2784)

    def test_unsaturated_request_and_zero_request(self) -> None:
        applied = project_to_grip_circle(3.0, 4.0, 5.0)
        self.assertEqual((applied.x, applied.y), (3.0, 4.0))
        self.assertFalse(applied.saturated)
        zero = project_to_grip_circle(0.0, 0.0, 0.0)
        self.assertEqual((zero.x, zero.y), (0.0, 0.0))
        self.assertFalse(zero.saturated)

    def test_combined_force_saturates_radially_without_changing_direction(self) -> None:
        applied = project_to_grip_circle(6.0, -8.0, 5.0)
        self.assertEqual((applied.x, applied.y), (3.0, -4.0))
        self.assertTrue(applied.saturated)
        self.assertEqual(applied.x / applied.y, 6.0 / -8.0)
        self.assertEqual(hypot(applied.x, applied.y), 5.0)

    def test_independent_axle_limits_and_maximum_rear_propulsion(self) -> None:
        state = replace(self.state, v_x=5.0, motor_torque=0.15)
        result = tire_forces(state, self.parameters)
        self.assertEqual(result.front.longitudinal_force, 0.0)
        self.assertFalse(result.front.saturated)
        self.assertAlmostEqual(result.rear.drive_request, 16.0)
        self.assertAlmostEqual(result.rear.longitudinal_force, 6.2784)
        self.assertTrue(result.rear.saturated)
        self.assertLessEqual(
            hypot(result.front.longitudinal_force, result.front.lateral_force),
            result.front.grip_limit,
        )
        self.assertLessEqual(
            hypot(result.rear.longitudinal_force, result.rear.lateral_force),
            result.rear.grip_limit,
        )

    def test_combined_longitudinal_and_lateral_requests_share_one_budget(self) -> None:
        state = replace(self.state, v_x=1.0, v_y=0.2, motor_torque=0.15)
        rear = tire_forces(state, self.parameters).rear
        self.assertAlmostEqual(rear.longitudinal_request, 16.0)
        self.assertLess(rear.lateral_request, 0.0)
        self.assertTrue(rear.saturated)
        self.assertAlmostEqual(
            hypot(rear.longitudinal_force, rear.lateral_force), rear.grip_limit
        )
        self.assertAlmostEqual(
            rear.longitudinal_force / rear.lateral_force,
            rear.longitudinal_request / rear.lateral_request,
        )

    def test_zero_grip_applies_zero_force_per_axle(self) -> None:
        parameters = replace(self.parameters, front_friction=0.0)
        state = replace(self.state, v_x=1.0, v_y=0.1, motor_torque=0.15)
        result = tire_forces(state, parameters)
        self.assertEqual(result.front.grip_limit, 0.0)
        self.assertEqual(result.front.longitudinal_force, 0.0)
        self.assertEqual(result.front.lateral_force, 0.0)
        self.assertTrue(result.front.saturated)
        self.assertGreater(result.rear.grip_limit, 0.0)
        self.assertGreater(result.rear.longitudinal_force, 0.0)

    def test_nonfinite_derived_force_inputs_are_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "force request"):
            project_to_grip_circle(inf, 0.0, 5.0)
        with self.assertRaisesRegex(ValueError, "grip_limit"):
            project_to_grip_circle(1.0, 0.0, inf)
        with self.assertRaisesRegex(ValueError, "wheel_velocity"):
            regularized_slip_angle(PlanarVelocity(inf, 0.0), 0.2)

    def test_tire_result_is_immutable(self) -> None:
        result = tire_forces(self.state, self.parameters)
        with self.assertRaises(FrozenInstanceError):
            result.front.saturated = True


if __name__ == "__main__":
    unittest.main()
