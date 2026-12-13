r"""AIS six-bit character packing, as used by the call sign and vendor ID fields.

The RS-109M packs six-bit characters little-endian: character ``i`` occupies
bits ``6 * i`` to ``6 * i + 5`` of the byte string, counting from the least
significant bit of the first byte.

The character set is the AIS one (ITU-R M.1371): values 0-31 stand for
``@A-Z[\]^_`` and values 32-63 for space, digits and punctuation.
"""

BITS = 6
_BYTE_BITS = 8
_MASK = (1 << BITS) - 1

CHARSET = "@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_ !\"#$%&'()*+,-./0123456789:;<=>?"
"""The 64 AIS six-bit characters, in value order."""


def encode(text: str) -> bytearray:
    """Pack ``text`` into six-bit AIS characters.

    The text is upper-cased and non-ASCII characters are dropped. Each
    character is reduced to its low six bits, which is the AIS mapping for
    every character in the AIS set. The result is at least one byte long.
    """
    chars = text.encode("ascii", "ignore").upper()
    packed = bytearray(max(1, -(-len(chars) * BITS // _BYTE_BITS)))
    for index, char in enumerate(chars):
        value = char & _MASK
        pos, shift = divmod(index * BITS, _BYTE_BITS)
        packed[pos] |= (value << shift) & 0xFF
        if shift + BITS > _BYTE_BITS:
            packed[pos + 1] |= value >> (_BYTE_BITS - shift)
    return packed


def decode(data: bytes | bytearray) -> str:
    """Unpack every complete six-bit AIS character in ``data``."""
    chars = []
    for index in range(len(data) * _BYTE_BITS // BITS):
        pos, shift = divmod(index * BITS, _BYTE_BITS)
        value = data[pos] >> shift
        if shift + BITS > _BYTE_BITS:
            value |= data[pos + 1] << (_BYTE_BITS - shift)
        chars.append(to_char(value & _MASK))
    return "".join(chars)


def to_char(value: int) -> str:
    """Return the AIS character for the six-bit ``value``."""
    return CHARSET[value]
