from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Annotation:
    """A free-text teaching label positioned in CADe_SIMU coordinates."""

    text: str
    x: int
    y: int


@dataclass(frozen=True, slots=True)
class PowerCircuitSpec:
    """User-facing names and presentation options for the power circuit."""

    protection: str = "QF1"
    contactor: str = "KM1"
    overload: str = "FR1"
    motor: str = "M1"
    title: str = "Auralis Power"
    include_explanations: bool = False


@dataclass(frozen=True, slots=True)
class DirectStarterSpec:
    """User-facing names and presentation options for a direct motor starter."""

    protection: str = "QF1"
    contactor: str = "KM1"
    overload: str = "FR1"
    motor: str = "M1"
    stop_button: str = "S0"
    start_button: str = "S1"
    title: str = "Auralis Direct Starter"
    include_explanations: bool = True


@dataclass(frozen=True, slots=True)
class ReversingStarterSpec:
    """Names for a reversing starter with electrical interlock (KM1 forward, KM2 reverse)."""

    protection: str = "QF1"
    forward_contactor: str = "KM1"
    reverse_contactor: str = "KM2"
    overload: str = "FR1"
    motor: str = "M1"
    stop_button: str = "S0"
    forward_button: str = "S1"
    reverse_button: str = "S2"
    title: str = "Inversion de giro"


@dataclass(frozen=True, slots=True)
class StarDeltaSpec:
    """Names for a star-delta starter: KM1 line, KM2 star, KM3 delta, KT1 on-delay timer."""

    protection: str = "QF1"
    line_contactor: str = "KM1"
    star_contactor: str = "KM2"
    delta_contactor: str = "KM3"
    timer: str = "KT1"
    overload: str = "FR1"
    motor: str = "M1"
    stop_button: str = "S0"
    start_button: str = "S1"
    delay_seconds: int = 5
    title: str = "Estrella-triangulo"


@dataclass(frozen=True, slots=True)
class SinglePhaseLightingSpec:
    """Names and presentation options for a protected single-phase lamp circuit."""

    main_breaker: str = "Q1"
    residual_device: str = "F"
    branch_breaker: str = "Q2"
    switch: str = "S1"
    lamp: str = "H1"
    title: str = "Auralis Monofasico"
    include_explanations: bool = True


@dataclass(frozen=True, slots=True)
class AtsSpec:
    """Mains / single-phase generator transfer with phase bridging (KM2) for a home."""

    main_switch: str = "Q1"
    mains_contactor: str = "KM1"
    generator_contactor: str = "KM2"
    phase_relay: str = "KA1"
    start_relay: str = "KA2"
    return_timer: str = "KT1"
    generator_timer: str = "KT2"
    generator: str = "GG"
    return_delay_seconds: int = 10
    generator_delay_seconds: int = 5
    title: str = "ATS red - grupo monofasico"


@dataclass(frozen=True, slots=True)
class AtsKitSpec:
    """Typical single-phase ATS kit: one 2 NO + 2 NC contactor (CJX2-2508) and a 220 V relay."""

    contactor: str = "KM1"
    sense_relay: str = "KA1"
    start_relay: str = "KA2"
    mains_switch: str = "S1"
    load_lamp: str = "H1"
    title: str = "ATS monofasico tipico (kit)"
