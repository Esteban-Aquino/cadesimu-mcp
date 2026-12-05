"""Reversing starter: KM1 forward / KM2 reverse with electrical interlock.

Power:   L1 L2 L3 -> QF1 -> KM1 (straight) | KM2 (L1 <-> L3 swapped) -> FR1 -> M1
Control: QF1 aux -> FR1 95-96 -> S0 -> [S1 || KM1 13-14] -> KM2 21-22 -> KM1 A1-A2
                                    -> [S2 || KM2 13-14] -> KM1 21-22 -> KM2 A1-A2

Geometry rule (validated in Gate D): every wire ends exactly on a terminal or a junction.
"""

from __future__ import annotations

from ..layout import ReversingLayout
from ..model import ReversingStarterSpec
from ..records import (
    auxiliary_contact_nc,
    auxiliary_contact_no,
    contactor_coil,
    control_return,
    control_supply,
    junction,
    motor_protection,
    overload_auxiliary,
    power_contactor,
    protection_auxiliary,
    pushbutton_nc,
    pushbutton_no,
    thermal_overload_power,
    three_phase_motor,
    three_phase_supply,
    wire,
)
from ..writer import serialize_records

# Power networks: one per electrical conductor (all segments of a conductor share it).
SUPPLY_NETS = (1, 2, 3)
LINE_NETS = (4, 5, 6)  # QF1 outputs, feeding both contactors
LOAD_NETS = (7, 8, 9)  # contactor outputs merged into FR1 inputs
MOTOR_NETS = (10, 11, 12)

# Control networks.
SUPPLY_NET = 13
AFTER_PROTECTION_NET = 14
AFTER_OVERLOAD_NET = 15
BEFORE_START_NET = 20
FORWARD_HOLD_NET = 19
FORWARD_COIL_NET = 21
REVERSE_HOLD_NET = 22
REVERSE_COIL_NET = 23
RETURN_NET = 18


class _Builder:
    def __init__(self) -> None:
        self.records: list[str] = []

    @property
    def next_index(self) -> int:
        return len(self.records)

    def add(self, raw: str) -> None:
        self.records.append(raw)

    def wire(self, x1: int, y1: int, x2: int, y2: int, network: int) -> None:
        self.add(wire(self.next_index, x1, y1, x2, y2, network))

    def junction(self, x: int, y: int, network: int) -> None:
        self.add(junction(self.next_index, x, y, network))


def _power_components(b: _Builder, spec: ReversingStarterSpec, lay: ReversingLayout) -> None:
    b.add(three_phase_supply(b.next_index, lay.x, lay.y))
    b.add(motor_protection(b.next_index, spec.protection, lay.x, lay.protection_y))
    b.add(power_contactor(b.next_index, spec.forward_contactor, lay.x, lay.contactor_y))
    b.add(power_contactor(b.next_index, spec.reverse_contactor, lay.reverse_x, lay.contactor_y))
    b.add(thermal_overload_power(b.next_index, spec.overload, lay.x, lay.overload_y))
    b.add(three_phase_motor(b.next_index, spec.motor, lay.x, lay.motor_y))


def _power_wiring(b: _Builder, lay: ReversingLayout) -> None:
    main = lay.phase_xs(lay.x)
    rev = lay.phase_xs(lay.reverse_x)

    for x, net in zip(main, SUPPLY_NETS, strict=True):
        b.wire(x, lay.y, x, lay.protection_y, net)

    # QF1 -> KM1 inputs, with taps to KM2 inputs (straight: L1->1, L2->3, L3->5).
    # Taps run at different heights so that each horizontal only crosses, never ends on,
    # the other phases' verticals.
    tap_ys = tuple(lay.protection_bottom_y + offset for offset in (15, 9, 3))
    for x, rx, tap_y, net in zip(main, rev, tap_ys, LINE_NETS, strict=True):
        b.wire(x, lay.protection_bottom_y, x, lay.contactor_y, net)
        b.wire(x, tap_y, rx, tap_y, net)
        b.junction(x, tap_y, net)
        b.wire(rx, tap_y, rx, lay.contactor_y, net)

    # KM1 outputs straight to FR1; KM2 outputs swapped L1 <-> L3 onto the same conductors.
    for x, net in zip(main, LOAD_NETS, strict=True):
        b.wire(x, lay.contactor_bottom_y, x, lay.overload_y, net)
    swap = ((rev[0], main[2], 6, LOAD_NETS[2]), (rev[1], main[1], 12, LOAD_NETS[1]),
            (rev[2], main[0], 18, LOAD_NETS[0]))
    for rx, target_x, drop, net in swap:
        join_y = lay.contactor_bottom_y + drop
        b.wire(rx, lay.contactor_bottom_y, rx, join_y, net)
        b.wire(rx, join_y, target_x, join_y, net)
        b.junction(target_x, join_y, net)

    for x, net in zip(main, MOTOR_NETS, strict=True):
        b.wire(x, lay.overload_bottom_y, x, lay.motor_y, net)


