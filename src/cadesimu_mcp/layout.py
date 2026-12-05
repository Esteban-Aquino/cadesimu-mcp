from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class PowerLayout:
    """Coordinates for the validated three-phase power column."""

    x: int = 69
    y: int = 51
    phase_spacing: int = 6

    @property
    def phase_xs(self) -> tuple[int, int, int]:
        return (self.x, self.x + self.phase_spacing, self.x + 2 * self.phase_spacing)

    @property
    def protection_y(self) -> int:
        return self.y + 6

    @property
    def protection_bottom_y(self) -> int:
        return self.y + 27

    @property
    def contactor_y(self) -> int:
        return self.y + 36

    @property
    def contactor_bottom_y(self) -> int:
        return self.y + 48

    @property
    def overload_y(self) -> int:
        return self.y + 57

    @property
    def overload_bottom_y(self) -> int:
        return self.y + 69

    @property
    def motor_y(self) -> int:
        return self.y + 78


@dataclass(frozen=True, slots=True)
class ControlLayout:
    """Coordinates for the STOP/START and KM1 self-hold control column."""

    source_x: int = 150
    control_x: int = 171
    hold_x: int = 195
    source_y: int = 48
    overload_y: int = 78
    stop_y: int = 96
    start_y: int = 114
    coil_y: int = 132
    return_x: int = 153
    return_y: int = 147

    @property
    def protection_bottom_y(self) -> int:
        return self.source_y + 21

    @property
    def overload_bottom_y(self) -> int:
        return self.overload_y + 12

    @property
    def stop_bottom_y(self) -> int:
        return self.stop_y + 12

    @property
    def start_bottom_y(self) -> int:
        return self.start_y + 12

    @property
    def coil_bottom_y(self) -> int:
        return self.coil_y + 12

    @property
    def branch_top_y(self) -> int:
        return self.start_y - 3

    @property
    def branch_bottom_y(self) -> int:
        return self.start_y + 3

    @property
    def hold_join_y(self) -> int:
        return self.coil_y - 3


@dataclass(frozen=True, slots=True)
class ReversingLayout:
    """Coordinates for a reversing starter.

    Every wire must END on a terminal or on a junction: control devices have terminals at
    (x, y) and (x, y + 12). Phase-swap crossings are plain wire crossings with no endpoint
    at the crossing point, so they do not connect.
    """

    # power side
    x: int = 69
    y: int = 51
    phase_spacing: int = 6
    reverse_x: int = 111
    protection_y: int = 57
    protection_bottom_y: int = 78
    contactor_y: int = 99
    contactor_bottom_y: int = 111
    overload_y: int = 135
    overload_bottom_y: int = 147
    motor_y: int = 156
    # control side
    source_x: int = 150
    forward_x: int = 171
    forward_hold_x: int = 195
    reverse_x_control: int = 219
    reverse_hold_x: int = 243
    source_y: int = 48
    control_overload_y: int = 78
    stop_y: int = 96
    start_y: int = 114
    interlock_y: int = 132
    coil_y: int = 153
    return_x: int = 153
    return_y: int = 171

    def phase_xs(self, origin: int) -> tuple[int, int, int]:
        return (origin, origin + self.phase_spacing, origin + 2 * self.phase_spacing)


@dataclass(frozen=True, slots=True)
class StarDeltaLayout:
    """Coordinates for a star-delta starter (terminal rule: wires end on (x, y) / (x, y+12))."""

    # power side
    x: int = 69
    y: int = 51
    phase_spacing: int = 6
    protection_y: int = 57
    protection_bottom_y: int = 78
    line_contactor_y: int = 87
    line_contactor_bottom_y: int = 99
    overload_y: int = 108
    overload_bottom_y: int = 120
    motor_y: int = 141  # U1 V1 W1 on this row; W2 U2 V2 at motor_y + 24
    motor_bottom_offset: int = 24
    delta_x: int = 111
    delta_y: int = 147
    star_y: int = 192
    # control side
    source_x: int = 150
    control_x: int = 171
    hold_x: int = 195
    timer_x: int = 219
    star_x: int = 243
    delta_x_control: int = 267
    source_y: int = 48
    control_overload_y: int = 78
    stop_y: int = 96
    start_y: int = 114
    bus_y: int = 129
    timed_contact_y: int = 135
    interlock_y: int = 153
    coil_y: int = 171
    return_x: int = 153
    return_y: int = 192

    def phase_xs(self, origin: int) -> tuple[int, int, int]:
        return (origin, origin + self.phase_spacing, origin + 2 * self.phase_spacing)


@dataclass(frozen=True, slots=True)
class SinglePhaseLightingLayout:
    """Coordinates for a vertical L/N/PE protection and lamp circuit."""

    x: int = 90
    source_y: int = 45
    main_breaker_y: int = 54
    residual_device_y: int = 81
    branch_breaker_y: int = 105
    switch_y: int = 138
    lamp_y: int = 159
    pole_spacing: int = 6

    @property
    def phase_x(self) -> int:
        return self.x

    @property
    def neutral_x(self) -> int:
        return self.x + self.pole_spacing

    @property
    def pe_x(self) -> int:
        return self.x + 2 * self.pole_spacing

    @property
    def main_breaker_bottom_y(self) -> int:
        return self.main_breaker_y + 21

    @property
    def residual_device_bottom_y(self) -> int:
        return self.residual_device_y + 18

    @property
    def branch_breaker_bottom_y(self) -> int:
        return self.branch_breaker_y + 21

    @property
    def switch_bottom_y(self) -> int:
        return self.switch_y + 12

    @property
    def lamp_bottom_y(self) -> int:
        return self.lamp_y + 12
