"""External body-frame drag and rolling resistance, separate from tires."""

from dataclasses import dataclass
from math import hypot, isfinite, tanh

from .parameters import VehicleParameters
from .state import VehicleState


@dataclass(frozen=True, slots=True)
class ResistanceForces:
    """Signed external body-frame force components, N."""

    drag_x: float
    drag_y: float
    rolling_x: float


def resistance_forces(
    state: VehicleState, parameters: VehicleParameters
) -> ResistanceForces:
    """Compute still-air planar drag and smoothed longitudinal road load."""
    state.validate(parameters)
    speed = hypot(state.v_x, state.v_y)
    drag_scale = -0.5 * parameters.air_density * parameters.drag_coefficient * parameters.drag_area * speed
    forces = ResistanceForces(
        drag_x=drag_scale * state.v_x,
        drag_y=drag_scale * state.v_y,
        rolling_x=(
            -parameters.rolling_coefficient
            * parameters.mass
            * parameters.gravity
            * tanh(state.v_x / parameters.rolling_smoothing_speed)
        ),
    )
    if not all(isfinite(value) for value in (
        forces.drag_x, forces.drag_y, forces.rolling_x,
    )):
        raise ValueError("resistance force must be finite")
    return forces
