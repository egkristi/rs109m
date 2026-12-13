"""Tests for the configuration memory model."""

import itertools
import re

import pytest

from rs109m import sixbit
from rs109m.config import CONFIG_SIZE, DEFAULT_CONFIG, EXTENDED_CONFIG_SIZE, RS109Config

NUMERIC_FIELDS = {
    "mmsi": 999_999_999,
    "ship_type": 255,
    "unit_model": 15,
    "serial_number": (1 << 20) - 1,
    "ref_a": 511,
    "ref_b": 511,
    "ref_c": 63,
    "ref_d": 63,
}
ALL_FIELDS = [
    "interval",
    "mmsi",
    "name",
    "ship_type",
    "callsign",
    "vendor_id",
    "unit_model",
    "serial_number",
    "ref_a",
    "ref_b",
    "ref_c",
    "ref_d",
]


def snapshot(config: RS109Config) -> dict[str, object]:
    return {field: getattr(config, field) for field in ALL_FIELDS}


def test_decodes_config_logged_from_a_real_buoy(logged_config: bytes) -> None:
    config = RS109Config(logged_config)
    assert snapshot(config) == {
        "interval": 240,
        "mmsi": 109_040_175,
        "name": "BLAH",
        "ship_type": 1,
        "callsign": "AZ01234",
        "vendor_id": "BYY",
        "unit_model": 0,
        "serial_number": 0,
        "ref_a": 69,
        "ref_b": 10,
        "ref_c": 2,
        "ref_d": 2,
    }


def test_default_config() -> None:
    config = RS109Config()
    assert config.to_bytes() == DEFAULT_CONFIG[:CONFIG_SIZE]
    assert config.mmsi == 109_040_173
    assert config.name == "109040173"
    assert config.callsign == "BO12345"


def test_encodes_logged_fields_byte_for_byte(logged_config: bytes) -> None:
    config = RS109Config()
    config.interval = 240
    config.mmsi = 109_040_175
    config.name = "blah"
    config.ship_type = 1
    config.callsign = "AZ01234"
    config.vendor_id = "BYY"
    config.unit_model = 0
    config.serial_number = 0
    config.ref_a, config.ref_b, config.ref_c, config.ref_d = 69, 10, 2, 2
    assert config.to_bytes() == logged_config


# Vendor IDs set in the manufacturer's software, with the bytes 28-30 it wrote
# (logs/vendorid_*.txt).
VENDOR_ID_CAPTURES = {
    "AAA": "411000",
    "APO": "0f1400",
    "BYY": "592600",
    "CLX": "183300",
    "CX": "203600",
    "CXL": "0c3600",
    "LCX": "d8c000",
    "LX": "20c600",
    "LXC": "03c600",
    "O": "20f800",
    "OOO": "cff300",
    "OPA": "01f400",
    "P": "200801",
    "PAO": "4f0001",
    "XC": "e08001",
    "XCL": "cc8001",
    "XL": "208301",
    "XLC": "038301",
    "ZZZ": "9aa601",
}


@pytest.mark.parametrize(("vendor_id", "raw"), VENDOR_ID_CAPTURES.items())
def test_decodes_logged_vendor_ids(vendor_id: str, raw: str) -> None:
    data = bytearray(DEFAULT_CONFIG[:CONFIG_SIZE])
    data[28:31] = bytes.fromhex(raw)
    assert RS109Config(data).vendor_id == vendor_id


@pytest.mark.parametrize(("vendor_id", "raw"), VENDOR_ID_CAPTURES.items())
def test_encodes_logged_vendor_ids(vendor_id: str, raw: str) -> None:
    config = RS109Config(bytes(31))
    config.vendor_id = vendor_id
    assert config.to_bytes()[28:31] == bytes.fromhex(raw)


@pytest.mark.parametrize(("field", "maximum"), NUMERIC_FIELDS.items())
@pytest.mark.parametrize("fraction", [0, 0.25, 0.5, 1])
def test_numeric_field_round_trips_without_touching_others(
    field: str, maximum: int, fraction: float, logged_config: bytes
) -> None:
    config = RS109Config(logged_config)
    before = snapshot(config)
    value = int(maximum * fraction)
    setattr(config, field, value)
    assert snapshot(config) == {**before, field: value}


@pytest.mark.parametrize(("field", "maximum"), NUMERIC_FIELDS.items())
@pytest.mark.parametrize("fraction", [0, 0.25, 0.5])
def test_numeric_field_replaces_its_old_value_without_touching_others(
    field: str, maximum: int, fraction: float
) -> None:
    # Start with every field at its maximum, so a setter that leaves its own
    # old bits behind, or clears a neighbour's bits, changes what is read back.
    config = RS109Config()
    for name, top in NUMERIC_FIELDS.items():
        setattr(config, name, top)
    before = snapshot(config)
    value = int(maximum * fraction)
    setattr(config, field, value)
    assert snapshot(config) == {**before, field: value}


