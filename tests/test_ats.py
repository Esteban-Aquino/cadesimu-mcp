from wiring_rules import assert_wiring_rules, net_at

from cadesimu_mcp.codec import CadDocument
from cadesimu_mcp.generator import AtsSpec, build_ats_single_phase_generator


def _doc(spec: AtsSpec | None = None) -> CadDocument:
    return CadDocument.parse(build_ats_single_phase_generator(spec))


def _one(doc: CadDocument, type_code: int, reference: str):
    return next(r for r in doc.records if r.type_code == type_code and r.reference == reference)


def test_round_trip() -> None:
    text = build_ats_single_phase_generator()
    assert CadDocument.parse(text).dumps() == text


def test_wiring_rules() -> None:
    assert_wiring_rules(_doc())


def test_networks_are_contiguous() -> None:
    doc = _doc()
    nets = {int(r.star_fields[-2]) for r in doc.records if r.type_code in (4000, 4001)}
    assert nets == set(range(1, max(nets) + 1))


def test_generator_contactor_bridges_phases_and_feeds_the_house() -> None:
    doc = _doc()
    km1 = _one(doc, 2002, "-KM1")
    km2 = _one(doc, 2002, "-KM2")
    bridge = {net_at(doc, (km2.x + dx, km2.y)) for dx in (0, 6, 12)}
    assert len(bridge) == 1  # poles 1, 3, 5 share the generator phase
    assert net_at(doc, (km2.x + 18, km2.y)) not in bridge  # pole 7: generator neutral
    for dx in (0, 6, 12, 18):  # each KM2 output lands on the same house conductor as KM1
        assert net_at(doc, (km2.x + dx, km2.y + 12)) == net_at(doc, (km1.x + dx, km1.y + 12))


def test_contactors_are_interlocked() -> None:
    doc = _doc()
    km1_coil = _one(doc, 9000, "-KM1")
    km2_coil = _one(doc, 9000, "-KM2")
    assert _one(doc, 7001, "-KM2").x == km1_coil.x
    assert _one(doc, 7001, "-KM1").x == km2_coil.x
    assert _one(doc, 2009, "-KM1").raw.startswith("*") and "-KM2" in _one(doc, 2009, "-KM1").raw


def test_delays_and_names_are_configurable() -> None:
    doc = _doc(AtsSpec(return_timer="KT9", return_delay_seconds=30, generator_delay_seconds=8))
    assert _one(doc, 9004, "-KT9").terminals == ("A1", "A2", "0", "30")
    assert _one(doc, 9004, "-KT2").terminals == ("A1", "A2", "0", "8")
