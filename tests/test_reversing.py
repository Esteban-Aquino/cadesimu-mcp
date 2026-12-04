from collections import defaultdict

from cadesimu_mcp.codec import CadDocument, CadRecord
from cadesimu_mcp.components import CadType
from cadesimu_mcp.generator import ReversingStarterSpec, build_reversing_starter

WIRE = int(CadType.WIRE)
JUNCTION = int(CadType.JUNCTION)

# Terminal geometry confirmed in CADe_SIMU v4.2: (dx, dy) offsets from the record origin.
THREE_POLE = ((0, 0), (6, 0), (12, 0))
TERMINALS: dict[int, tuple[tuple[int, int], ...]] = {
    3004: THREE_POLE,
    6009: THREE_POLE + ((0, 21), (6, 21), (12, 21)),
    2001: THREE_POLE + ((0, 12), (6, 12), (12, 12)),
    6007: THREE_POLE + ((0, 12), (6, 12), (12, 12)),
    1000: THREE_POLE,
    6010: ((0, 0), (0, 21)),
    8018: ((0, 0), (0, 12)),
    8001: ((0, 0), (0, 12)),
    8000: ((0, 0), (0, 12)),
    7000: ((0, 0), (0, 12)),
    7001: ((0, 0), (0, 12)),
    9000: ((0, 0), (0, 12)),
    3000: ((0, 0),),
    3001: ((0, 0),),
}


def _doc() -> CadDocument:
    return CadDocument.parse(build_reversing_starter())


def _wires(doc: CadDocument) -> list[CadRecord]:
    return [r for r in doc.records if r.type_code == WIRE]


def _on_segment(point: tuple[int, int], w: CadRecord) -> bool:
    (px, py), (x1, y1, x2, y2) = point, (w.x, w.y, w.x2, w.y2)
    if x1 == x2 == px:
        return min(y1, y2) <= py <= max(y1, y2)
    if y1 == y2 == py:
        return min(x1, x2) <= px <= max(x1, x2)
    return False


def test_document_round_trips() -> None:
    text = build_reversing_starter()
    assert CadDocument.parse(text).dumps() == text


def test_every_terminal_has_a_wire_ending_on_it() -> None:
    doc = _doc()
    ends = {(w.x, w.y) for w in _wires(doc)} | {(w.x2, w.y2) for w in _wires(doc)}
    for record in doc.records:
        for dx, dy in TERMINALS.get(record.type_code, ()):
            point = (record.x + dx, record.y + dy)
            assert point in ends, (record.type_code, record.reference, point)


def test_every_wire_end_lands_on_terminal_junction_or_other_wire_end() -> None:
    """No dangling ends, and no end resting mid-wire without a junction record."""
    doc = _doc()
    terminals = {
        (r.x + dx, r.y + dy) for r in doc.records for dx, dy in TERMINALS.get(r.type_code, ())
    }
    junctions = {(r.x, r.y) for r in doc.records if r.type_code == JUNCTION}
    end_count: dict[tuple[int, int], int] = defaultdict(int)
    for w in _wires(doc):
        end_count[(w.x, w.y)] += 1
        end_count[(w.x2, w.y2)] += 1
    for point, count in end_count.items():
        if point in terminals or point in junctions:
            continue
        assert count >= 2, point  # a corner joining two wire ends


def test_junctions_sit_on_wires_of_the_same_network() -> None:
    doc = _doc()
    for j in (r for r in doc.records if r.type_code == JUNCTION):
        touching = [w for w in _wires(doc) if _on_segment((j.x, j.y), w)]
        assert len(touching) >= 2, (j.x, j.y)
        assert {w.star_fields[-2] for w in touching} == {j.star_fields[-2]}, (j.x, j.y)


def test_phase_swap_on_reverse_contactor() -> None:
    """KM2 must feed L1 to W1 and L3 to U1 (two phases exchanged), L2 to V1."""
    doc = _doc()
    km2 = next(r for r in doc.records if r.type_code == 2001 and r.reference == "-KM2")
    fr1 = next(r for r in doc.records if r.type_code == 6007)
    km2_out = [(km2.x + dx, km2.y + 12) for dx in (0, 6, 12)]
    fr1_in = [(fr1.x + dx, fr1.y) for dx in (0, 6, 12)]
    net_of_point = {}
    for w in _wires(doc):
        for p in ((w.x, w.y), (w.x2, w.y2)):
            net_of_point[p] = w.star_fields[-2]
    assert net_of_point[km2_out[0]] == net_of_point[fr1_in[2]]
    assert net_of_point[km2_out[1]] == net_of_point[fr1_in[1]]
    assert net_of_point[km2_out[2]] == net_of_point[fr1_in[0]]


def test_electrical_interlock_contacts() -> None:
    doc = _doc()
    nc = [r for r in doc.records if r.type_code == int(CadType.AUXILIARY_CONTACT_NC)]
    coils = {r.reference: r for r in doc.records if r.type_code == int(CadType.CONTACTOR_COIL)}
    # KM2 NC sits in KM1's column and vice versa.
    by_ref = {r.reference: r for r in nc}
    assert by_ref["-KM2"].x == coils["-KM1"].x
    assert by_ref["-KM1"].x == coils["-KM2"].x
    assert all(r.terminals == ("21", "22") for r in nc)


def test_custom_references() -> None:
    spec = ReversingStarterSpec(forward_contactor="KMD", reverse_contactor="KMI")
    refs = [r.reference for r in CadDocument.parse(build_reversing_starter(spec)).records]
    assert refs.count("-KMD") == 4  # power, coil, self-hold NO, interlock NC
    assert refs.count("-KMI") == 4


def test_shared_wiring_rules() -> None:
    from wiring_rules import assert_wiring_rules

    assert_wiring_rules(_doc())
