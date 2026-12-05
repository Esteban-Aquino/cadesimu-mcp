"""Typical single-phase ATS kit supplied with small generators (validated 2026-12-04).

One contactor with 2 NO + 2 NC main poles (e.g. CJX2-2508) and a 220 V relay:
Power:  RED L -> S1 (simulates the mains failure) -> KM1 1-2 (NO) -> load L
        RED N -> KM1 3-4 (NO) -> load N
        GG L -> KA2 13-14 ("GG running") -> KM1 R1-R2 (NC) -> load L
        GG N -> KM1 R3-R4 (NC) -> load N
Control: KM1 and KA1 coils between RED L (after S1) and RED N.
Start:   12 V (generator battery) -> KA1 21-22 (NC) -> KA2 (generator start input).
The kit has no delays: it returns to mains as soon as the mains is back.
"""

from __future__ import annotations

from ..model import Annotation, AtsKitSpec
from ..records import (
    auxiliary_contact_nc,
    auxiliary_contact_no,
    contactor_coil,
    control_return,
    control_supply,
    fit_to_frame,
    maintained_switch_no,
    pilot_lamp,
    rectangle,
    single_phase_source,
    text_label,
)
from ..writer import serialize_records
from .ats import _Builder


def _components(b: _Builder, s: AtsKitSpec) -> None:
    km = s.contactor
    b.add(single_phase_source(b.i, 36, 30, "RED"))  # L (36,30)  N (42,30)
    b.add(maintained_switch_no(b.i, s.mains_switch, 36, 42, b.net("red_L"), b.net("ats_L")))
    b.add(single_phase_source(b.i, 90, 30, "GG"))  # L (90,30)  N (96,30)
    b.add(auxiliary_contact_no(b.i, s.start_relay, 90, 42, b.net("gg_L"), b.net("gg_run_L")))
    b.add(auxiliary_contact_no(b.i, km, 36, 96, b.net("ats_L"), b.net("carga_L"),
                               terminals=("1", "2")))
    b.add(auxiliary_contact_no(b.i, km, 54, 96, b.net("red_N"), b.net("carga_N"),
                               terminals=("3", "4")))
    b.add(auxiliary_contact_nc(b.i, km, 90, 96, b.net("gg_run_L"), b.net("carga_L"),
                               terminals=("R1", "R2")))
    b.add(auxiliary_contact_nc(b.i, km, 108, 96, b.net("gg_N"), b.net("carga_N"),
                               terminals=("R3", "R4")))
    b.add(contactor_coil(b.i, km, 150, 84))
    b.add(contactor_coil(b.i, s.sense_relay, 168, 84))
    b.add(pilot_lamp(b.i, s.load_lamp, 36, 138))
    b.add(control_supply(b.i, 198, 72))
    b.add(auxiliary_contact_nc(b.i, s.sense_relay, 210, 84, b.net("bat_12V"),
                               b.net("arranque")))
    b.add(contactor_coil(b.i, s.start_relay, 210, 102))
    b.add(control_return(b.i, 198, 120))


def _wiring(b: _Builder) -> None:
    b.wire(36, 30, 36, 42, "red_L")
    b.wire(36, 54, 36, 96, "ats_L")
    b.path("red_N", (42, 30), (42, 36), (54, 36), (54, 96))
    b.wire(90, 30, 90, 42, "gg_L")
    b.wire(90, 54, 90, 96, "gg_run_L")
    b.path("gg_N", (96, 30), (96, 36), (108, 36), (108, 96))
    # Load: both sources meet at the contactor outputs.
    b.path("carga_L", (90, 108), (90, 120), (36, 120))
    b.wire(36, 108, 36, 120, "carga_L")
    b.wire(36, 120, 36, 138, "carga_L")
    b.junction(36, 120, "carga_L")
    b.wire(54, 108, 54, 126, "carga_N")
    b.path("carga_N", (108, 108), (108, 126), (54, 126))
    b.junction(54, 126, "carga_N")
    b.path("carga_N", (54, 126), (54, 156), (36, 156), (36, 150))
    # KM1 and KA1 coils on the mains, after S1.
    b.junction(36, 66, "ats_L")
    b.path("ats_L", (36, 66), (150, 66), (168, 66), (168, 84))
    b.junction(150, 66, "ats_L")
    b.wire(150, 66, 150, 84, "ats_L")
    b.junction(54, 60, "red_N")
    b.path("red_N", (54, 60), (180, 60), (180, 102), (168, 102), (150, 102), (150, 96))
    b.junction(168, 102, "red_N")
    b.wire(168, 96, 168, 102, "red_N")
    # Generator start order (12 V from its battery).
    b.path("bat_12V", (198, 72), (210, 72), (210, 84))
    b.wire(210, 96, 210, 102, "arranque")
    b.path("bat_0V", (210, 114), (210, 120), (198, 120))


def _drawing(b: _Builder, s: AtsKitSpec) -> None:
    for box in ((24, 21, 51, 36), (78, 21, 117, 57), (21, 57, 222, 117), (21, 135, 63, 159)):
        b.add(rectangle(b.i, *box))
    km, ka1, ka2 = s.contactor, s.sense_relay, s.start_relay
    labels = (
        ("Red (acometida)", 54, 24),
        ("GG grupo monofasico", 120, 24),
        (f"{s.mains_switch}: abrir = corte de red", 45, 45),
        (f"Tablero ATS del kit: {km} CJX2-2508 + rele {ka1} 220V", 123, 51),
        (f"{km} 1-2 / 3-4 (NA) = red", 120, 123),
        (f"{km} R1-R2 / R3-R4 (NC) = GG", 120, 129),
        (f"{ka2} = arranque del GG (12 V)", 186, 126),
        ("Carga (casa)", 24, 162),
    )
    for text, x, y in labels:
        b.add(text_label(b.i, Annotation(text=text, x=x, y=y)))


def build_ats_kit_records(spec: AtsKitSpec) -> list[str]:
    b = _Builder()
    _components(b, spec)
    _wiring(b)
    _drawing(b, spec)
    return fit_to_frame(b.records)


def build_ats_kit_single_phase(spec: AtsKitSpec | None = None) -> str:
    """Build the typical single-phase generator ATS kit as CADe_SIMU text."""
    spec = spec or AtsKitSpec()
    return serialize_records(build_ats_kit_records(spec), spec.title)
