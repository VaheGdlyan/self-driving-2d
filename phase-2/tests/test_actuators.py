"""Focused tests for continuous-time actuator derivatives."""

import unittest
from dataclasses import replace

from self_driving_v2 import VehicleCommand, VehicleParameters, VehicleState
from self_driving_v2.actuators import actuator_derivatives


class ActuatorDynamicsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.parameters = VehicleParameters.reference_configuration()
        self.state = VehicleState(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)

    def test_zero_derivatives_at_targets(self) -> None:
        state = replace(self.state, steering_angle=0.225, motor_torque=0.075)
        rates = actuator_derivatives(
            state, VehicleCommand(0.5, 0.5, 0.0), self.parameters
        )
        self.assertEqual(
            (rates.steering_rate, rates.motor_torque_rate, rates.brake_torque_rate),
            (0.0, 0.0, 0.0),
        )
        braking_state = replace(self.state, brake_torque=0.1)
        braking_rates = actuator_derivatives(
            braking_state, VehicleCommand(0.0, 0.0, 0.4), self.parameters
        )
        self.assertEqual(
            (braking_rates.steering_rate, braking_rates.motor_torque_rate,
             braking_rates.brake_torque_rate),
            (0.0, 0.0, 0.0),
        )

    def test_steering_response_both_directions_without_saturation(self) -> None:
        for sign in (-1.0, 1.0):
            with self.subTest(sign=sign):
                state = replace(self.state, steering_angle=sign * 0.1)
                command = VehicleCommand(sign * 0.5, 0.0, 0.0)
                rates = actuator_derivatives(state, command, self.parameters)
                self.assertAlmostEqual(rates.steering_rate, sign * 1.0416666666666667)

    def test_steering_rate_saturates_both_directions(self) -> None:
        # Case A: 0.45 / 0.12 = 3.75 rad/s before the 2.0 rad/s cap.
        positive = actuator_derivatives(
            self.state, VehicleCommand(1.0, 0.0, 0.0), self.parameters
        )
        negative = actuator_derivatives(
            self.state, VehicleCommand(-1.0, 0.0, 0.0), self.parameters
        )
        self.assertEqual(positive.steering_rate, 2.0)
        self.assertEqual(negative.steering_rate, -2.0)

    def test_motor_torque_builds_and_decays(self) -> None:
        buildup = actuator_derivatives(
            self.state, VehicleCommand(0.0, 0.5, 0.0), self.parameters
        )
        decay = actuator_derivatives(
            replace(self.state, motor_torque=0.03),
            VehicleCommand(0.0, 0.0, 0.0), self.parameters,
        )
        self.assertAlmostEqual(buildup.motor_torque_rate, 0.5)
        self.assertAlmostEqual(decay.motor_torque_rate, -0.2)

    def test_brake_torque_builds_and_decays(self) -> None:
        buildup = actuator_derivatives(
            self.state, VehicleCommand(0.0, 0.0, 0.4), self.parameters
        )
        decay = actuator_derivatives(
            replace(self.state, brake_torque=0.1),
            VehicleCommand(0.0, 0.0, 0.0), self.parameters,
        )
        self.assertAlmostEqual(buildup.brake_torque_rate, 1.0)
        self.assertAlmostEqual(decay.brake_torque_rate, -1.0)

    def test_brake_priority_preserves_residual_motor_torque(self) -> None:
        # Case B: brake cancels throttle target; residual 0.03 / 0.15 decays.
        state = replace(self.state, motor_torque=0.03)
        command = VehicleCommand(0.0, 1.0, 0.4)
        rates = actuator_derivatives(state, command, self.parameters)
        self.assertAlmostEqual(rates.motor_torque_rate, -0.2)
        self.assertAlmostEqual(rates.brake_torque_rate, 1.0)
        self.assertEqual(state.motor_torque, 0.03)
        self.assertEqual(command.throttle, 1.0)

    def test_invalid_state_is_rejected_without_mutation(self) -> None:
        state = replace(self.state, motor_torque=0.16)
        with self.assertRaisesRegex(ValueError, "motor_torque"):
            actuator_derivatives(state, VehicleCommand(0.0, 0.0, 0.0), self.parameters)
        self.assertEqual(state.motor_torque, 0.16)


if __name__ == "__main__":
    unittest.main()
