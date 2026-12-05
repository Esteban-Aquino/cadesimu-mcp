from __future__ import annotations

from mcp.server import MCPServer

from .codec import CadDocument
from .components import TYPE_CODES, type_name
from .generator import (
    AtsKitSpec,
    AtsSpec,
    DirectStarterSpec,
    PowerCircuitSpec,
    ReversingStarterSpec,
    SinglePhaseLightingSpec,
    StarDeltaSpec,
    build_ats_kit_single_phase,
    build_ats_single_phase_generator,
    build_direct_starter_reference_clone,
    build_direct_starter_with_control,
    build_reversing_starter,
    build_single_phase_lighting_circuit,
    build_star_delta_starter,
    build_three_phase_power_circuit,
)
from .validation import VALIDATION_STATUS

mcp = MCPServer("cadesimu")


@mcp.tool()
def inspect_cad_text(cad_text: str) -> dict[str, object]:
    """Parse CADe_SIMU text and return a non-destructive component summary."""
    doc = CadDocument.parse(cad_text)
    records = doc.summary()
    for record in records:
        record["type_name"] = type_name(int(record["type_code"]))
    return {
        "record_count": len(records),
        "has_trailer": bool(doc.trailer),
        "records": records,
    }


@mcp.tool()
def roundtrip_cad_text(cad_text: str) -> dict[str, object]:
    """Check whether the parser can reconstruct a CADe_SIMU document exactly."""
    doc = CadDocument.parse(cad_text)
    rebuilt = doc.dumps()
    result: dict[str, object] = {
        "exact": rebuilt == cad_text,
        "record_count": len(doc.records),
    }
    if rebuilt != cad_text:
        result["rebuilt"] = rebuilt
    return result


@mcp.tool()
def known_type_codes() -> dict[str, str]:
    """Return observed CADe_SIMU component type-code mappings."""
    return {str(code): name for code, name in sorted(TYPE_CODES.items())}


@mcp.tool()
def validation_status() -> dict[str, bool]:
    """Return the current manual validation state against CADe_SIMU."""
    return VALIDATION_STATUS.as_dict()


@mcp.tool()
def generate_three_phase_power_circuit(
    protection: str = "QF1",
    contactor: str = "KM1",
    overload: str = "FR1",
    motor: str = "M1",
    title: str = "Auralis Power",
    include_explanations: bool = True,
) -> dict[str, object]:
    """Generate the validated CADe_SIMU power side of a direct starter."""
    cad_text = build_three_phase_power_circuit(
        PowerCircuitSpec(
            protection=protection,
            contactor=contactor,
            overload=overload,
            motor=motor,
            title=title,
            include_explanations=include_explanations,
        )
    )
    return {
        "validation": VALIDATION_STATUS.as_dict(),
        "record_count": len(CadDocument.parse(cad_text).records),
        "cad_text": cad_text,
    }


@mcp.tool()
def generate_direct_starter_with_control(
    protection: str = "QF1",
    contactor: str = "KM1",
    overload: str = "FR1",
    motor: str = "M1",
    stop_button: str = "S0",
    start_button: str = "S1",
    title: str = "Auralis Direct Starter",
    include_explanations: bool = True,
) -> dict[str, object]:
    """Generate power + STOP/START control + KM1 self-hold synthetically."""
    cad_text = build_direct_starter_with_control(
        DirectStarterSpec(
            protection=protection,
            contactor=contactor,
            overload=overload,
            motor=motor,
            stop_button=stop_button,
            start_button=start_button,
            title=title,
            include_explanations=include_explanations,
        )
    )
    return {
        "validation": VALIDATION_STATUS.as_dict(),
        "record_count": len(CadDocument.parse(cad_text).records),
        "cad_text": cad_text,
        "next_step": (
            "Open the generated .cad in CADe_SIMU and validate START/STOP simulation."
            if not VALIDATION_STATUS.control_simulation_passed
            else "Control simulation is validated."
        ),
    }


