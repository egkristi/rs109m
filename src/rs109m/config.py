"""Model of the RS-109M configuration memory.

Byte map of the block (multi-byte integers are little-endian):

====================  ===========================================================
Byte(s)               Field
====================  ===========================================================
0                     TX interval, in units of 30 s
1-4                   MMSI
5-24                  Ship name, 20 ASCII characters, space padded
25-26, 27 bits 0-3    Serial number (20 bits)
27 bits 4-7           Unit model
28-30                 Vendor ID, 3 six-bit characters (see :attr:`vendor_id`)
31                    Ship type
32-37                 Call sign, six-bit characters, stored reversed
38-41                 Reference points A, B, C, D (9 + 9 + 6 + 6 bits)
====================  ===========================================================
"""

from rs109m import sixbit

CONFIG_SIZE = 0x40
"""Number of bytes the manufacturer's software reads and writes."""

EXTENDED_CONFIG_SIZE = 0xFF
"""Largest block the device accepts."""

DEFAULT_CONFIG = bytes.fromhex(
    "04 2d d2 7f 06 31 30 39 30 34 30 31 37 33 20 20 "
    "20 20 20 20 20 20 20 20 20 01 00 00 e0 24 01 00 "
    "35 3d cb f1 23 00 08 a0 00 00"
) + b"\xff" * (240 - 42)
"""Factory default configuration."""

MIN_INTERVAL = 30
MAX_INTERVAL = 600
INTERVAL_STEP = 30

NAME_SLICE = slice(5, 25)
NAME_LENGTH = 20
CALLSIGN_SLICE = slice(32, 38)
CALLSIGN_LENGTH = 7

MAX_SERIAL_NUMBER = (1 << 20) - 1
MAX_UNIT_MODEL = 15
MAX_REF_AB = (1 << 9) - 1
MAX_REF_CD = (1 << 6) - 1


