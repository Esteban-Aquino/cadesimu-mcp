"""Mains / single-phase generator transfer (ATS) for a three-phase home.

Power:   Medidor L1 L2 L3 N -> Q1 (4P) -> KM1 (4P) -> TG (house) L1 L2 L3 N
         GG L -> KA2 13-14 ("GG en marcha") -> KM2 poles 1, 3, 5 bridged; GG N -> KM2 pole 7
         KM2 outputs -> TG L1 L2 L3 N: on generator every house phase gets the generator
         phase. KM1 and KM2 are interlocked mechanically and electrically.
         TS Quincho hangs from TG L1 + N, so it is fed from mains or generator.
Control: KA1 phase relay watches the mains after Q1 (the "futuro" sensing cable).
         TT supply: KA1 13-14 -> KT1 (mains-return delay)
                    [KA1 21-22 || KM2 13-14 -> KT1 55-56] -> KA2 (generator start)
         Mains:     KT1 67-68 -> KM2 21-22 -> KM1
         Generator: KT2 (warm-up delay); KT2 67-68 -> KM1 21-22 -> KM2

Sequence: mains fails -> KA1 drops -> KT1 resets, KM1 drops, KA2 starts GG -> after KT2,
KM2 closes. Mains returns -> KA1 -> after KT1, KT1 55-56 releases KA2 -> GG stops, KM2
drops -> KM1 closes.

Geometry rules (validated in CADe_SIMU v4.2): every wire ends on a terminal, another wire
end or a junction; plain crossings do not connect; networks numbered 1..N.
"""

from __future__ import annotations

from ..model import Annotation, AtsSpec
from ..records import (
    auxiliary_contact_nc,
    auxiliary_contact_no,
    contactor_coil,
    control_return,
    control_supply,
    fit_to_frame,
    four_pole_contactor,
    four_pole_switch,
    junction,
    mechanical_interlock,
    on_delay_timer_coil,
    phase_monitoring_relay,
    pilot_lamp,
    rectangle,
    single_phase_source,
    text_label,
    three_phase_neutral_supply,
    timed_contact_nc,
    timed_contact_no,
    wire,
)
from ..writer import serialize_records

BOTTOM = 12  # control devices, lamps and 4-pole devices: lower terminals at y + 12

# Power column (mains) and generator column.
MAINS_X = 36  # L1; L2, L3, N at +6, +12, +18
GEN_X = 120  # GG L; GG N at +6; KM2 poles at 120..138
SUPPLY_Y = 30
SWITCH_Y = 42
CONTACTOR_Y = 96
LAMP_Y = 147
HOUSE_N_Y = 168
QUINCHO_X = 84
PHASE_RELAY = (66, 72)

# Control columns.
TT_SUPPLY = (165, 111)
TT_RETURN = (165, 180)
COL_KT1, COL_KA2, COL_KA2_HOLD = 174, 192, 204
COL_KM1 = 222
COL_KT2, COL_KM2 = 246, 264
GEN_RETURN_X = 270
TOP_Y, MID_Y, COIL_Y = 117, 135, 153


class _Builder:
    def __init__(self) -> None:
        self.records: list[str] = []
        self.nets: dict[str, int] = {}

    @property
    def i(self) -> int:
        return len(self.records)

    def net(self, name: str) -> int:
        return self.nets.setdefault(name, len(self.nets) + 1)

    def add(self, raw: str) -> None:
        self.records.append(raw)

    def wire(self, x1: int, y1: int, x2: int, y2: int, name: str) -> None:
        self.add(wire(self.i, x1, y1, x2, y2, self.net(name)))

    def path(self, name: str, *points: tuple[int, int]) -> None:
        for (x1, y1), (x2, y2) in zip(points, points[1:], strict=False):
            self.wire(x1, y1, x2, y2, name)

    def junction(self, x: int, y: int, name: str) -> None:
        self.add(junction(self.i, x, y, self.net(name)))


