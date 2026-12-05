from wiring_rules import assert_wiring_rules, net_at

from cadesimu_mcp.codec import CadDocument
from cadesimu_mcp.generator import StarDeltaSpec, build_star_delta_starter
from cadesimu_mcp.records import star_delta_motor


def _doc(spec: StarDeltaSpec | None = None) -> CadDocument:
    return CadDocument.parse(build_star_delta_starter(spec))


def _one(doc: CadDocument, type_code: int, reference: str):
    return next(r for r in doc.records if r.type_code == type_code and r.reference == reference)


def test_round_trip() -> None:
    text = build_star_delta_starter()
    assert CadDocument.parse(text).dumps() == text


def test_wiring_rules() -> None:
    assert_wiring_rules(_doc())


def test_motor_record_matches_cadesimu_sample() -> None:
    # muestras/12_motor_yd_estrella_manual.cad: wired by hand, turns in simulation.
    assert star_delta_motor(1, "M", 57, 105) == (
        "*1*1001#-M##U1#V1#W1#PE#W2#U2#V2#*1*1*1*1*1*1*1*0*57*105*0*0*-12*-6*24*27*0*0*0*1*0*14*15"
    )


def test_delta_contactor_closes_u1_w2_v1_u2_w1_v2() -> None:
    doc = _doc()
    motor = _one(doc, 1001, "-M1")
    km3 = _one(doc, 2001, "-KM3")
    u1, v1, w1 = ((motor.x + dx, motor.y) for dx in (0, 6, 12))
    w2, u2, v2 = ((motor.x + dx, motor.y + 24) for dx in (0, 6, 12))
    km3_in = [(km3.x + dx, km3.y) for dx in (0, 6, 12)]
    km3_out = [(km3.x + dx, km3.y + 12) for dx in (0, 6, 12)]
    for start, end, pole_in, pole_out in ((u1, w2, km3_in[0], km3_out[0]),
                                          (v1, u2, km3_in[1], km3_out[1]),
                                          (w1, v2, km3_in[2], km3_out[2])):
        assert net_at(doc, pole_in) == net_at(doc, start)
        assert net_at(doc, pole_out) == net_at(doc, end)


def test_star_contactor_shorts_winding_ends() -> None:
    doc = _doc()
    motor = _one(doc, 1001, "-M1")
    km2 = _one(doc, 2001, "-KM2")
    for dx in (0, 6, 12):
        assert net_at(doc, (km2.x + dx, km2.y)) == net_at(doc, (motor.x + dx, motor.y + 24))
    outs = {net_at(doc, (km2.x + dx, km2.y + 12)) for dx in (0, 6, 12)}
    assert len(outs) == 1


def test_star_and_delta_are_interlocked_and_timed() -> None:
    doc = _doc()
    km2_coil = _one(doc, 9000, "-KM2")
    km3_coil = _one(doc, 9000, "-KM3")
    timed_nc = _one(doc, 7005, "-KT1")
    timed_no = _one(doc, 7004, "-KT1")
    nc_km3 = _one(doc, 7001, "-KM3")
    nc_km2 = _one(doc, 7001, "-KM2")
    # Star column: KT1 55-56 -> KM3 21-22 -> KM2 coil. Delta: KT1 67-68 -> KM2 21-22 -> KM3.
    assert timed_nc.x == nc_km3.x == km2_coil.x
    assert timed_no.x == nc_km2.x == km3_coil.x
    assert timed_nc.terminals == ("55", "56")
    assert timed_no.terminals == ("67", "68")


def test_delay_and_references_are_configurable() -> None:
    doc = _doc(StarDeltaSpec(timer="KT9", delay_seconds=8))
    coil = _one(doc, 9004, "-KT9")
    assert coil.terminals == ("A1", "A2", "0", "8")
