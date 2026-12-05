from __future__ import annotations

from .model import Annotation


def normalize_reference(value: str) -> str:
    value = value.strip().lstrip("-")
    if not value or any(char in value for char in "#*"):
        raise ValueError("CADe_SIMU references must be non-empty and cannot contain # or *")
    return f"-{value}"


def normalize_text(value: str) -> str:
    value = value.strip()
    if not value or any(char in value for char in "#*"):
        raise ValueError("CADe_SIMU text must be non-empty and cannot contain # or *")
    return value


def three_phase_supply(index: int, x: int, y: int) -> str:
    return (
        f"*{index}*3004#-X#########*0*0*0*0*0*0*0*0*{x}*{y}*0*0*"
        "-12*-9*18*3*0*0*0*1*0*0*0"
    )


def single_phase_supply(index: int, x: int, y: int) -> str:
    """Observed L/N/PE supply symbol (type 3011)."""
    return (
        f"*{index}*3011#-X#########*0*0*0*0*0*0*0*0*{x}*{y}*0*0*"
        "-12*-8*17*3*0*0*0*1*0*0*0"
    )


def motor_protection(index: int, reference: str, x: int, y: int) -> str:
    ref = normalize_reference(reference)
    return (
        f"*{index}*6009#{ref}##1#3#5#2#4#6##*1*1*1*1*1*1*0*0*"
        f"{x}*{y}*0*0*-21*-3*18*24*0*0*0*1*0*1*2"
    )


def power_contactor(index: int, reference: str, x: int, y: int) -> str:
    ref = normalize_reference(reference)
    return (
        f"*{index}*2001#{ref}##1#3#5#2#4#6#6#8*1*1*1*1*1*1*1*1*"
        f"{x}*{y}*0*0*-12*-3*18*15*0*0*0*1*0*4*6"
    )


def thermal_overload_power(index: int, reference: str, x: int, y: int) -> str:
    ref = normalize_reference(reference)
    return (
        f"*{index}*6007#{ref}##1#3#5#2#4#6##*1*1*1*1*1*1*0*0*"
        f"{x}*{y}*0*0*-15*-3*21*15*0*0*0*1*0*7*8"
    )


def three_phase_motor(index: int, reference: str, x: int, y: int) -> str:
    ref = normalize_reference(reference)
    return (
        f"*{index}*1000#{ref}##U1#V1#W1#PE####*1*1*1*1*0*0*0*0*"
        f"{x}*{y}*0*0*-12*-6*24*24*0*0*0*1*0*14*15"
    )


def star_delta_motor(index: int, reference: str, x: int, y: int) -> str:
    """Six-terminal motor "Motor trifasico YD" (type 1001), from a CADe_SIMU v4.2 save.

    Terminals: U1 (x, y), V1 (x+6, y), W1 (x+12, y), PE (x+18, y);
    W2 (x, y+24), U2 (x+6, y+24), V2 (x+12, y+24). Tail ``14*15`` as in a wired,
    simulated save (muestras/12_motor_yd_estrella_manual.cad).
    """
    ref = normalize_reference(reference)
    return (
        f"*{index}*1001#{ref}##U1#V1#W1#PE#W2#U2#V2#*1*1*1*1*1*1*1*0*"
        f"{x}*{y}*0*0*-12*-6*24*27*0*0*0*1*0*14*15"
    )


def two_pole_rcd(index: int, reference: str, x: int, y: int) -> str:
    """Observed two-pole residual-current device (type 6005)."""
    ref = normalize_reference(reference)
    return (
        f"*{index}*6005#{ref}##1#3#2#4####*1*1*1*1*0*0*0*0*"
        f"{x}*{y}*0*0*-21*-3*12*21*0*0*0*1*0*1*4"
    )


def two_pole_breaker(index: int, reference: str, x: int, y: int) -> str:
    """Observed two-pole magnetothermic breaker (type 6008)."""
    ref = normalize_reference(reference)
    return (
        f"*{index}*6008#{ref}##1#3#2#4####*1*1*1*1*0*0*0*0*"
        f"{x}*{y}*0*0*-21*-3*12*24*0*0*0*1*0*2*5"
    )


def maintained_switch_no(
    index: int, reference: str, x: int, y: int, top_net: int = 3, bottom_net: int = 8
) -> str:
    """Observed maintained normally-open switch (type 8008), terminals at y and y+12."""
    ref = normalize_reference(reference)
    return (
        f"*{index}*8008#{ref}##13#14######*1*1*0*0*0*0*0*0*"
        f"{x}*{y}*0*0*-17*-3*6*15*0*0*0*1*0*{top_net}*{bottom_net}"
    )


