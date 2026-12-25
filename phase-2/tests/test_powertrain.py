"""Torque allocation and signed wheel-frame brake request checks."""

import unittest
from dataclasses import replace
from math import tanh

from self_driving_v2 import VehicleParameters, VehicleState
from self_driving_v2.kinematics import axle_velocities
from self_driving_v2.powertrain import powertrain_force_requests
from self_driving_v2.tires import tire_forces


class PowertrainTests(unittest.TestCase):
    def setUp(self) -> None:
        self.parameters = VehicleParameters.reference_configuration()
        self.state = VehicleState(0.0, 0.0, 0.0, 5.0, 0.0, 0.0, 0.0, 0.0, 0.0)

    def requests(self, state: VehicleState, parameters: VehicleParameters):
        velocities = axle_velocities(state, parameters)
        return powertrain_force_requests(state, velocities, parameters)

    def test_zero_and_maximum_actual_motor_torque(self) -> None:
        zero = self.requests(self.state, self.parameters)
        self.assertEqual(zero.front.drive + zero.rear.drive, 0.0)
        maximum = self.requests(
            replace(self.state, motor_torque=0.15), self.parameters
        )
        self.assertEqual(maximum.front.drive, 0.0)
        self.assertAlmostEqual(maximum.rear.drive, 16.0)

    def test_front_rear_and_distributed_drive(self) -> None:
        state = replace(self.state, motor_torque=0.15)
        for front_fraction, rear_fraction, front_force, rear_force in (
            (1.0, 0.0, 16.0, 0.0),
            (0.0, 1.0, 0.0, 16.0),
            (0.25, 0.75, 4.0, 12.0),
        ):
            with self.subTest(front_fraction=front_fraction):
                parameters = replace(
                    self.parameters,
                    front_drive_fraction=front_fraction,
                    rear_drive_fraction=rear_fraction,
                )
                result = self.requests(state, parameters)
                self.assertAlmostEqual(result.front.drive, front_force)
                self.assertAlmostEqual(result.rear.drive, rear_force)

    def test_total_brake_torque_allocation_and_asymptote(self) -> None:
        state = replace(self.state, brake_torque=0.25)
        result = self.requests(state, self.parameters)
        # tanh(50) is one at double precision; the limiting magnitude is
        # 0.25 / 0.03 = 8.333333... N, split equally here.
        self.assertAlmostEqual(result.front.brake, -4.166666666666667)
        self.assertAlmostEqual(result.rear.brake, -4.166666666666667)
        self.assertAlmostEqual(
            result.front.brake + result.rear.brake, -8.333333333333334
        )
        parameters = replace(
            self.parameters, front_brake_fraction=0.2, rear_brake_fraction=0.8
        )
        distributed = self.requests(state, parameters)
        self.assertAlmostEqual(distributed.front.brake, -1.6666666666666667)
        self.assertAlmostEqual(distributed.rear.brake, -6.666666666666667)

    def test_finite_speed_braking_differs_from_asymptotic_request(self) -> None:
        state = replace(self.state, v_x=0.1, brake_torque=0.25)
        result = self.requests(state, self.parameters)
        expected_total = -(0.25 / 0.03) * tanh(1.0)
        self.assertAlmostEqual(
            result.front.brake + result.rear.brake, expected_total
        )
        self.assertGreater(expected_total, -8.333333333333334)

    def test_brake_opposes_each_local_wheel_velocity(self) -> None:
        state = replace(
            self.state, v_x=0.01, v_y=-1.0, steering_angle=0.3,
            brake_torque=0.25,
        )
        velocities = axle_velocities(state, self.parameters)
        result = powertrain_force_requests(state, velocities, self.parameters)
        self.assertLess(velocities.front_wheel.x, 0.0)
        self.assertGreater(velocities.rear_wheel.x, 0.0)
        self.assertGreater(result.front.brake, 0.0)
        self.assertLess(result.rear.brake, 0.0)
        self.assertLessEqual(result.front.brake * velocities.front_wheel.x, 0.0)
        self.assertLessEqual(result.rear.brake * velocities.rear_wheel.x, 0.0)

    def test_braking_force_is_zero_at_exact_wheel_rest(self) -> None:
        state = replace(self.state, v_x=0.0, brake_torque=0.25)
        result = self.requests(state, self.parameters)
        self.assertEqual(result.front.brake, 0.0)
        self.assertEqual(result.rear.brake, 0.0)

    def test_actual_motor_and_brake_requests_combine_before_grip(self) -> None:
        state = replace(
            self.state, v_x=0.1, motor_torque=0.15, brake_torque=0.25
        )
        requests = self.requests(state, self.parameters)
        rear = tire_forces(state, self.parameters).rear
        self.assertAlmostEqual(
            requests.rear.combined, 16.0 - (0.125 / 0.03) * tanh(1.0)
        )
        self.assertAlmostEqual(rear.longitudinal_request, requests.rear.combined)
        self.assertAlmostEqual(rear.brake_request, requests.rear.brake)
        self.assertAlmostEqual(rear.longitudinal_force, rear.grip_limit)
        self.assertTrue(rear.saturated)
        self.assertEqual(state.motor_torque, 0.15)

    def test_derived_force_overflow_is_rejected(self) -> None:
        state = replace(self.state, motor_torque=0.15)
        parameters = replace(
            self.parameters, motor_to_wheel_ratio=1e308, wheel_radius=1e-308
        )
        with self.assertRaisesRegex(ValueError, "finite"):
            self.requests(state, parameters)


if __name__ == "__main__":
    unittest.main()
