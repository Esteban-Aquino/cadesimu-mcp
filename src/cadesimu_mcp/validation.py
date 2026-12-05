from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True, slots=True)
class ValidationStatus:
    """Manual validation state against the user's CADe_SIMU installation."""

    power_layout_opened: bool = True
    annotations_rendered: bool = True
    control_layout_opened: bool = True
    # Gate D passed in CADe_SIMU v4.2 on 2026-12-04: START latches, STOP and FR1 trip stop it.
    control_simulation_passed: bool = True

    def as_dict(self) -> dict[str, bool]:
        return asdict(self)


VALIDATION_STATUS = ValidationStatus()
