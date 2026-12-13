"""Tests for AIS six-bit character packing."""

import pytest

from rs109m import sixbit

AIS_CHARSET = sixbit.CHARSET


def test_charset_maps_to_its_index() -> None:
    for value, char in enumerate(AIS_CHARSET):
        assert sixbit.decode(sixbit.encode(char)) == char
        assert sixbit.encode(char)[0] == value


def test_round_trip_full_charset() -> None:
    assert sixbit.decode(sixbit.encode(AIS_CHARSET)) == AIS_CHARSET


def test_matches_logged_callsign() -> None:
    # logs/rs001.txt: call sign AZ01234 is stored reversed in bytes 32-37.
    assert bytes(sixbit.encode("43210ZA")) == bytes.fromhex("f42cc7b01600")
    assert sixbit.decode(bytes.fromhex("f42cc7b01600")) == "43210ZA@"


@pytest.mark.parametrize(
    ("text", "length"),
    [("", 1), ("A", 1), ("AB", 2), ("ABCD", 3), ("ABCDE", 4), ("ABCDEFG", 6), ("ABCDEFGH", 6)],
)
def test_encoded_length_is_rounded_up_to_whole_bytes(text: str, length: int) -> None:
    assert len(sixbit.encode(text)) == length


def test_lower_case_is_upper_cased_and_non_ascii_dropped() -> None:
    assert sixbit.encode("aØb") == sixbit.encode("AB")


def test_decode_empty() -> None:
    assert sixbit.decode(b"") == ""


def test_charset_has_64_distinct_characters() -> None:
    assert len(set(sixbit.CHARSET)) == 64