def indicator_lamp(index: int, reference: str, x: int, y: int) -> str:
    ref = normalize_reference(reference)
    return (
        f"*{index}*9008#{ref}##X1#X2#0#####*1*1*0*0*0*0*0*0*"
        f"{x}*{y}*0*0*-15*-3*8*15*0*0*0*1*0*18*19"
    )


def control_supply(index: int, x: int, y: int) -> str:
    return (
        f"*{index}*3000#-X#########*0*0*0*0*0*0*0*0*{x}*{y}*0*0*"
        "-9*-6*3*12*0*3*0*1*0*0*0"
    )


def control_return(index: int, x: int, y: int) -> str:
    return (
        f"*{index}*3001#-X#########*0*0*0*0*0*0*0*0*{x}*{y}*0*0*"
        "-9*-6*3*12*0*3*0*1*0*0*0"
    )


def protection_auxiliary(index: int, reference: str, x: int, y: int) -> str:
    ref = normalize_reference(reference)
    return (
        f"*{index}*6010#{ref}##1#2######*1*1*0*0*0*0*0*0*"
        f"{x}*{y}*0*0*-21*-3*6*24*0*0*0*1*0*13*14"
    )


def overload_auxiliary(index: int, reference: str, x: int, y: int) -> str:
    ref = normalize_reference(reference)
    return (
        f"*{index}*8018#{ref}##95#97#96#98####*1*1*1*1*0*0*0*0*"
        f"{x}*{y}*0*0*-18*-3*15*15*0*0*0*1*0*14*14"
    )


def pushbutton_nc(index: int, reference: str, x: int, y: int) -> str:
    ref = normalize_reference(reference)
    return (
        f"*{index}*8001#{ref}##11#12######*1*1*0*0*0*0*0*0*"
        f"{x}*{y}*0*0*-18*-3*6*15*0*0*0*1*0*15*20"
    )


def pushbutton_no(
    index: int,
    reference: str,
    x: int,
    y: int,
    top_net: int = 20,
    bottom_net: int = 19,
) -> str:
    ref = normalize_reference(reference)
    return (
        f"*{index}*8000#{ref}##13#14######*1*1*0*0*0*0*0*0*"
        f"{x}*{y}*0*0*-18*-3*6*15*0*0*0*1*0*{top_net}*{bottom_net}"
    )


def auxiliary_contact_no(
    index: int,
    reference: str,
    x: int,
    y: int,
    top_net: int = 20,
    bottom_net: int = 19,
    terminals: tuple[str, str] = ("13", "14"),
) -> str:
    """NO auxiliary contact 13-14; the last two fields are the networks of its terminals."""
    ref = normalize_reference(reference)
    first, second = terminals
    return (
        f"*{index}*7000#{ref}##{first}#{second}######*1*1*0*0*0*0*0*0*"
        f"{x}*{y}*0*0*-12*-3*6*15*0*0*0*1*0*{top_net}*{bottom_net}"
    )


def auxiliary_contact_nc(
    index: int,
    reference: str,
    x: int,
    y: int,
    top_net: int = 0,
    bottom_net: int = 0,
    terminals: tuple[str, str] = ("21", "22"),
) -> str:
    """NC auxiliary contact (type 7001), observed in a controlled CADe_SIMU v4.2 save."""
    ref = normalize_reference(reference)
    first, second = terminals
    return (
        f"*{index}*7001#{ref}##{first}#{second}######*1*1*0*0*0*0*0*0*"
        f"{x}*{y}*0*0*-12*-3*6*15*0*0*0*1*0*{top_net}*{bottom_net}"
    )


def on_delay_timer_coil(index: int, reference: str, x: int, y: int, seconds: int) -> str:
    """On-delay timer coil (type 9004), validated in CADe_SIMU v4.2.

    Hash fields after A1/A2 are observed as ``0#<seconds>`` with the x1 s range selected.
    """
    ref = normalize_reference(reference)
    if seconds <= 0:
        raise ValueError("timer delay must be a positive number of seconds")
    return (
        f"*{index}*9004#{ref}##A1#A2#0#{seconds}####*1*1*0*0*0*0*0*0*"
        f"{x}*{y}*0*0*-15*-3*9*15*0*0*0*1*0*0*0"
    )


