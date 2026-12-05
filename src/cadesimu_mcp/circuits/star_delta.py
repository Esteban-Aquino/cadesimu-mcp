"""Star-delta starter: KM1 line, KM2 star, KM3 delta, KT1 on-delay timer.

Power:   L1 L2 L3 -> QF1 -> KM1 -> FR1 -> U1 V1 W1
         KM3 (delta): U1-conductor -> W2, V1 -> U2, W1 -> V2
         KM2 (star):  W2, U2, V2 shorted together
Control: QF1 aux -> FR1 95-96 -> S0 -> [S1 || KM1 13-14] -> run bus
           run bus -> KM1 A1-A2
           run bus -> KT1 A1-A2
           run bus -> KT1 55-56 -> KM3 21-22 -> KM2 A1-A2   (star until the delay ends)
           run bus -> KT1 67-68 -> KM2 21-22 -> KM3 A1-A2   (delta after KM2 has dropped)

Geometry rules (validated in CADe_SIMU v4.2): every wire ends on a terminal, another wire
end or a junction; plain crossings with no endpoint at the crossing do not connect.
"""

from __future__ import annotations

from ..layout import StarDeltaLayout
from ..model import StarDeltaSpec
from ..records import (
    auxiliary_contact_nc,
    auxiliary_contact_no,
    contactor_coil,
    control_return,
    control_supply,
    junction,
    motor_protection,
    on_delay_timer_coil,
    overload_auxiliary,
    power_contactor,
    protection_auxiliary,
    pushbutton_nc,
    pushbutton_no,
    star_delta_motor,
    thermal_overload_power,
    three_phase_supply,
    timed_contact_nc,
    timed_contact_no,
    wire,
)
from ..writer import serialize_records

SUPPLY_NETS = (1, 2, 3)
AFTER_PROTECTION_NETS = (4, 5, 6)
AFTER_LINE_NETS = (7, 8, 9)
WINDING_START_NETS = (10, 11, 12)  # U1, V1, W1 conductors (also KM3 inputs)
WINDING_END_NETS = (16, 17, 25)  # W2, U2, V2 conductors (KM3 outputs, KM2 inputs)
STAR_POINT_NET = 26  # nets kept contiguous 1..26

SUPPLY_NET = 13
AFTER_PROTECTION_NET = 14
AFTER_OVERLOAD_NET = 15
BEFORE_START_NET = 20
RUN_NET = 19
STAR_TIMED_NET = 21
STAR_COIL_NET = 22
DELTA_TIMED_NET = 23
DELTA_COIL_NET = 24
RETURN_NET = 18

BOTTOM = 12  # control devices: terminals at (x, y) and (x, y + 12)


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


def _power_components(b: _Builder, spec: StarDeltaSpec, lay: StarDeltaLayout) -> None:
    b.add(three_phase_supply(b.next_index, lay.x, lay.y))
    b.add(motor_protection(b.next_index, spec.protection, lay.x, lay.protection_y))
    b.add(power_contactor(b.next_index, spec.line_contactor, lay.x, lay.line_contactor_y))
    b.add(thermal_overload_power(b.next_index, spec.overload, lay.x, lay.overload_y))
    b.add(star_delta_motor(b.next_index, spec.motor, lay.x, lay.motor_y))
    b.add(power_contactor(b.next_index, spec.delta_contactor, lay.delta_x, lay.delta_y))
    b.add(power_contactor(b.next_index, spec.star_contactor, lay.x, lay.star_y))


def _power_wiring(b: _Builder, lay: StarDeltaLayout) -> None:
    main = lay.phase_xs(lay.x)
    delta = lay.phase_xs(lay.delta_x)
    motor_bottom_y = lay.motor_y + lay.motor_bottom_offset
    delta_bottom_y = lay.delta_y + BOTTOM

    for x, net in zip(main, SUPPLY_NETS, strict=True):
        b.wire(x, lay.y, x, lay.protection_y, net)
    for x, net in zip(main, AFTER_PROTECTION_NETS, strict=True):
        b.wire(x, lay.protection_bottom_y, x, lay.line_contactor_y, net)
    for x, net in zip(main, AFTER_LINE_NETS, strict=True):
        b.wire(x, lay.line_contactor_bottom_y, x, lay.overload_y, net)

    # FR1 -> U1 V1 W1, with taps to KM3 inputs (L1 -> pole 1, L2 -> pole 2, L3 -> pole 3).
    tap_ys = tuple(lay.overload_bottom_y + offset for offset in (15, 9, 3))
    for x, dx, tap_y, net in zip(main, delta, tap_ys, WINDING_START_NETS, strict=True):
        b.wire(x, lay.overload_bottom_y, x, lay.motor_y, net)
        b.wire(x, tap_y, dx, tap_y, net)
        b.junction(x, tap_y, net)
        b.wire(dx, tap_y, dx, lay.delta_y, net)

    # W2 U2 V2 -> KM2 inputs; KM3 outputs close the delta: pole 1 -> W2, 2 -> U2, 3 -> V2.
    for x, dx, drop, net in zip(main, delta, (12, 18, 24), WINDING_END_NETS, strict=True):
        join_y = delta_bottom_y + drop
        b.wire(x, motor_bottom_y, x, lay.star_y, net)
        b.wire(dx, delta_bottom_y, dx, join_y, net)
        b.wire(dx, join_y, x, join_y, net)
        b.junction(x, join_y, net)

    # KM2 outputs bridged: the star point.
    star_bottom_y = lay.star_y + BOTTOM
    b.wire(main[0], star_bottom_y, main[1], star_bottom_y, STAR_POINT_NET)
    b.wire(main[1], star_bottom_y, main[2], star_bottom_y, STAR_POINT_NET)


