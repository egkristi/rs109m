"""Tests for the serial protocol, against an in-memory buoy."""

from collections.abc import Callable
from typing import Any

import pytest
import serial

from rs109m import device
from rs109m.device import DeviceError, RS109Device, pad_password
from tests.fakes import LOGGED_CONFIG, FakeBuoy

BLANK_LOGIN = bytes.fromhex("59014200")


@pytest.mark.parametrize(
    ("password", "padded"),
    [(None, b"000000"), ("", b"000000"), ("12", b"120000"), ("123456", b"123456")],
)
def test_pad_password(password: str | None, padded: bytes) -> None:
    assert pad_password(password) == padded


def test_login_without_password_uses_blank_login(buoy: FakeBuoy) -> None:
    RS109Device(buoy).login()
    assert buoy.received == [BLANK_LOGIN]


def test_login_with_password(make_buoy: Callable[..., FakeBuoy]) -> None:
    buoy = make_buoy(password=b"123456")
    RS109Device(buoy).login("123456")
    assert buoy.received == [bytes.fromhex("59014206") + b"123456"]


def test_wrong_password_falls_back_to_blank_login(buoy: FakeBuoy) -> None:
    RS109Device(buoy).login("999999")
    assert buoy.received == [bytes.fromhex("59014206") + b"999999"] * 3 + [BLANK_LOGIN]


def test_login_fails_when_device_never_answers(buoy: FakeBuoy) -> None:
    buoy.ignore_commands = 100
    with pytest.raises(DeviceError, match="login failed"):
        RS109Device(buoy).login("123456")
    assert len(buoy.received) == 6


def test_commands_are_retried(buoy: FakeBuoy) -> None:
    buoy.ignore_commands = 2
    RS109Device(buoy).login()
    assert buoy.received == [BLANK_LOGIN] * 3


def test_retry_count_is_configurable(buoy: FakeBuoy) -> None:
    buoy.ignore_commands = 1
    with pytest.raises(DeviceError):
        RS109Device(buoy, retries=1).login()


@pytest.mark.parametrize("length", [0x40, 0xFF])
def test_read_config(buoy: FakeBuoy, length: int) -> None:
    data = RS109Device(buoy).read_config(length)
    assert data == bytes(buoy.memory[:length])
    assert buoy.received == [bytes([0x51, length])]


def test_read_config_rejects_short_reply(buoy: FakeBuoy, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(buoy, "_respond", lambda _request: b"\x25\x40" + LOGGED_CONFIG[:10])
    with pytest.raises(DeviceError, match="could not read the config"):
        RS109Device(buoy).read_config(0x40)


def test_write_config(buoy: FakeBuoy) -> None:
    data = bytes(range(0x40))
    RS109Device(buoy).write_config(data)
    assert buoy.memory[:0x40] == data
    assert buoy.received == [b"\x55\x40" + data]


def test_write_config_failure(buoy: FakeBuoy) -> None:
    buoy.ignore_commands = 3
    with pytest.raises(DeviceError, match="did not confirm the write"):
        RS109Device(buoy).write_config(bytes(0x40))


def test_set_password(buoy: FakeBuoy) -> None:
    RS109Device(buoy).set_password(None, "4321")
    assert buoy.password == b"432100"
    assert buoy.received == [bytes.fromhex("59034206") + b"000000" + b"432100"]


def test_set_password_with_wrong_current_password(buoy: FakeBuoy) -> None:
    with pytest.raises(DeviceError, match="refused the new password"):
        RS109Device(buoy).set_password("111111", "222222")
    assert buoy.password == b"000000"


def test_clear_password(make_buoy: Callable[..., FakeBuoy]) -> None:
    buoy = make_buoy(password=b"123456")
    RS109Device(buoy).clear_password("123456")
    assert buoy.password == b"000000"
    assert buoy.received == [bytes.fromhex("59024206") + b"123456"]


def test_clear_password_failure(buoy: FakeBuoy) -> None:
    with pytest.raises(DeviceError, match="refused to clear the password"):
        RS109Device(buoy).clear_password("123456")


class RecordingSerial:
    """Stands in for serial.Serial and records how open_port configures it."""

    instances: list["RecordingSerial"] = []  # noqa: RUF012

    def __init__(self) -> None:
        self.events: list[tuple[str, Any]] = []
        RecordingSerial.instances.append(self)

    def __setattr__(self, name: str, value: Any) -> None:
        if name != "events":
            self.events.append(("set", (name, value)))
        object.__setattr__(self, name, value)

    def open(self) -> None:
        self.events.append(("open", None))

    def close(self) -> None:
        self.events.append(("close", None))

    def read(self, size: int = 1) -> bytes:
        self.events.append(("read", size))
        return b""


def test_open_port_configures_the_port(monkeypatch: pytest.MonkeyPatch) -> None:
    RecordingSerial.instances.clear()
    monkeypatch.setattr(serial, "Serial", RecordingSerial)
    port = device.open_port("/dev/ttyUSB0")
    assert isinstance(port, RecordingSerial)
    assert port.events == [
        ("set", ("port", "/dev/ttyUSB0")),
        ("set", ("baudrate", 115200)),
        ("set", ("bytesize", serial.EIGHTBITS)),
        ("set", ("parity", serial.PARITY_NONE)),
        ("set", ("stopbits", serial.STOPBITS_ONE)),
        ("set", ("timeout", 1)),
        ("set", ("write_timeout", 3)),
        ("open", None),
        ("set", ("rts", False)),
        ("set", ("rts", True)),
        ("read", 0xFFFF),
        ("set", ("timeout", 3)),
    ]


@pytest.mark.parametrize(
    ("error", "hint"),
    [
        (serial.SerialException(2, "could not open port /dev/x: [Errno 2] No such file"), False),
        (serial.SerialException(13, "could not open port /dev/x: [Errno 13] Permission denied"), True),
    ],
)
def test_open_port_reports_errors(
    monkeypatch: pytest.MonkeyPatch, error: serial.SerialException, hint: bool
) -> None:
    class FailingSerial(RecordingSerial):
        def open(self) -> None:
            raise error

    monkeypatch.setattr(serial, "Serial", FailingSerial)
    with pytest.raises(DeviceError, match="^could not open port /dev/x") as excinfo:
        device.open_port("/dev/x")
    assert ("dialout" in str(excinfo.value)) is hint
    assert excinfo.value.__cause__ is error


def test_serial_errors_during_a_command_become_device_errors(buoy: FakeBuoy, monkeypatch: pytest.MonkeyPatch) -> None:
    def unplugged(_data: bytes) -> int:
        msg = "device reports readiness to read but returned no data"
        raise serial.SerialException(msg)

    monkeypatch.setattr(buoy, "write", unplugged)
    with pytest.raises(DeviceError, match="serial port error: device reports readiness"):
        RS109Device(buoy).login()


def test_open_port_error_without_errno(monkeypatch: pytest.MonkeyPatch) -> None:
    class FailingSerial(RecordingSerial):
        def open(self) -> None:
            msg = "Port must be configured before it can be used."
            raise serial.SerialException(msg)

    monkeypatch.setattr(serial, "Serial", FailingSerial)
    with pytest.raises(DeviceError, match="^Port must be configured"):
        device.open_port("")