@pytest.mark.parametrize(
    ("field", "first", "second"),
    [
        ("unit_model", 5, 3),  # the old script read back 7 (audit F03)
        ("ref_a", 511, 0),  # the old script read back 384 (audit F04)
    ],
)
def test_setting_a_field_twice_keeps_only_the_second_value(
    field: str, first: int, second: int
) -> None:
    config = RS109Config()
    setattr(config, field, first)
    setattr(config, field, second)
    assert getattr(config, field) == second


@pytest.mark.parametrize(
    ("first", "second"), list(itertools.permutations(["ref_a", "ref_b", "ref_c", "ref_d"], 2))
)
def test_packed_reference_fields_are_independent(first: str, second: str) -> None:
    config = RS109Config()
    setattr(config, first, NUMERIC_FIELDS[first])
    setattr(config, second, 0)
    assert getattr(config, first) == NUMERIC_FIELDS[first]
    setattr(config, second, NUMERIC_FIELDS[second])
    setattr(config, first, 0)
    assert getattr(config, second) == NUMERIC_FIELDS[second]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("mmsi", 1_000_000_000),
        ("mmsi", -1),
        ("ship_type", 256),
        ("ship_type", -1),
        ("unit_model", 16),
        ("unit_model", -1),
        ("serial_number", 1 << 20),
        ("serial_number", -1),
        ("ref_a", 512),
        ("ref_b", 512),
        ("ref_c", 64),
        ("ref_d", 64),
        ("ref_a", -1),
        ("ref_b", -1),
        ("ref_c", -1),
        ("ref_d", -1),
    ],
)
def test_out_of_range_values_are_rejected(field: str, value: int) -> None:
    config = RS109Config()
    before = config.to_bytes()
    with pytest.raises(ValueError, match=f"must be between 0 and .*, not {value}"):
        setattr(config, field, value)
    assert config.to_bytes() == before


@pytest.mark.parametrize(
    ("seconds", "stored"), [(5, 30), (30, 30), (59, 30), (60, 60), (95, 90), (600, 600), (601, 600)]
)
def test_interval_is_clamped_and_rounded_down(seconds: int, stored: int) -> None:
    config = RS109Config()
    config.interval = seconds
    assert config.interval == stored


def test_numeric_strings_are_accepted() -> None:
    config = RS109Config()
    config.mmsi = "257123456"  # type: ignore[assignment]
    config.ref_a = "12"  # type: ignore[assignment]
    assert (config.mmsi, config.ref_a) == (257_123_456, 12)


def test_seven_character_callsign(logged_config: bytes) -> None:
    config = RS109Config(logged_config)
    config.callsign = "LA1234B"
    assert config.callsign == "LA1234B"
    assert len(bytes(config)) == len(bytes(RS109Config(logged_config)))


def test_empty_callsign_is_stored_as_unset() -> None:
    config = RS109Config()
    config.callsign = ""
    assert config.to_bytes()[32:38] == b"\xff" * 6
    assert config.callsign == ""


def test_name_is_upper_cased_and_space_padded() -> None:
    config = RS109Config()
    config.name = "net one"
    assert config.name == "NET ONE"
    assert config.to_bytes()[5:25] == b"NET ONE".ljust(20)


def test_overlay_keeps_default_tail(logged_config: bytes) -> None:
    config = RS109Config(logged_config[:10])
    assert config.to_bytes()[:10] == logged_config[:10]
    assert config.to_bytes()[10:] == DEFAULT_CONFIG[10:CONFIG_SIZE]


def test_instances_do_not_share_state() -> None:
    first = RS109Config()
    first.mmsi = 1
    assert RS109Config().mmsi == 109_040_173


def test_bytes_and_repr() -> None:
    config = RS109Config()
    assert bytes(config) == DEFAULT_CONFIG
    assert repr(config) == f"RS109Config({DEFAULT_CONFIG[:CONFIG_SIZE]!r})"


def test_setting_vendor_id_prints_nothing(capsys: pytest.CaptureFixture[str]) -> None:
    RS109Config().vendor_id = "ABC"
    assert capsys.readouterr() == ("", "")


@pytest.mark.parametrize("vendor_id", ["A1B", "123", "9Z"])
def test_vendor_ids_with_digits_and_spaces_round_trip(vendor_id: str) -> None:
    config = RS109Config()
    config.vendor_id = vendor_id
    assert config.vendor_id == vendor_id


def test_vendor_id_setter_keeps_unrelated_bits_of_byte_30() -> None:
    data = bytearray(DEFAULT_CONFIG)
    data[30] = 0xFC
    config = RS109Config(data)
    config.vendor_id = "ZZZ"
    assert config.to_bytes()[30] == 0xFD