def _control_components(b: _Builder, spec: StarDeltaSpec, lay: StarDeltaLayout) -> None:
    cx = lay.control_x
    b.add(protection_auxiliary(b.next_index, spec.protection, cx, lay.source_y))
    b.add(overload_auxiliary(b.next_index, spec.overload, cx, lay.control_overload_y))
    b.add(pushbutton_nc(b.next_index, spec.stop_button, cx, lay.stop_y))
    b.add(pushbutton_no(b.next_index, spec.start_button, cx, lay.start_y,
                        BEFORE_START_NET, RUN_NET))
    b.add(auxiliary_contact_no(b.next_index, spec.line_contactor, lay.hold_x, lay.start_y,
                               BEFORE_START_NET, RUN_NET))
    b.add(contactor_coil(b.next_index, spec.line_contactor, cx, lay.coil_y))
    b.add(on_delay_timer_coil(b.next_index, spec.timer, lay.timer_x, lay.coil_y,
                              spec.delay_seconds))
    # star branch
    b.add(timed_contact_nc(b.next_index, spec.timer, lay.star_x, lay.timed_contact_y,
                           RUN_NET, STAR_TIMED_NET))
    b.add(auxiliary_contact_nc(b.next_index, spec.delta_contactor, lay.star_x, lay.interlock_y,
                               STAR_TIMED_NET, STAR_COIL_NET))
    b.add(contactor_coil(b.next_index, spec.star_contactor, lay.star_x, lay.coil_y))
    # delta branch
    b.add(timed_contact_no(b.next_index, spec.timer, lay.delta_x_control, lay.timed_contact_y,
                           RUN_NET, DELTA_TIMED_NET))
    b.add(auxiliary_contact_nc(b.next_index, spec.star_contactor, lay.delta_x_control,
                               lay.interlock_y, DELTA_TIMED_NET, DELTA_COIL_NET))
    b.add(contactor_coil(b.next_index, spec.delta_contactor, lay.delta_x_control, lay.coil_y))
    b.add(control_supply(b.next_index, lay.source_x, lay.source_y))
    b.add(control_return(b.next_index, lay.return_x, lay.return_y))


def _control_wiring(b: _Builder, lay: StarDeltaLayout) -> None:
    cx = lay.control_x
    b.wire(lay.source_x, lay.source_y, cx, lay.source_y, SUPPLY_NET)
    b.wire(cx, lay.source_y + 21, cx, lay.control_overload_y, AFTER_PROTECTION_NET)
    b.wire(cx, lay.control_overload_y + BOTTOM, cx, lay.stop_y, AFTER_OVERLOAD_NET)

    # S0 -> S1, with a tap to the top of the KM1 self-hold contact.
    feed_y = lay.start_y - 3
    b.wire(cx, lay.stop_y + BOTTOM, cx, lay.start_y, BEFORE_START_NET)
    b.junction(cx, feed_y, BEFORE_START_NET)
    b.wire(cx, feed_y, lay.hold_x, feed_y, BEFORE_START_NET)
    b.wire(lay.hold_x, feed_y, lay.hold_x, lay.start_y, BEFORE_START_NET)

    # Run bus after S1 / KM1 13-14, feeding the four branches.
    b.wire(cx, lay.start_y + BOTTOM, cx, lay.coil_y, RUN_NET)
    b.junction(cx, lay.bus_y, RUN_NET)
    b.wire(lay.hold_x, lay.start_y + BOTTOM, lay.hold_x, lay.bus_y, RUN_NET)
    previous = cx
    for x in (lay.hold_x, lay.timer_x, lay.star_x, lay.delta_x_control):
        b.wire(previous, lay.bus_y, x, lay.bus_y, RUN_NET)
        if x != lay.delta_x_control:
            b.junction(x, lay.bus_y, RUN_NET)
        previous = x
    b.wire(lay.timer_x, lay.bus_y, lay.timer_x, lay.coil_y, RUN_NET)

    for x, timed_net, coil_net in (
        (lay.star_x, STAR_TIMED_NET, STAR_COIL_NET),
        (lay.delta_x_control, DELTA_TIMED_NET, DELTA_COIL_NET),
    ):
        b.wire(x, lay.bus_y, x, lay.timed_contact_y, RUN_NET)
        b.wire(x, lay.timed_contact_y + BOTTOM, x, lay.interlock_y, timed_net)
        b.wire(x, lay.interlock_y + BOTTOM, x, lay.coil_y, coil_net)

    # Coils -> return.
    for x in (cx, lay.timer_x, lay.star_x, lay.delta_x_control):
        b.wire(x, lay.coil_y + BOTTOM, x, lay.return_y, RETURN_NET)
    b.wire(lay.return_x, lay.return_y, lay.delta_x_control, lay.return_y, RETURN_NET)
    for x in (cx, lay.timer_x, lay.star_x):
        b.junction(x, lay.return_y, RETURN_NET)


def build_star_delta_records(spec: StarDeltaSpec, layout: StarDeltaLayout) -> list[str]:
    b = _Builder()
    _power_components(b, spec, layout)
    _control_components(b, spec, layout)
    _power_wiring(b, layout)
    _control_wiring(b, layout)
    return b.records


def build_star_delta_starter(
    spec: StarDeltaSpec | None = None,
    layout: StarDeltaLayout | None = None,
) -> str:
    """Build a star-delta starter (power + timed control) as CADe_SIMU text."""
    spec = spec or StarDeltaSpec()
    layout = layout or StarDeltaLayout()
    return serialize_records(build_star_delta_records(spec, layout), spec.title)
