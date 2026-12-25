"""Signed external drag and rolling resistance checks."""

import unittest
from dataclasses import replace
from math import hypot, tanh

from self_driving_v2 import VehicleParameters, VehicleState
from self_driving_v2.resistance import resistance_forces
from self_driving_v2.tires import tire_forces


class ResistanceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.parameters = VehicleParameters.reference_configuration()
        self.state = VehicleState(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)

    def test_exact_rest_has_zero_resistance(self) -> None:
        result = resistance_forces(self.state, self.parameters)
        self.assertEqual((result.drag_x, result.drag_y, result.rolling_x),
                         (0.0, 0.0, 0.0))

    def test_five_metre_per_second_drag_reference(self) -> None:
        result = resistance_forces(
            replace(self.state, v_x=5.0), self.parameters
        )
        self.assertAlmostEqual(result.drag_x, -0.45)
        self.assertEqual(result.drag_y, 0.0)

    def test_planar_drag_opposes_signed_motion(self) -> None:
        state = replace(self.state, v_x=-3.0, v_y=4.0)
        result = resistance_forces(state, self.parameters)
        # 0.5 * 1.2 * 0.8 * 0.0375 * hypot(-3, 4) = 0.09.
        self.assertEqual(hypot(state.v_x, state.v_y), 5.0)
        self.assertAlmostEqual(result.drag_x, 0.27)
        self.assertAlmostEqual(result.drag_y, -0.36)
        self.assertLessEqual(state.v_x * result.drag_x + state.v_y * result.drag_y,
                             0.0)

    def test_rolling_resistance_is_signed_and_smoothed(self) -> None:
        for speed in (0.1, -0.1):
            with self.subTest(speed=speed):
                result = resistance_forces(
                    replace(self.state, v_x=speed), self.parameters
                )
                expected = -0.220725 * tanh(speed / 0.10)
                self.assertAlmostEqual(result.rolling_x, expected)
                self.assertLessEqual(speed * result.rolling_x, 0.0)
                self.assertLess(abs(result.rolling_x), 0.220725)
        fast = resistance_forces(
            replace(self.state, v_x=5.0), self.parameters
        )
        self.assertAlmostEqual(fast.rolling_x, -0.220725)

    def test_resistance_power_is_nonpositive_in_both_directions(self) -> None:
        for v_x, v_y in ((2.0, 1.0), (-2.0, -1.0), (0.0, 2.0)):
            with self.subTest(v_x=v_x, v_y=v_y):
                result = resistance_forces(
                    replace(self.state, v_x=v_x, v_y=v_y), self.parameters
                )
                drag_power = v_x * result.drag_x + v_y * result.drag_y
                rolling_power = v_x * result.rolling_x
                self.assertLessEqual(drag_power, 0.0)
                self.assertLessEqual(rolling_power, 0.0)

    def test_external_resistance_is_independent_of_tire_saturation(self) -> None:
        state = replace(self.state, v_x=5.0, motor_torque=0.15)
        no_grip = replace(
            self.parameters, front_friction=0.0, rear_friction=0.0
        )
        self.assertNotEqual(
            tire_forces(state, self.parameters).rear.longitudinal_force,
            tire_forces(state, no_grip).rear.longitudinal_force,
        )
        self.assertEqual(
            resistance_forces(state, self.parameters),
            resistance_forces(state, no_grip),
        )

    def test_derived_resistance_overflow_is_rejected(self) -> None:
        parameters = replace(
            self.parameters, air_density=1e308, drag_coefficient=1e308
        )
        with self.assertRaisesRegex(ValueError, "finite"):
            resistance_forces(replace(self.state, v_x=5.0), parameters)


if __name__ == "__main__":
    unittest.main()
