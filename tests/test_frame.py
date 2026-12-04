"""Every generated drawing must stay inside the CADe_SIMU sheet frame (title block, header)."""

import pytest

from cadesimu_mcp import generator as g
from cadesimu_mcp.codec import CadDocument
from cadesimu_mcp.records import FRAME, fit_to_frame, record_extent, shift_record

BUILDERS = [
    g.build_ats_single_phase_generator,
    g.build_ats_kit_single_phase,
    g.build_direct_starter_with_control,
    g.build_reversing_starter,
    g.build_single_phase_lighting_circuit,
    g.build_star_delta_starter,
    g.build_three_phase_power_circuit,
]


def _extents(text: str) -> list[tuple[int, int, int, int]]:
    doc = CadDocument.parse(text)
    return [record_extent(f"*0*{r.type_code}#{r.data}") for r in doc.records]


@pytest.mark.parametrize("build", BUILDERS, ids=lambda f: f.__name__)
def test_drawing_inside_frame(build) -> None:
    ex = _extents(build())
    x1, y1, x2, y2 = FRAME
    assert min(e[0] for e in ex) >= x1
    assert min(e[1] for e in ex) >= y1
    assert max(e[2] for e in ex) <= x2
    assert max(e[3] for e in ex) <= y2


def test_shift_moves_both_ends_of_geometric_records_only() -> None:
    wire = "*5*4000##########*0*0*0*0*0*0*0*0*36*30*36*42*0*0*0*0*0*0*0*0*0*12*0"
    assert shift_record(wire, 6, 12).split("*")[11:15] == ["42", "42", "42", "54"]
    text = "*6*8##########*0*0*0*0*0*0*0*0*3*132*15*135*0*0*0*0*0*0*0*0*0*0*0#4x10 mm2"
    assert shift_record(text, 6, 0).endswith("0#4x10 mm2")
    coil = "*7*9000#-KM1##A1#A2######*1*1*0*0*0*0*0*0*222*153*0*0*-15*-3*9*15*0*0*0*1*0*0*0"
    assert shift_record(coil, 6, 12).split("*")[11:15] == ["228", "165", "0", "0"]


def test_fit_to_frame_leaves_inside_drawings_alone() -> None:
    coil = "*0*9000#-KM1##A1#A2######*1*1*0*0*0*0*0*0*100*100*0*0*-15*-3*9*15*0*0*0*1*0*0*0"
    assert fit_to_frame([coil]) == [coil]