def _timed_contact(
    index: int, type_code: int, reference: str, terminals: tuple[str, str],
    x: int, y: int, top_net: int, bottom_net: int,
) -> str:
    ref = normalize_reference(reference)
    first, second = terminals
    return (
        f"*{index}*{type_code}#{ref}##{first}#{second}######*1*1*0*0*0*0*0*0*"
        f"{x}*{y}*0*0*-15*-3*6*15*0*0*0*1*0*{top_net}*{bottom_net}"
    )


def timed_contact_nc(
    index: int, reference: str, x: int, y: int, top_net: int = 0, bottom_net: int = 0
) -> str:
    """On-delay NC contact 55-56 (type 7005): opens when the delay has elapsed."""
    return _timed_contact(index, 7005, reference, ("55", "56"), x, y, top_net, bottom_net)


def timed_contact_no(
    index: int, reference: str, x: int, y: int, top_net: int = 0, bottom_net: int = 0
) -> str:
    """On-delay NO contact 67-68 (type 7004): closes when the delay has elapsed."""
    return _timed_contact(index, 7004, reference, ("67", "68"), x, y, top_net, bottom_net)


def contactor_coil(index: int, reference: str, x: int, y: int) -> str:
    ref = normalize_reference(reference)
    return (
        f"*{index}*9000#{ref}##A1#A2######*1*1*0*0*0*0*0*0*"
        f"{x}*{y}*0*0*-15*-3*9*15*0*0*0*1*0*0*0"
    )


def _wire_variant(
    index: int,
    type_code: int,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    network: int,
) -> str:
    return (
        f"*{index}*{type_code}##########*0*0*0*0*0*0*0*0*"
        f"{x1}*{y1}*{x2}*{y2}*0*0*0*0*0*0*0*0*0*{network}*0"
    )


def wire(index: int, x1: int, y1: int, x2: int, y2: int, network: int) -> str:
    return _wire_variant(index, 4000, x1, y1, x2, y2, network)


def phase_wire(index: int, x1: int, y1: int, x2: int, y2: int, network: int) -> str:
    return _wire_variant(index, 4018, x1, y1, x2, y2, network)


def neutral_wire(index: int, x1: int, y1: int, x2: int, y2: int, network: int) -> str:
    return _wire_variant(index, 4009, x1, y1, x2, y2, network)


def protective_earth_wire(
    index: int,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    network: int,
) -> str:
    return _wire_variant(index, 4010, x1, y1, x2, y2, network)


def junction(index: int, x: int, y: int, network: int) -> str:
    return (
        f"*{index}*4001##########*0*0*0*0*0*0*0*0*"
        f"{x}*{y}*{x}*{y}*0*0*0*0*0*0*0*0*0*{network}*0"
    )


def text_label(index: int, annotation: Annotation) -> str:
    value = normalize_text(annotation.text)
    x2 = annotation.x + max(8, min(70, len(value) + 4))
    y2 = annotation.y + 3
    return (
        f"*{index}*8##########*0*0*0*0*0*0*0*0*"
        f"{annotation.x}*{annotation.y}*{x2}*{y2}*0*0*0*0*0*0*0*0*0*0*0#{value}"
    )


# --- Transfer switch (ATS) components, from muestras/14_muestra_ats.cad (CADe_SIMU v4.2).


def three_phase_neutral_supply(index: int, x: int, y: int, reference: str = "X") -> str:
    """Supply L1 L2 L3 N (type 3006): terminals at x, x+6, x+12, x+18 on row y."""
    ref = normalize_reference(reference)
    return (
        f"*{index}*3006#{ref}#########*0*0*0*0*0*0*0*0*{x}*{y}*0*0*"
        "-12*-9*24*3*0*0*0*1*0*0*0"
    )


def single_phase_source(index: int, x: int, y: int, reference: str = "X") -> str:
    """Supply L N (type 3003): L at x, N at x+6 on row y. Used for a generator set."""
    ref = normalize_reference(reference)
    return (
        f"*{index}*3003#{ref}#########*0*0*0*0*0*0*0*0*{x}*{y}*0*0*"
        "-12*-9*12*3*0*0*0*1*0*0*0"
    )


def _four_pole(index: int, code: int, reference: str, x: int, y: int, left: int) -> str:
    ref = normalize_reference(reference)
    return (
        f"*{index}*{code}#{ref}##1#3#5#7#2#4#6#8*1*1*1*1*1*1*1*1*"
        f"{x}*{y}*0*0*{left}*-3*24*15*0*0*0*1*0*0*0"
    )