@pytest.mark.parametrize("callsign", ["A", "LA12", "LA123", "LA1234", "LA1234B"])
def test_callsign_keeps_the_config_layout(callsign: str, logged_config: bytes) -> None:
    config = RS109Config(logged_config)
    before = snapshot(config)
    config.callsign = callsign
    assert len(bytes(config)) == len(bytes(RS109Config(logged_config)))
    assert snapshot(config) == {**before, "callsign": callsign}


def test_short_callsign_is_padded_at_the_end() -> None:
    config = RS109Config()
    config.callsign = "LA123"
    # Stored last character first, so the padding comes first in memory.
    assert config.to_bytes()[32:38] == bytes(sixbit.encode("  321AL"))


def test_too_long_callsign_is_rejected() -> None:
    config = RS109Config()
    before = bytes(config)
    with pytest.raises(ValueError, match="at most 7 characters"):
        config.callsign = "LA1234BC"
    assert bytes(config) == before


def test_twenty_character_name_fills_the_field(logged_config: bytes) -> None:
    config = RS109Config(logged_config)
    before = snapshot(config)
    config.name = "A" * 20
    assert len(bytes(config)) == len(bytes(RS109Config(logged_config)))
    assert snapshot(config) == {**before, "name": "A" * 20}


def test_too_long_name_is_rejected() -> None:
    config = RS109Config()
    before = bytes(config)
    with pytest.raises(ValueError, match="at most 20 characters"):
        config.name = "a name that is far longer than twenty"
    assert bytes(config) == before


def test_name_with_non_ascii_bytes_can_be_read() -> None:
    data = bytearray(DEFAULT_CONFIG)
    data[5:25] = b"AB\xff\x80" + b" " * 16
    assert RS109Config(data).name == "AB\\xff\\x80"


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("name", "Bjørn", "name cannot contain 'ø'"),
        ("name", "net`one{", "name cannot contain '`{'"),
        ("name", "boat@home", "name cannot contain '@'"),
        ("callsign", "LA-123", "call sign cannot contain '-'"),
        ("callsign", "LA 123", "call sign cannot contain ' '"),
        ("vendor_id", "A-B", "vendor ID cannot contain '-'"),
        ("vendor_id", "ABCD", "vendor ID must be at most 3 characters"),
    ],
)
def test_text_that_ais_cannot_send_is_rejected(field: str, value: str, message: str) -> None:
    config = RS109Config()
    before = bytes(config)
    with pytest.raises(ValueError, match=re.escape(message)):
        setattr(config, field, value)
    assert bytes(config) == before


@pytest.mark.parametrize(
    ("field", "value", "stored"),
    [
        ("name", "net-1 (test) #2", "NET-1 (TEST) #2"),
        ("callsign", "la123", "LA123"),
        ("vendor_id", "ab", "AB"),
    ],
)
def test_text_is_upper_cased(field: str, value: str, stored: str) -> None:
    config = RS109Config()
    setattr(config, field, value)
    assert getattr(config, field) == stored


def test_default_config_covers_the_extended_size() -> None:
    assert len(RS109Config().to_bytes(EXTENDED_CONFIG_SIZE)) == EXTENDED_CONFIG_SIZE


def raw_callsign(stored: str) -> RS109Config:
    """A config whose call sign field holds ``stored`` (7 characters) as packed."""
    data = bytearray(DEFAULT_CONFIG)
    data[32:38] = sixbit.encode(stored[::-1])
    return RS109Config(data)


@pytest.mark.parametrize("spare", [0x00, 0x01, 0x31, 0x3F])
def test_callsign_ignores_the_spare_bits_of_byte_37(spare: int) -> None:
    # Byte 37 bits 2-7 are not part of the seven characters. 0x31 is "1",
    # which the old decoder added as an eighth character ("1BO12345").
    config = RS109Config()
    config._data[37] = (config._data[37] & 0x03) | (spare << 2)
    assert config.callsign == "BO12345"


@pytest.mark.parametrize(
    ("stored", "shown"),
    [
        ("LA@12  ", "LA@12"),  # an inner @ was dropped
        ("LA-12  ", "LA-12"),  # so was punctuation
        (" LA12  ", " LA12"),  # and leading spaces
        ("LA12@@@", "LA12"),  # @ padding, as AIS uses, is padding
        ("@@@@@@@", ""),
        ("       ", ""),
    ],
)
def test_callsign_shows_stored_characters_and_strips_only_end_padding(
    stored: str, shown: str
) -> None:
    assert raw_callsign(stored).callsign == shown


def test_unset_callsign_reads_as_empty() -> None:
    data = bytearray(DEFAULT_CONFIG)
    data[32:38] = b"\xff" * 6
    assert RS109Config(data).callsign == ""
