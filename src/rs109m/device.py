"""Serial protocol of the RS-109M.

The device talks 115200 baud 8N1 and only accepts a login in the first few
seconds after power-up. Every command is answered with a fixed two-byte
acknowledgement:

===============  ==========================================  ================
Command          Request                                      Reply
===============  ==========================================  ================
Login            ``59 01 42 <len> <password>``                ``95 20``
Clear password   ``59 02 42 06 <password>``                   ``95 20``
Set password     ``59 03 42 06 <old> <new>``                  ``95 20``
Read config      ``51 <n>``                                   ``25 <n> <data>``
Write config     ``55 <n> <data>``                            ``75 <n>``
===============  ==========================================  ================

A login with a zero-length password is accepted even when a password is set.
"""

import errno
from typing import Protocol

import serial

BAUDRATE = 115200
PASSWORD_LENGTH = 6
DEFAULT_PASSWORD = "000000"  # noqa: S105 (the documented factory default, not a secret)
DEFAULT_RETRIES = 3

_ACK = b"\x95\x20"
_BLANK_LOGIN = bytes([0x59, 0x01, 0x42, 0x00])


class DeviceError(Exception):
    """The serial port failed, or the device did not acknowledge a command."""


class SerialPort(Protocol):
    """The part of :class:`serial.Serial` the protocol needs."""

    def write(self, data: bytes, /) -> int | None:
        """Send ``data``."""

    def read(self, size: int = 1, /) -> bytes:
        """Receive up to ``size`` bytes, or fewer on timeout."""

    def reset_input_buffer(self) -> None:
        """Discard unread input."""


def pad_password(password: str | None) -> bytes:
    """Return the six-byte form the device expects, padded with ``0`` digits."""
    if password is None:
        password = DEFAULT_PASSWORD
    return (password.encode("ascii") + DEFAULT_PASSWORD.encode("ascii"))[:PASSWORD_LENGTH]


class RS109Device:
    """Commands for an RS-109M on an open serial port."""

    def __init__(self, port: SerialPort, retries: int = DEFAULT_RETRIES) -> None:
        """Use ``port``, trying each command up to ``retries`` times."""
        self._port = port
        self._retries = retries

    def _command(self, request: bytes, reply: bytes, extra: int = 0) -> bytes | None:
        """Send ``request`` until the device answers with ``reply``.

        Returns the reply followed by ``extra`` further bytes, or ``None`` if
        every attempt failed.
        """
        try:
            for _ in range(self._retries):
                self._port.reset_input_buffer()
                self._port.write(request)
                response = self._port.read(len(reply))
                if response == reply:
                    return response + self._port.read(extra) if extra else response
        except serial.SerialException as error:
            msg = f"serial port error: {error}"
            raise DeviceError(msg) from error
        return None

    def login(self, password: str | None = None) -> None:
        """Log in, falling back to the zero-length password trick if ``password`` fails."""
        if password is None:
            request = _BLANK_LOGIN
        else:
            request = bytes([0x59, 0x01, 0x42, PASSWORD_LENGTH]) + pad_password(password)
        if self._command(request, _ACK) is not None:
            return
        if password is not None and self._command(_BLANK_LOGIN, _ACK) is not None:
            return
        msg = (
            "login failed: no answer from the device "
            "(it only accepts a login within a few seconds of power-up)"
        )
        raise DeviceError(msg)

    def clear_password(self, current: str | None) -> None:
        """Remove the password; ``None`` means the default ``000000``."""
        request = bytes([0x59, 0x02, 0x42, PASSWORD_LENGTH]) + pad_password(current)
        if self._command(request, _ACK) is None:
            msg = "the device refused to clear the password (wrong current password? use -P)"
            raise DeviceError(msg)

    def set_password(self, current: str | None, new: str) -> None:
        """Change the password; ``None`` means the current one is the default."""
        request = (
            bytes([0x59, 0x03, 0x42, PASSWORD_LENGTH]) + pad_password(current) + pad_password(new)
        )
        if self._command(request, _ACK) is None:
            msg = "the device refused the new password (wrong current password? use -P)"
            raise DeviceError(msg)

    def read_config(self, length: int) -> bytes:
        """Read the first ``length`` bytes of the configuration."""
        response = self._command(bytes([0x51, length]), bytes([0x25, length]), extra=length)
        if response is None or len(response) != 2 + length:
            msg = "could not read the config from the device"
            raise DeviceError(msg)
        return response[2:]

    def write_config(self, data: bytes) -> None:
        """Write ``data`` to the start of the configuration."""
        length = len(data)
        if self._command(bytes([0x55, length]) + data, bytes([0x75, length])) is None:
            msg = "the device did not confirm the write"
            raise DeviceError(msg)


def open_port(device: str) -> serial.Serial:
    """Open and prepare the serial port the buoy is connected to."""
    port = serial.Serial()
    port.port = device
    port.baudrate = BAUDRATE
    port.bytesize = serial.EIGHTBITS
    port.parity = serial.PARITY_NONE
    port.stopbits = serial.STOPBITS_ONE
    port.timeout = 1
    port.write_timeout = 3
    try:
        port.open()

        # Toggle RTS to wake or reset the device, as the manufacturer's
        # software does. Usually the line is hard-wired, so this is for good
        # measure.
        port.rts = False
        port.rts = True

        # Draining input until a timeout makes the following login more
        # reliable.
        port.read(0xFFFF)
    except serial.SerialException as error:
        port.close()
        # pyserial puts its full message in strerror; str() would repeat the errno.
        msg = error.strerror or str(error)
        if error.errno == errno.EACCES:
            msg += " (on Linux, add yourself to the dialout group: sudo usermod -aG dialout $USER)"
        raise DeviceError(msg) from error
    port.timeout = 3
    return port