def four_pole_contactor(index: int, reference: str, x: int, y: int) -> str:
    """Contactor 1-2 3-4 5-6 7-8 (type 2002): poles at x..x+18, outputs at y+12."""
    return _four_pole(index, 2002, reference, x, y, -12)


def four_pole_switch(index: int, reference: str, x: int, y: int) -> str:
    """Manual 4-pole switch (type 2005), operated with a click while simulating."""
    return _four_pole(index, 2005, reference, x, y, -18)


def mechanical_interlock(index: int, first: str, second: str, x: int, y: int) -> str:
    """Mechanical interlock drawing between two contactors (type 2009)."""
    a, b = normalize_reference(first), normalize_reference(second)
    return (
        f"*{index}*2009#{a}#{b}########*0*0*0*0*0*0*0*0*"
        f"{x}*{y}*0*0*-6*-6*24*3*0*0*0*1*1*0*0"
    )


def phase_monitoring_relay(index: int, reference: str, x: int, y: int) -> str:
    """Phase control relay (type 9040): L1 L2 L3 at x, x+6, x+12 row y; N at (x, y+12).

    Its contacts are 7000/7001 records with the same reference; they switch while all
    three phases are present.
    """
    ref = normalize_reference(reference)
    return (
        f"*{index}*9040#{ref}##L1#L2#L3#N####*1*1*1*1*0*0*0*0*"
        f"{x}*{y}*0*0*-15*-3*18*15*0*0*0*1*0*0*0"
    )


def pilot_lamp(index: int, reference: str, x: int, y: int) -> str:
    """Pilot lamp (type 9008) as saved by CADe_SIMU: X1 at y, X2 at y+12."""
    ref = normalize_reference(reference)
    return (
        f"*{index}*9008#{ref}##X1#X2#0#####*1*1*0*0*0*0*0*0*"
        f"{x}*{y}*0*0*-15*-3*9*15*0*0*0*1*0*0*0"
    )


def rectangle(index: int, x1: int, y1: int, x2: int, y2: int) -> str:
    """Non-electrical rectangle (type 2), e.g. the outline of a panel."""
    return (
        f"*{index}*2##########*0*0*0*0*0*0*0*0*"
        f"{x1}*{y1}*{x2}*{y2}*0*0*0*0*0*0*0*0*0*0*0"
    )


# --- Sheet frame. Measured on the default CADe_SIMU v4.2 sheet: the column-letter header
# ends at y ~27, the row-number strip at x ~3, the title block starts at y ~216 and the
# right border is at x ~333. Keep a margin of 6 units inside those lines.
FRAME = (9, 33, 327, 207)  # usable area: x1, y1, x2, y2
_GEOMETRIC_TYPES = {2, 8, 4000, 4001, 4009, 4010, 4018}  # x2 / y2 are coordinates


def _fields(raw: str) -> list[str]:
    return raw.split("*")


def record_extent(raw: str) -> tuple[int, int, int, int]:
    """Approximate drawn extent (x1, y1, x2, y2) of a generated record."""
    f = _fields(raw)
    code = int(f[2].split("#", 1)[0])
    x, y = int(f[11]), int(f[12])
    if code in _GEOMETRIC_TYPES:
        x2, y2 = int(f[13]), int(f[14].split("#", 1)[0])
        return min(x, x2), min(y, y2), max(x, x2), max(y, y2)
    left, top, right, bottom = (int(v) for v in f[15:19])
    return x + left, y + top, x + right, y + bottom


def shift_record(raw: str, dx: int, dy: int) -> str:
    f = _fields(raw)
    code = int(f[2].split("#", 1)[0])
    f[11] = str(int(f[11]) + dx)
    f[12] = str(int(f[12]) + dy)
    if code in _GEOMETRIC_TYPES:
        f[13] = str(int(f[13]) + dx)
        y2, _, rest = f[14].partition("#")
        f[14] = str(int(y2) + dy) + (f"#{rest}" if _ else "")
    return "*".join(f)


def fit_to_frame(records: list[str]) -> list[str]:
    """Shift a drawing right/down so that it starts inside FRAME (never left/up)."""
    extents = [record_extent(r) for r in records]
    dx = max(0, FRAME[0] - min(e[0] for e in extents))
    dy = max(0, FRAME[1] - min(e[1] for e in extents))
    if dx == dy == 0:
        return records
    return [shift_record(r, dx, dy) for r in records]