def _components(b: _Builder, s: AtsSpec) -> None:
    mx = MAINS_X
    b.add(three_phase_neutral_supply(b.i, mx, SUPPLY_Y))
    b.add(four_pole_switch(b.i, s.main_switch, mx, SWITCH_Y))
    b.add(phase_monitoring_relay(b.i, s.phase_relay, *PHASE_RELAY))
    b.add(four_pole_contactor(b.i, s.mains_contactor, mx, CONTACTOR_Y))
    b.add(single_phase_source(b.i, GEN_X, SUPPLY_Y, s.generator))
    b.add(auxiliary_contact_no(b.i, s.start_relay, GEN_X, SWITCH_Y,
                               b.net("gg_L"), b.net("gg_run_L")))
    b.add(four_pole_contactor(b.i, s.generator_contactor, GEN_X, CONTACTOR_Y))
    b.add(mechanical_interlock(b.i, s.mains_contactor, s.generator_contactor, 72, 102))
    for ref, x in (("H1", mx), ("H2", mx + 6), ("H3", mx + 12), ("H5", QUINCHO_X)):
        b.add(pilot_lamp(b.i, ref, x, LAMP_Y))

    # TT supply: KT1 and KA2.
    b.add(control_supply(b.i, *TT_SUPPLY))
    b.add(auxiliary_contact_no(b.i, s.phase_relay, COL_KT1, TOP_Y,
                               b.net("tt_L"), b.net("tt_kt1")))
    b.add(on_delay_timer_coil(b.i, s.return_timer, COL_KT1, COIL_Y, s.return_delay_seconds))
    b.add(auxiliary_contact_nc(b.i, s.phase_relay, COL_KA2, TOP_Y,
                               b.net("tt_L"), b.net("tt_ka2")))
    b.add(auxiliary_contact_no(b.i, s.generator_contactor, COL_KA2_HOLD, TOP_Y,
                               b.net("tt_L"), b.net("tt_hold")))
    b.add(timed_contact_nc(b.i, s.return_timer, COL_KA2_HOLD, MID_Y,
                           b.net("tt_hold"), b.net("tt_ka2")))
    b.add(contactor_coil(b.i, s.start_relay, COL_KA2, COIL_Y))
    b.add(control_return(b.i, *TT_RETURN))

    # Mains: KM1.
    b.add(timed_contact_no(b.i, s.return_timer, COL_KM1, TOP_Y,
                           b.net("q1_L1"), b.net("km1_a")))
    b.add(auxiliary_contact_nc(b.i, s.generator_contactor, COL_KM1, MID_Y,
                               b.net("km1_a"), b.net("km1_b")))
    b.add(contactor_coil(b.i, s.mains_contactor, COL_KM1, COIL_Y))

    # Generator: KT2 and KM2.
    b.add(on_delay_timer_coil(b.i, s.generator_timer, COL_KT2, COIL_Y,
                              s.generator_delay_seconds))
    b.add(timed_contact_no(b.i, s.generator_timer, COL_KM2, TOP_Y,
                           b.net("gg_run_L"), b.net("km2_a")))
    b.add(auxiliary_contact_nc(b.i, s.mains_contactor, COL_KM2, MID_Y,
                               b.net("km2_a"), b.net("km2_b")))
    b.add(contactor_coil(b.i, s.generator_contactor, COL_KM2, COIL_Y))


