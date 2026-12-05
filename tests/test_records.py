from cadesimu_mcp.codec import CadDocument
from cadesimu_mcp.model import Annotation
from cadesimu_mcp.records import (
    contactor_coil,
    junction,
    normalize_reference,
    pushbutton_nc,
    text_label,
    wire,
)
from cadesimu_mcp.writer import serialize_records


def test_record_factories_create_expected_types() -> None:
    records = [
        pushbutton_nc(0, "S0", 10, 20),
        contactor_coil(1, "KM1", 10, 40),
        wire(2, 10, 30, 10, 40, 1),
        junction(3, 10, 40, 1),
        text_label(4, Annotation("PARO NC", 30, 20)),
    ]
    doc = CadDocument.parse(serialize_records(records, "records"))
    assert [record.type_code for record in doc.records] == [8001, 9000, 4000, 4001, 8]
    assert doc.records[0].reference == "-S0"
    assert doc.records[1].reference == "-KM1"


def test_reference_normalization_rejects_cad_delimiters() -> None:
    for value in ("K#1", "K*1", ""):
        try:
            normalize_reference(value)
        except ValueError:
            pass
        else:
            raise AssertionError(f"invalid reference accepted: {value!r}")


def test_timer_records_match_cadesimu_samples() -> None:
    from cadesimu_mcp.records import on_delay_timer_coil, timed_contact_nc, timed_contact_no

    # Exact strings saved by CADe_SIMU v4.2 in muestras/01_componentes.cad (net fields 0).
    assert on_delay_timer_coil(3, "KT1", 141, 93, 5) == (
        "*3*9004#-KT1##A1#A2#0#5####*1*1*0*0*0*0*0*0*141*93*0*0*-15*-3*9*15*0*0*0*1*0*0*0"
    )
    assert timed_contact_no(4, "KT1", 180, 93) == (
        "*4*7004#-KT1##67#68######*1*1*0*0*0*0*0*0*180*93*0*0*-15*-3*6*15*0*0*0*1*0*0*0"
    )
    assert timed_contact_nc(5, "KT1", 219, 93) == (
        "*5*7005#-KT1##55#56######*1*1*0*0*0*0*0*0*219*93*0*0*-15*-3*6*15*0*0*0*1*0*0*0"
    )