@mcp.tool()
def generate_direct_starter_reference_clone(
    protection: str = "QF1",
    contactor: str = "KM1",
    overload: str = "FR1",
    motor: str = "M1",
    stop_button: str = "S0",
    start_button: str = "S1",
) -> dict[str, object]:
    """Clone a canonical working starter without regenerating network metadata."""
    cad_text = build_direct_starter_reference_clone(
        DirectStarterSpec(
            protection=protection,
            contactor=contactor,
            overload=overload,
            motor=motor,
            stop_button=stop_button,
            start_button=start_button,
            include_explanations=False,
        )
    )
    return {
        "reference_preserving": True,
        "record_count": len(CadDocument.parse(cad_text).records),
        "cad_text": cad_text,
        "next_step": "Open in CADe_SIMU and test one momentary START, then STOP.",
    }


@mcp.tool()
def generate_reversing_starter(
    protection: str = "QF1",
    forward_contactor: str = "KM1",
    reverse_contactor: str = "KM2",
    overload: str = "FR1",
    motor: str = "M1",
    stop_button: str = "S0",
    forward_button: str = "S1",
    reverse_button: str = "S2",
    title: str = "Inversion de giro",
) -> dict[str, object]:
    """Generate a reversing starter: KM1/KM2 with L1-L3 swap and electrical interlock."""
    cad_text = build_reversing_starter(
        ReversingStarterSpec(
            protection=protection,
            forward_contactor=forward_contactor,
            reverse_contactor=reverse_contactor,
            overload=overload,
            motor=motor,
            stop_button=stop_button,
            forward_button=forward_button,
            reverse_button=reverse_button,
            title=title,
        )
    )
    return {
        # Validated in CADe_SIMU v4.2 on 2026-12-04.
        "validated_in_cadesimu": True,
        "record_count": len(CadDocument.parse(cad_text).records),
        "cad_text": cad_text,
        "next_step": (
            "Open in CADe_SIMU: close QF1, S1 -> forward, S2 ignored, S0 stops, "
            "S2 -> reverse, S1 ignored, FR1 trip stops."
        ),
    }


@mcp.tool()
def generate_star_delta_starter(
    protection: str = "QF1",
    line_contactor: str = "KM1",
    star_contactor: str = "KM2",
    delta_contactor: str = "KM3",
    timer: str = "KT1",
    overload: str = "FR1",
    motor: str = "M1",
    stop_button: str = "S0",
    start_button: str = "S1",
    delay_seconds: int = 5,
    title: str = "Estrella-triangulo",
) -> dict[str, object]:
    """Generate a star-delta starter: KM1 line, KM2 star, KM3 delta, KT1 on-delay timer."""
    cad_text = build_star_delta_starter(
        StarDeltaSpec(
            protection=protection,
            line_contactor=line_contactor,
            star_contactor=star_contactor,
            delta_contactor=delta_contactor,
            timer=timer,
            overload=overload,
            motor=motor,
            stop_button=stop_button,
            start_button=start_button,
            delay_seconds=delay_seconds,
            title=title,
        )
    )
    return {
        "validated_in_cadesimu": True,
        "record_count": len(CadDocument.parse(cad_text).records),
        "cad_text": cad_text,
        "next_step": (
            "Open in CADe_SIMU: close QF1, S1 -> KM1+KM2 (star) + KT1; after the delay KM2 "
            "drops and KM3 (delta) closes; KM2 and KM3 never together; S0 and FR1 stop."
        ),
    }