def _power_wiring(b: _Builder) -> None:
    mx = MAINS_X
    phases = ("L1", "L2", "L3", "N")
    xs = tuple(mx + 6 * k for k in range(4))
    out_y = CONTACTOR_Y + BOTTOM
    for x, ph in zip(xs, phases, strict=True):
        b.wire(x, SUPPLY_Y, x, SWITCH_Y, f"red_{ph}")
        b.wire(x, SWITCH_Y + BOTTOM, x, CONTACTOR_Y, f"q1_{ph}")
        end = HOUSE_N_Y if ph == "N" else LAMP_Y
        b.wire(x, out_y, x, end, f"tg_{ph}")

    # Mains sensing ("futuro" cable) to KA1: L1 L2 L3 on top, N below.
    rx, ry = PHASE_RELAY
    for k, tap_y in enumerate((60, 63, 66)):
        ph = phases[k]
        b.junction(xs[k], tap_y, f"q1_{ph}")
        b.path(f"q1_{ph}", (xs[k], tap_y), (rx + 6 * k, tap_y), (rx + 6 * k, ry))
    b.junction(xs[3], 69, "q1_N")
    b.path("q1_N", (xs[3], 69), (60, 69), (60, 90), (rx, 90), (rx, ry + BOTTOM))

    # Generator: GG L -> KA2 13-14 -> bridge on KM2 poles 1, 3, 5; GG N -> pole 7.
    gx = GEN_X
    b.wire(gx, SUPPLY_Y, gx, SWITCH_Y, "gg_L")
    b.wire(gx, SWITCH_Y + BOTTOM, gx, CONTACTOR_Y, "gg_run_L")
    b.junction(gx, 90, "gg_run_L")
    b.path("gg_run_L", (gx, 90), (gx + 6, 90))
    b.path("gg_run_L", (gx + 6, 90), (gx + 12, 90), (gx + 12, CONTACTOR_Y))
    b.junction(gx + 6, 90, "gg_run_L")
    b.wire(gx + 6, 90, gx + 6, CONTACTOR_Y, "gg_run_L")
    b.path("gg_N", (gx + 6, SUPPLY_Y), (gx + 6, 36), (gx + 18, 36), (gx + 18, CONTACTOR_Y))

    # KM2 outputs onto the house conductors (crossing, not touching, the other phases).
    for k, tap_y in enumerate((129, 123, 117, 111)):
        ph = phases[k]
        b.path(f"tg_{ph}", (gx + 6 * k, out_y), (gx + 6 * k, tap_y), (xs[k], tap_y))
        b.junction(xs[k], tap_y, f"tg_{ph}")

    # TG loads H1-H3 (one per phase) and TS Quincho H5 on L1 + N.
    b.junction(mx, 138, "tg_L1")
    b.path("tg_L1", (mx, 138), (QUINCHO_X, 138), (QUINCHO_X, LAMP_Y))
    for x in (*xs[:3], QUINCHO_X):
        b.wire(x, LAMP_Y + BOTTOM, x, HOUSE_N_Y, "tg_N")
    b.path("tg_N", (xs[0], HOUSE_N_Y), (xs[1], HOUSE_N_Y), (xs[2], HOUSE_N_Y),
           (xs[3], HOUSE_N_Y), (QUINCHO_X, HOUSE_N_Y))
    for x in xs[1:]:
        b.junction(x, HOUSE_N_Y, "tg_N")


