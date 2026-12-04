"""Shared CADe_SIMU wiring checks, from rules validated in CADe_SIMU v4.2 (2026-12-04)."""

from __future__ import annotations

from collections import defaultdict

from cadesimu_mcp.codec import CadDocument, CadRecord

WIRE_TYPES = {4000, 4009, 4010, 4018}
JUNCTION = 4001

THREE_POLE = ((0, 0), (6, 0), (12, 0))
TWO_TERMINAL = ((0, 0), (0, 12))
FOUR_POLE = ((0, 0), (6, 0), (12, 0), (18, 0))
# (dx, dy) offsets of the terminals that a generated circuit must wire.
TERMINALS: dict[int, tuple[tuple[int, int], ...]] = {
    3004: THREE_POLE,
    6009: THREE_POLE + ((0, 21), (6, 21), (12, 21)),
    2001: THREE_POLE + ((0, 12), (6, 12), (12, 12)),
    6007: THREE_POLE + ((0, 12), (6, 12), (12, 12)),
    1000: THREE_POLE,
    1001: THREE_POLE + ((0, 24), (6, 24), (12, 24)),  # PE (18, 0) not wired yet
    6010: ((0, 0), (0, 21)),
    8018: TWO_TERMINAL,
    8001: TWO_TERMINAL,
    8000: TWO_TERMINAL,
    8008: TWO_TERMINAL,
    7000: TWO_TERMINAL,
    7001: TWO_TERMINAL,
    7004: TWO_TERMINAL,
    7005: TWO_TERMINAL,
    9000: TWO_TERMINAL,
    9004: TWO_TERMINAL,
    3006: ((0, 0), (6, 0), (12, 0), (18, 0)),
    3003: ((0, 0), (6, 0)),
    2002: FOUR_POLE + tuple((dx, 12) for dx, _ in FOUR_POLE),
    2005: FOUR_POLE + tuple((dx, 12) for dx, _ in FOUR_POLE),
    9040: ((0, 0), (6, 0), (12, 0), (0, 12)),
    9008: TWO_TERMINAL,
    3000: ((0, 0),),
    3001: ((0, 0),),
}


def wires(doc: CadDocument) -> list[CadRecord]:
    return [r for r in doc.records if r.type_code in WIRE_TYPES]


def terminal_points(doc: CadDocument) -> set[tuple[int, int]]:
    return {
        (r.x + dx, r.y + dy)
        for r in doc.records
        for dx, dy in TERMINALS.get(r.type_code, ())
    }


def on_segment(point: tuple[int, int], w: CadRecord) -> bool:
    (px, py), (x1, y1, x2, y2) = point, (w.x, w.y, w.x2, w.y2)
    if x1 == x2 == px:
        return min(y1, y2) <= py <= max(y1, y2)
    if y1 == y2 == py:
        return min(x1, x2) <= px <= max(x1, x2)
    return False


def assert_terminals_wired(doc: CadDocument) -> None:
    ends = {(w.x, w.y) for w in wires(doc)} | {(w.x2, w.y2) for w in wires(doc)}
    for record in doc.records:
        for dx, dy in TERMINALS.get(record.type_code, ()):
            point = (record.x + dx, record.y + dy)
            assert point in ends, (record.type_code, record.reference, point)


def assert_no_loose_wire_ends(doc: CadDocument) -> None:
    terminals = terminal_points(doc)
    junctions = {(r.x, r.y) for r in doc.records if r.type_code == JUNCTION}
    count: dict[tuple[int, int], int] = defaultdict(int)
    for w in wires(doc):
        count[(w.x, w.y)] += 1
        count[(w.x2, w.y2)] += 1
    for point, n in count.items():
        if point not in terminals and point not in junctions:
            assert n >= 2, point


def assert_wire_ends_mid_wire_only_at_junctions(doc: CadDocument) -> None:
    junctions = {(r.x, r.y) for r in doc.records if r.type_code == JUNCTION}
    ws = wires(doc)
    for w in ws:
        for end in ((w.x, w.y), (w.x2, w.y2)):
            for other in ws:
                if other is w or end in ((other.x, other.y), (other.x2, other.y2)):
                    continue
                if on_segment(end, other):
                    assert end in junctions, end


def assert_junctions_consistent(doc: CadDocument) -> None:
    for j in (r for r in doc.records if r.type_code == JUNCTION):
        touching = [w for w in wires(doc) if on_segment((j.x, j.y), w)]
        assert len(touching) >= 2, (j.x, j.y)
        assert {w.star_fields[-2] for w in touching} == {j.star_fields[-2]}, (j.x, j.y)


def assert_wiring_rules(doc: CadDocument) -> None:
    assert_terminals_wired(doc)
    assert_no_loose_wire_ends(doc)
    assert_wire_ends_mid_wire_only_at_junctions(doc)
    assert_junctions_consistent(doc)


def net_at(doc: CadDocument, point: tuple[int, int]) -> str:
    for w in wires(doc):
        if point in ((w.x, w.y), (w.x2, w.y2)):
            return w.star_fields[-2]
    raise AssertionError(f"no wire ends at {point}")