def _control_components(b: _Builder, spec: ReversingStarterSpec, lay: ReversingLayout) -> None:
    fx, rx = lay.forward_x, lay.reverse_x_control
    b.add(protection_auxiliary(b.next_index, spec.protection, fx, lay.source_y))
    b.add(overload_auxiliary(b.next_index, spec.overload, fx, lay.control_overload_y))
    b.add(pushbutton_nc(b.next_index, spec.stop_button, fx, lay.stop_y))
    # forward branch
    b.add(pushbutton_no(b.next_index, spec.forward_button, fx, lay.start_y,
                        BEFORE_START_NET, FORWARD_HOLD_NET))
    b.add(auxiliary_contact_nc(b.next_index, spec.reverse_contactor, fx, lay.interlock_y,
                               FORWARD_HOLD_NET, FORWARD_COIL_NET))
    b.add(contactor_coil(b.next_index, spec.forward_contactor, fx, lay.coil_y))
    b.add(auxiliary_contact_no(b.next_index, spec.forward_contactor, lay.forward_hold_x,
                               lay.start_y, BEFORE_START_NET, FORWARD_HOLD_NET))
    # reverse branch
    b.add(pushbutton_no(b.next_index, spec.reverse_button, rx, lay.start_y,
                        BEFORE_START_NET, REVERSE_HOLD_NET))
    b.add(auxiliary_contact_nc(b.next_index, spec.forward_contactor, rx, lay.interlock_y,
                               REVERSE_HOLD_NET, REVERSE_COIL_NET))
    b.add(contactor_coil(b.next_index, spec.reverse_contactor, rx, lay.coil_y))
    b.add(auxiliary_contact_no(b.next_index, spec.reverse_contactor, lay.reverse_hold_x,
                               lay.start_y, BEFORE_START_NET, REVERSE_HOLD_NET))
    b.add(control_supply(b.next_index, lay.source_x, lay.source_y))
    b.add(control_return(b.next_index, lay.return_x, lay.return_y))


def _control_wiring(b: _Builder, lay: ReversingLayout) -> None:
    fx, rx = lay.forward_x, lay.reverse_x_control
    bottom = 12
    b.wire(lay.source_x, lay.source_y, fx, lay.source_y, SUPPLY_NET)
    b.wire(fx, lay.source_y + 21, fx, lay.control_overload_y, AFTER_PROTECTION_NET)
    b.wire(fx, lay.control_overload_y + bottom, fx, lay.stop_y, AFTER_OVERLOAD_NET)
    b.wire(fx, lay.stop_y + bottom, fx, lay.start_y, BEFORE_START_NET)

    # Distribution bus after STOP, feeding S1, KM1 13, S2 and KM2 13 tops.
    bus_y = lay.start_y - 3
    b.junction(fx, bus_y, BEFORE_START_NET)
    previous = fx
    for x in (lay.forward_hold_x, rx, lay.reverse_hold_x):
        b.wire(previous, bus_y, x, bus_y, BEFORE_START_NET)
        b.wire(x, bus_y, x, lay.start_y, BEFORE_START_NET)
        if x != lay.reverse_hold_x:
            b.junction(x, bus_y, BEFORE_START_NET)
        previous = x

    join_y = lay.interlock_y - 3
    for column, hold_x, hold_net, coil_net in (
        (fx, lay.forward_hold_x, FORWARD_HOLD_NET, FORWARD_COIL_NET),
        (rx, lay.reverse_hold_x, REVERSE_HOLD_NET, REVERSE_COIL_NET),
    ):
        b.wire(column, lay.start_y + bottom, column, lay.interlock_y, hold_net)
        b.wire(hold_x, lay.start_y + bottom, hold_x, join_y, hold_net)
        b.wire(hold_x, join_y, column, join_y, hold_net)
        b.junction(column, join_y, hold_net)
        b.wire(column, lay.interlock_y + bottom, column, lay.coil_y, coil_net)
        b.wire(column, lay.coil_y + bottom, column, lay.return_y, RETURN_NET)

    b.wire(lay.return_x, lay.return_y, rx, lay.return_y, RETURN_NET)
    b.junction(fx, lay.return_y, RETURN_NET)


def build_reversing_starter_records(
    spec: ReversingStarterSpec,
    layout: ReversingLayout,
) -> list[str]:
    b = _Builder()
    _power_components(b, spec, layout)
    _control_components(b, spec, layout)
    _power_wiring(b, layout)
    _control_wiring(b, layout)
    return b.records


def build_reversing_starter(
    spec: ReversingStarterSpec | None = None,
    layout: ReversingLayout | None = None,
) -> str:
    """Build a reversing starter (power + interlocked control) as CADe_SIMU text."""
    spec = spec or ReversingStarterSpec()
    layout = layout or ReversingLayout()
    return serialize_records(build_reversing_starter_records(spec, layout), spec.title)
