from pathlib import Path

from wiring_rules import assert_wiring_rules, net_at

from cadesimu_mcp.codec import CadDocument
from cadesimu_mcp.generator import AtsKitSpec, build_ats_kit_single_phase

VALIDATED = Path(__file__).resolve().parents[2] / "diagramas" / "17_ats_kit_monofasico.cad"


def _doc(spec: AtsKitSpec | None = None) -> CadDocument:
    return CadDocument.parse(build_ats_kit_single_phase(spec))


def test_round_trip() -> None:
    text = build_ats_kit_single_phase()
    assert CadDocument.parse(text).dumps() == text


def test_wiring_rules() -> None:
    assert_wiring_rules(_doc())


def test_matches_file_validated_in_cadesimu() -> None:
    if VALIDATED.exists():
        assert build_ats_kit_single_phase() == VALIDATED.read_text(encoding="latin-1")


def test_contactor_has_two_no_and_two_nc_poles_meeting_at_the_load() -> None:
    doc = _doc()
    poles = {r.terminals: r for r in doc.records if r.reference == "-KM1" and r.type_code in
             (7000, 7001)}
    assert set(poles) == {("1", "2"), ("3", "4"), ("R1", "R2"), ("R3", "R4")}
    assert all(poles[t].type_code == 7000 for t in (("1", "2"), ("3", "4")))
    out = {t: net_at(doc, (r.x, r.y + 12)) for t, r in poles.items()}
    assert out[("1", "2")] == out[("R1", "R2")]  # load L
    assert out[("3", "4")] == out[("R3", "R4")]  # load N
    assert out[("1", "2")] != out[("3", "4")]


def test_start_order_uses_the_sense_relay_nc_contact() -> None:
    doc = _doc()
    nc = next(r for r in doc.records if r.reference == "-KA1" and r.type_code == 7001)
    coil = next(r for r in doc.records if r.reference == "-KA2" and r.type_code == 9000)
    assert net_at(doc, (nc.x, nc.y + 12)) == net_at(doc, (coil.x, coil.y))


def test_references_are_configurable() -> None:
    refs = [r.reference for r in _doc(AtsKitSpec(contactor="KM9")).records]
    assert refs.count("-KM9") == 5  # four poles + coil