class RS109Config:
    """An RS-109M configuration block with typed access to its fields."""

    def __init__(self, data: bytes | bytearray | None = None) -> None:
        """Start from the factory default, overlaid with ``data`` if given."""
        self._data = bytearray(DEFAULT_CONFIG)
        if data:
            length = min(len(data), EXTENDED_CONFIG_SIZE)
            self._data[:length] = data[:length]

    def to_bytes(self, length: int = CONFIG_SIZE) -> bytes:
        """Return the first ``length`` bytes of the block."""
        return bytes(self._data[:length])

    def __bytes__(self) -> bytes:
        """Return the whole block."""
        return bytes(self._data)

    def __repr__(self) -> str:
        """Show the standard-size block."""
        return f"{type(self).__name__}({self.to_bytes()!r})"

    @property
    def interval(self) -> int:
        """Transmit interval in seconds."""
        return self._data[0] * INTERVAL_STEP

    @interval.setter
    def interval(self, seconds: int) -> None:
        """Set the interval, clamped to 30-600 s and rounded down to 30 s steps."""
        seconds = min(max(int(seconds), MIN_INTERVAL), MAX_INTERVAL)
        self._data[0] = seconds // INTERVAL_STEP

    @property
    def mmsi(self) -> int:
        """Maritime Mobile Service Identity."""
        return int.from_bytes(self._data[1:5], "little")

    @mmsi.setter
    def mmsi(self, mmsi: int) -> None:
        mmsi = int(mmsi)
        for index in range(4):
            self._data[1 + index] = (mmsi >> (8 * index)) & 0xFF

    @property
    def name(self) -> str:
        """Ship name; bytes that are not ASCII are shown as ``\\xNN`` escapes."""
        return bytes(self._data[NAME_SLICE]).decode("ascii", "backslashreplace").strip()

    @name.setter
    def name(self, name: str) -> None:
        safe = name.encode("ascii", "ignore").decode().upper()
        if len(safe) > NAME_LENGTH:
            msg = f"name must be at most {NAME_LENGTH} characters"
            raise ValueError(msg)
        self._data[NAME_SLICE] = safe.ljust(NAME_LENGTH, " ").encode("ascii")

    @property
    def serial_number(self) -> int:
        """Unit serial number (some buoys report battery level in % here)."""
        return self._data[25] | (self._data[26] << 8) | ((self._data[27] & 0x0F) << 16)

    @serial_number.setter
    def serial_number(self, serial_number: int) -> None:
        serial_number = int(serial_number)
        if not 0 <= serial_number <= MAX_SERIAL_NUMBER:
            msg = f"serial number must be 0 to {MAX_SERIAL_NUMBER}"
            raise ValueError(msg)
        self._data[25] = serial_number & 0xFF
        self._data[26] = (serial_number >> 8) & 0xFF
        self._data[27] = (self._data[27] & 0xF0) | ((serial_number >> 16) & 0x0F)

    @property
    def unit_model(self) -> int:
        """Vendor unit model code."""
        return self._data[27] >> 4

    @unit_model.setter
    def unit_model(self, unit_model: int) -> None:
        unit_model = int(unit_model)
        if not 0 <= unit_model <= MAX_UNIT_MODEL:
            msg = f"unit model must be 0 to {MAX_UNIT_MODEL}"
            raise ValueError(msg)
        self._data[27] = (self._data[27] & 0x0F) | (unit_model << 4)

    @property
    def vendor_id(self) -> str:
        """Vendor ID of up to three six-bit characters.

        Character 0 is in byte 29 bits 4-7 and byte 30 bits 0-1, character 1
        in byte 28 bits 6-7 and byte 29 bits 0-3, character 2 in byte 28
        bits 0-5. Shorter IDs are padded with spaces, as the manufacturer's
        software does.
        """
        b28, b29, b30 = self._data[28:31]
        values = [
            (b29 >> 4) | ((b30 & 0x03) << 4),
            (b28 >> 6) | ((b29 & 0x0F) << 2),
            b28 & 0x3F,
        ]
        return "".join(sixbit.to_char(value) for value in values).rstrip(" @")

    @vendor_id.setter
    def vendor_id(self, vendor_id: str) -> None:
        safe = vendor_id.encode("ascii", "ignore").decode().upper().ljust(3, " ")[:3]
        first, second, third = (ord(char) & 0x3F for char in safe)
        self._data[28] = third | ((second << 6) & 0xFF)
        self._data[29] = (second >> 2) | ((first << 4) & 0xFF)
        self._data[30] = (self._data[30] & ~0x03) | (first >> 4)

    @property
    def ship_type(self) -> int:
        """AIS ship and cargo type, e.g. 36 for sailing or 37 for pleasure craft."""
        return self._data[31]

    @ship_type.setter
    def ship_type(self, ship_type: int) -> None:
        self._data[31] = int(ship_type) & 0xFF

    @property
    def callsign(self) -> str:
        """Call sign."""
        decoded = sixbit.decode(self._data[CALLSIGN_SLICE])[::-1]
        return "".join(c for c in decoded if c.isalnum())

    @callsign.setter
    def callsign(self, callsign: str) -> None:
        """Set the call sign; an empty string marks it as not set.

        The field holds seven characters, last character first. Shorter call
        signs are padded with spaces at the end, so each character keeps its
        position and the field keeps its size.
        """
        safe = "".join(c for c in callsign.upper() if c.isascii() and c.isalnum())
        if len(safe) > CALLSIGN_LENGTH:
            msg = f"call sign must be at most {CALLSIGN_LENGTH} characters"
            raise ValueError(msg)
        if safe:
            self._data[CALLSIGN_SLICE] = sixbit.encode(safe.ljust(CALLSIGN_LENGTH)[::-1])
        else:
            self._data[CALLSIGN_SLICE] = b"\xff" * 6

    @property
    def ref_a(self) -> int:
        """Distance from the AIS antenna to the bow in m (some buoys: battery 1/10 V)."""
        return (self._data[39] >> 5) | ((self._data[38] & 0x3F) << 3)

    @ref_a.setter
    def ref_a(self, value: int) -> None:
        value = _check_range("reference A", value, MAX_REF_AB)
        self._data[39] = (self._data[39] & 0x1F) | ((value << 5) & 0xFF)
        self._data[38] = (self._data[38] & ~0x3F) | (value >> 3)

    @property
    def ref_b(self) -> int:
        """Distance from the AIS antenna to the stern in m."""
        return (self._data[40] >> 4) | ((self._data[39] & 0x1F) << 4)

    @ref_b.setter
    def ref_b(self, value: int) -> None:
        value = _check_range("reference B", value, MAX_REF_AB)
        self._data[40] = (self._data[40] & 0x0F) | ((value << 4) & 0xFF)
        self._data[39] = (self._data[39] & ~0x1F) | (value >> 4)

    @property
    def ref_c(self) -> int:
        """Distance from the AIS antenna to port in m."""
        return (self._data[41] >> 6) | ((self._data[40] & 0x0F) << 2)

    @ref_c.setter
    def ref_c(self, value: int) -> None:
        value = _check_range("reference C", value, MAX_REF_CD)
        self._data[41] = (self._data[41] & 0x3F) | ((value << 6) & 0xFF)
        self._data[40] = (self._data[40] & ~0x0F) | (value >> 2)

    @property
    def ref_d(self) -> int:
        """Distance from the AIS antenna to starboard in m."""
        return self._data[41] & 0x3F

    @ref_d.setter
    def ref_d(self, value: int) -> None:
        value = _check_range("reference D", value, MAX_REF_CD)
        self._data[41] = (self._data[41] & ~0x3F) | value


def _check_range(field: str, value: int, maximum: int) -> int:
    value = int(value)
    if value > maximum:
        msg = f"{field} must be <= {maximum}"
        raise ValueError(msg)
    if value < 0:
        msg = f"{field} must be >= 0"
        raise ValueError(msg)
    return value