@mcp.tool()
def generate_ats_single_phase_generator(
    main_switch: str = "Q1",
    mains_contactor: str = "KM1",
    generator_contactor: str = "KM2",
    phase_relay: str = "KA1",
    start_relay: str = "KA2",
    return_timer: str = "KT1",
    generator_timer: str = "KT2",
    generator: str = "GG",
    return_delay_seconds: int = 10,
    generator_delay_seconds: int = 5,
    title: str = "ATS red - grupo monofasico",
) -> dict[str, object]:
    """Generate a mains / single-phase generator transfer for a three-phase home.

    KM1 (4P) connects the mains; KM2 (4P) feeds the generator phase to the three house
    phases (bridge) plus its neutral. KA1 phase relay senses the mains, KA2 starts the
    generator, KT1 delays the return to mains and KT2 lets the generator stabilise.
    """
    cad_text = build_ats_single_phase_generator(
        AtsSpec(
            main_switch=main_switch,
            mains_contactor=mains_contactor,
            generator_contactor=generator_contactor,
            phase_relay=phase_relay,
            start_relay=start_relay,
            return_timer=return_timer,
            generator_timer=generator_timer,
            generator=generator,
            return_delay_seconds=return_delay_seconds,
            generator_delay_seconds=generator_delay_seconds,
            title=title,
        )
    )
    return {
        "validated_in_cadesimu": False,
        "record_count": len(CadDocument.parse(cad_text).records),
        "cad_text": cad_text,
        "next_step": (
            "Open in CADe_SIMU: with Q1 closed KM1 closes after KT1. Open Q1 (mains failure): "
            "KM1 drops, KA2 starts GG, after KT2 KM2 closes and H1-H3, H5 stay lit. Close Q1: "
            "after KT1 KA2 drops, KM2 opens and KM1 closes. KM1 and KM2 never together."
        ),
    }


@mcp.tool()
def generate_ats_kit_single_phase(
    contactor: str = "KM1",
    sense_relay: str = "KA1",
    start_relay: str = "KA2",
    mains_switch: str = "S1",
    load_lamp: str = "H1",
    title: str = "ATS monofasico tipico (kit)",
) -> dict[str, object]:
    """Generate the typical single-phase ATS kit shipped with small generators.

    One contactor with 2 NO + 2 NC main poles (CJX2-2508): NO poles 1-2 / 3-4 connect the
    mains L/N, NC poles R1-R2 / R3-R4 the generator L/N. A 220 V relay on the mains gives
    the generator start order (12 V) with its NC contact. No delays.
    """
    cad_text = build_ats_kit_single_phase(
        AtsKitSpec(
            contactor=contactor,
            sense_relay=sense_relay,
            start_relay=start_relay,
            mains_switch=mains_switch,
            load_lamp=load_lamp,
            title=title,
        )
    )
    return {
        "validated_in_cadesimu": True,
        "record_count": len(CadDocument.parse(cad_text).records),
        "cad_text": cad_text,
        "next_step": (
            "Open in CADe_SIMU: S1 closed -> KM1 and KA1 on, load fed by the mains. Open S1: "
            "KA1 21-22 starts the generator (KA2) and the NC poles feed the load from GG. "
            "Close S1: KM1 returns to mains and the generator stops."
        ),
    }


@mcp.tool()
def generate_single_phase_lighting_circuit(
    main_breaker: str = "Q1",
    residual_device: str = "F",
    branch_breaker: str = "Q2",
    switch: str = "S1",
    lamp: str = "H1",
    title: str = "Auralis Monofasico",
    include_explanations: bool = True,
) -> dict[str, object]:
    """Generate L/N/PE + IGA + differential + breaker + switch + lamp."""
    cad_text = build_single_phase_lighting_circuit(
        SinglePhaseLightingSpec(
            main_breaker=main_breaker,
            residual_device=residual_device,
            branch_breaker=branch_breaker,
            switch=switch,
            lamp=lamp,
            title=title,
            include_explanations=include_explanations,
        )
    )
    return {
        "validated_in_cadesimu": False,
        "record_count": len(CadDocument.parse(cad_text).records),
        "cad_text": cad_text,
        "next_step": "Open the generated .cad in CADe_SIMU and test Q1, F, Q2, S1 and H1.",
    }


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
