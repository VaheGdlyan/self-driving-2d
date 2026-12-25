"""Normalized vehicle commands; actuator response is defined separately."""

from dataclasses import dataclass, fields
from math import isfinite


@dataclass(frozen=True, slots=True)
class VehicleCommand:
    """Requested steering, throttle, and brake, all dimensionless."""

    steering: float  # [-1, 1]; positive requests counterclockwise steering
    throttle: float  # [0, 1]
    brake: float  # [0, 1]

    def __post_init__(self) -> None:
        for field in fields(self):
            if not isfinite(getattr(self, field.name)):
                raise ValueError(f"{field.name} must be finite")
        if not -1.0 <= self.steering <= 1.0:
            raise ValueError("steering must be within [-1, 1]")
        if not 0.0 <= self.throttle <= 1.0:
            raise ValueError("throttle must be within [0, 1]")
        if not 0.0 <= self.brake <= 1.0:
            raise ValueError("brake must be within [0, 1]")