def _control_wiring(b: _Builder) -> None:
    mx = MAINS_X
    # TT supply bus and return.
    sx, sy = TT_SUPPLY
    b.path("tt_L", (sx, sy), (COL_KT1, sy), (COL_KA2, sy), (COL_KA2_HOLD, sy))
    for x in (COL_KT1, COL_KA2):
        b.junction(x, sy, "tt_L")
    for x in (COL_KT1, COL_KA2, COL_KA2_HOLD):
        b.wire(x, sy, x, TOP_Y, "tt_L")
    b.wire(COL_KT1, TOP_Y + BOTTOM, COL_KT1, COIL_Y, "tt_kt1")
    b.wire(COL_KA2_HOLD, TOP_Y + BOTTOM, COL_KA2_HOLD, MID_Y, "tt_hold")
    merge_y = COIL_Y - 3
    b.wire(COL_KA2, TOP_Y + BOTTOM, COL_KA2, COIL_Y, "tt_ka2")
    b.path("tt_ka2", (COL_KA2_HOLD, MID_Y + BOTTOM), (COL_KA2_HOLD, merge_y), (COL_KA2, merge_y))
    b.junction(COL_KA2, merge_y, "tt_ka2")
    rx, ry = TT_RETURN
    for x in (COL_KT1, COL_KA2):
        b.wire(x, COIL_Y + BOTTOM, x, ry, "tt_N")
    b.path("tt_N", (rx, ry), (COL_KT1, ry), (COL_KA2, ry))
    b.junction(COL_KT1, ry, "tt_N")

    # Mains control: L1 after Q1 -> KT1 67-68 -> KM2 21-22 -> KM1 -> N after Q1.
    b.junction(mx, 57, "q1_L1")
    b.path("q1_L1", (mx, 57), (COL_KM1, 57), (COL_KM1, TOP_Y))
    b.wire(COL_KM1, TOP_Y + BOTTOM, COL_KM1, MID_Y, "km1_a")
    b.wire(COL_KM1, MID_Y + BOTTOM, COL_KM1, COIL_Y, "km1_b")
    b.junction(mx + 18, 93, "q1_N")
    b.path("q1_N", (COL_KM1, COIL_Y + BOTTOM), (COL_KM1, 183), (216, 183), (216, 93),
           (mx + 18, 93))

    # Generator control: GG L after KA2 -> KT2 and KT2 67-68 -> KM1 21-22 -> KM2 -> GG N.
    gx = GEN_X
    b.junction(gx, 60, "gg_run_L")
    b.path("gg_run_L", (gx, 60), (COL_KT2, 60), (COL_KT2, 111), (COL_KT2, COIL_Y))
    b.junction(COL_KT2, 111, "gg_run_L")
    b.path("gg_run_L", (COL_KT2, 111), (COL_KM2, 111), (COL_KM2, TOP_Y))
    b.wire(COL_KM2, TOP_Y + BOTTOM, COL_KM2, MID_Y, "km2_a")
    b.wire(COL_KM2, MID_Y + BOTTOM, COL_KM2, COIL_Y, "km2_b")
    b.junction(gx + 18, 84, "gg_N")
    b.path("gg_N", (gx + 18, 84), (GEN_RETURN_X, 84), (GEN_RETURN_X, 186), (COL_KM2, 186),
           (COL_KT2, 186))
    b.junction(COL_KM2, 186, "gg_N")
    for x in (COL_KT2, COL_KM2):
        b.wire(x, COIL_Y + BOTTOM, x, 186, "gg_N")


def _drawing(b: _Builder) -> None:
    boxes = ((24, 21, 60, 36), (108, 21, 147, 57), (18, 141, 63, 174), (69, 141, 96, 174),
             (156, 99, 276, 192))
    for box in boxes:
        b.add(rectangle(b.i, *box))
    labels = (("Medidor (acometida)", 63, 24), ("GG grupo monofasico", 150, 24),
              ("TG", 21, 177), ("TS Quincho", 69, 177), ("TT tablero de transferencia", 174, 188),
              ("4x10 mm2", 3, 132), ("2x10 mm2", 87, 132),
              ("Sensado de red", 81, 72), ("Q1: abrir = corte de red", 63, 45))
    for text, x, y in labels:
        b.add(text_label(b.i, Annotation(text=text, x=x, y=y)))


def build_ats_records(spec: AtsSpec) -> list[str]:
    b = _Builder()
    _components(b, spec)
    _power_wiring(b)
    _control_wiring(b)
    _drawing(b)
    return fit_to_frame(b.records)


def build_ats_single_phase_generator(spec: AtsSpec | None = None) -> str:
    """Build the mains / single-phase generator transfer as CADe_SIMU text."""
    spec = spec or AtsSpec()
    return serialize_records(build_ats_records(spec), spec.title)
