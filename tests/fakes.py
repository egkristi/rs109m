"""An in-memory RS-109M that speaks the serial protocol."""

ACK = b"\x95\x20"

# A real config read from a buoy, captured in logs/rs001.txt. The manufacturer's
# software showed: MMSI 109040175, name BLAH, TX timer 4 min, ship type 1,
# call sign AZ01234, vendor ID BYY, model 0, serial 0, references 69/10/2/2.
LOGGED_CONFIG = bytes.fromhex(
    "08 2f d2 7f 06 42 4c 41 48 20 20 20 20 20 20 20 "
    "20 20 20 20 20 20 20 20 20 00 00 00 59 26 00 01 "
    "f4 2c c7 b0 16 00 08 a0 a0 82"
) + b"\xff" * (0x40 - 42)


class FakeBuoy:
    """Answers protocol commands like the device does; records what it received."""

    def __init__(self, memory: bytes = LOGGED_CONFIG, password: bytes = b"000000") -> None:
        self.memory = bytearray(memory.ljust(0xFF, b"\xff"))
        self.password = password
        self.received: list[bytes] = []
        self.ignore_commands = 0
        self.closed = False
        self.port_name: str | None = None
        self._output = bytearray()

    # The SerialPort protocol -------------------------------------------------

    def write(self, data: bytes, /) -> int:
        self.received.append(bytes(data))
        if self.ignore_commands > 0:
            self.ignore_commands -= 1
        else:
            self._output += self._respond(bytes(data))
        return len(data)

    def read(self, size: int = 1, /) -> bytes:
        chunk = bytes(self._output[:size])
        del self._output[:size]
        return chunk

    def reset_input_buffer(self) -> None:
        self._output.clear()

    def close(self) -> None:
        self.closed = True

    # Device behaviour --------------------------------------------------------

    def _respond(self, request: bytes) -> bytes:
        command = request[0]
        if command == 0x59:
            return self._password_command(request)
        if command == 0x51:
            length = request[1]
            return bytes([0x25, length]) + bytes(self.memory[:length])
        if command == 0x55:
            length = request[1]
            data = request[2:]
            if len(data) != length:
                return b""
            self.memory[:length] = data
            return bytes([0x75, length])
        return b""

    def _password_command(self, request: bytes) -> bytes:
        subcommand, length = request[1], request[3]
        given = request[4 : 4 + length]
        if subcommand == 0x01 and (length == 0 or given == self.password):
            return ACK
        if subcommand == 0x02 and given == self.password:
            self.password = b"000000"
            return ACK
        if subcommand == 0x03 and given == self.password:
            self.password = request[4 + length : 4 + 2 * length]
            return ACK
        return b""
