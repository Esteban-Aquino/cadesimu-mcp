"""Compatibility facade for circuit generation.

Generation logic lives in focused modules; this facade keeps the original
public imports stable for callers created during the prototype phase.
"""

from .circuits.ats import build_ats_single_phase_generator
from .circuits.ats_kit import build_ats_kit_single_phase
from .circuits.direct_starter import build_direct_starter_with_control
from .circuits.power import build_three_phase_power_circuit
from .circuits.reversing import build_reversing_starter
from .circuits.single_phase_lighting import build_single_phase_lighting_circuit
from .circuits.star_delta import build_star_delta_starter
from .model import (
    AtsKitSpec,
    AtsSpec,
    DirectStarterSpec,
    PowerCircuitSpec,
    ReversingStarterSpec,
    SinglePhaseLightingSpec,
    StarDeltaSpec,
)
from .reference_adapter import build_direct_starter_reference_clone

__all__ = [
    "AtsKitSpec",
    "AtsSpec",
    "build_ats_kit_single_phase",
    "build_ats_single_phase_generator",
    "DirectStarterSpec",
    "PowerCircuitSpec",
    "ReversingStarterSpec",
    "SinglePhaseLightingSpec",
    "StarDeltaSpec",
    "build_direct_starter_reference_clone",
    "build_direct_starter_with_control",
    "build_reversing_starter",
    "build_single_phase_lighting_circuit",
    "build_star_delta_starter",
    "build_three_phase_power_circuit",
]
