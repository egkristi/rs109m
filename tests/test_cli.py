"""Tests for the command-line interface."""

import runpy
import sys
from collections.abc import Callable

import pytest

import rs109m
from rs109m import cli
from rs109m.device import DeviceError
from tests.fakes import LOGGED_CONFIG, FakeBuoy


@pytest.fixture
def connect(monkeypatch: pytest.MonkeyPatch, buoy: FakeBuoy) -> FakeBuoy:
    """Make ``-d`` connect to the fake buoy instead of a serial port."""

    def fake_open_port(device: str) -> FakeBuoy:
        buoy.port_name = device
        return buoy

    monkeypatch.setattr(cli, "open_port", fake_open_port)
    return buoy


def run(capsys: pytest.CaptureFixture[str], *args: str) -> tuple[int | str | None, str, str]:
    """Run the CLI; return its exit status, stdout and stderr."""
    try:
        code: int | str | None = cli.main(list(args))
    except SystemExit as exit_info:
        code = exit_info.code
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def test_offline_shows_default_config(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, _ = run(capsys)
    assert code == 0
    assert out.startswith("Operating on default config:\n\n  MMSI: 109040173\n")
    assert "  Callsign: BO12345\n" in out
    assert out.rstrip().endswith("0xff ]")
    assert out.count("0x") == 0x40


def test_offline_applies_options(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, _ = run(
        capsys, "-m", "257123456", "-n", "net one", "-i", "60", "-t", "37", "-c", "LA1234B",
        "-u", "4", "-s", "1000", "-A", "300", "-B", "200", "-C", "30", "-D", "20",
    )  # fmt: skip
    assert code == 0
    for line in [
        "  MMSI: 257123456",
        "  Name: NET ONE",
        "  TX interval (s): 60",
        "  Ship type: 37",
        "  Callsign: LA1234B",
        "  UnitModel: 4",
        "  UnitSerial: 1000 (may be battery level % on some buoys)",
        "  Reference point A (m): 300 (may be battery voltage 30.0V on some buoys)",
        "  Reference point B (m): 200",
        "  Reference point C (m): 30",
        "  Reference point D (m): 20",
    ]:
        assert line + "\n" in out


def test_extended_prints_all_bytes(capsys: pytest.CaptureFixture[str]) -> None:
    _, out, _ = run(capsys, "-E")
    assert out.splitlines()[-1].count("0x") == 0xFF


def test_extended_write_without_read_sends_a_full_block(
    capsys: pytest.CaptureFixture[str], connect: FakeBuoy
) -> None:
    code, out, _ = run(capsys, "-d", "/dev/ttyUSB9", "-E", "-R", "-W")
    assert code == 0, out
    write = connect.received[-1]
    assert write[:2] == b"\x55\xff"
    assert len(write) == 2 + 0xFF


def test_write_needs_a_device(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = run(capsys, "-W")
    assert code == 2
    assert out == ""
    assert err.endswith("rs109m: error: -W/--write requires -d/--device\n")


SEPARATE_RUNS = ": change the password and the configuration in separate runs"


@pytest.mark.parametrize(
    ("args", "message"),
    [
        (["--setpass", "1234"], "--setpass requires -d/--device"),
        (["--clearpass"], "--clearpass requires -d/--device"),
        (["--setpass", "1234", "-m", "5"], "--setpass requires -d/--device"),
        (
            ["-d", "/dev/ttyUSB9", "--setpass", "1234", "--clearpass"],
            "--setpass and --clearpass cannot be used together",
        ),
        (
            ["-d", "/dev/ttyUSB9", "--clearpass", "-W"],
            "--clearpass cannot be combined with -W/--write" + SEPARATE_RUNS,
        ),
        (
            ["-d", "/dev/ttyUSB9", "--setpass", "1234", "-m", "5", "-W"],
            "--setpass cannot be combined with -W/--write, --mmsi" + SEPARATE_RUNS,
        ),
        (
            ["-d", "/dev/ttyUSB9", "--setpass", "1234", "-R"],
            "--setpass cannot be combined with -R/--noread" + SEPARATE_RUNS,
        ),
        (
            ["-d", "/dev/ttyUSB9", "--clearpass", "-E", "-c", "AB", "-D", "3"],
            "--clearpass cannot be combined with -E/--extended, --callsign, --refd" + SEPARATE_RUNS,
        ),
    ],
)
def test_password_action_that_would_skip_work_is_rejected(
    capsys: pytest.CaptureFixture[str], connect: FakeBuoy, args: list[str], message: str
) -> None:
    code, out, err = run(capsys, *args)
    assert code == 2
    assert out == ""
    assert err.endswith(f"rs109m: error: {message}\n")
    assert connect.port_name is None
    assert connect.received == []


def test_password_change_with_current_password_is_allowed(
    capsys: pytest.CaptureFixture[str], connect: FakeBuoy
) -> None:
    connect.password = b"111111"
    code, out, _ = run(capsys, "-d", "/dev/ttyUSB9", "-P", "111111", "--setpass", "2222")
    assert code == 0
    assert out == "Password set successfully!\n"
    assert connect.password == b"222200"


def test_reads_config_from_device(capsys: pytest.CaptureFixture[str], connect: FakeBuoy) -> None:
    code, out, _ = run(capsys, "-d", "/dev/ttyUSB9")
    assert code == 0
    assert connect.port_name == "/dev/ttyUSB9"
    assert "  Name: BLAH\n" in out
    assert "  VendorID: BYY\n" in out
    assert connect.closed
    assert connect.received == [bytes.fromhex("59014200"), b"\x51\x40"]


def test_writes_changes_to_device(capsys: pytest.CaptureFixture[str], connect: FakeBuoy) -> None:
    code, out, _ = run(capsys, "-d", "/dev/ttyUSB9", "-m", "257123456", "-W")
    assert code == 0
    assert out.endswith("Config written successfully!\n")
    expected = bytearray(LOGGED_CONFIG)
    expected[1:5] = (257123456).to_bytes(4, "little")
    assert connect.memory[:0x40] == expected


def test_noread_writes_default_config(
    capsys: pytest.CaptureFixture[str], connect: FakeBuoy
) -> None:
    code, _, _ = run(capsys, "-d", "/dev/ttyUSB9", "-R", "-W")
    assert code == 0
    assert b"\x51" not in b"".join(request[:1] for request in connect.received)
    assert connect.memory[5:14] == b"109040173"


def test_write_failure(
    capsys: pytest.CaptureFixture[str], connect: FakeBuoy, monkeypatch: pytest.MonkeyPatch
) -> None:
    original = connect._respond
    monkeypatch.setattr(connect, "_respond", lambda r: b"" if r[0] == 0x55 else original(r))
    code, out, err = run(capsys, "-d", "/dev/ttyUSB9", "-W")
    assert code == 1
    assert "  Name: BLAH\n" in out
    assert err == "rs109m: error: the device did not confirm the write\n"


def test_read_failure(
    capsys: pytest.CaptureFixture[str], connect: FakeBuoy, monkeypatch: pytest.MonkeyPatch
) -> None:
    original = connect._respond
    monkeypatch.setattr(connect, "_respond", lambda r: b"" if r[0] == 0x51 else original(r))
    code, out, err = run(capsys, "-d", "/dev/ttyUSB9")
    assert code == 1
    assert out == ""
    assert err == "rs109m: error: could not read the config from the device\n"
    assert connect.closed


def test_login_failure(capsys: pytest.CaptureFixture[str], connect: FakeBuoy) -> None:
    connect.ignore_commands = 100
    code, out, err = run(capsys, "-d", "/dev/ttyUSB9")
    assert code == 1
    assert out == ""
    assert err.startswith("rs109m: error: login failed: no answer from the device")


def test_set_password(capsys: pytest.CaptureFixture[str], connect: FakeBuoy) -> None:
    code, out, _ = run(capsys, "-d", "/dev/ttyUSB9", "--setpass", "123456")
    assert code == 0
    assert out == "Password set successfully!\n"
    assert connect.password == b"123456"


def test_clear_password(capsys: pytest.CaptureFixture[str], connect: FakeBuoy) -> None:
    connect.password = b"123456"
    code, out, _ = run(capsys, "-d", "/dev/ttyUSB9", "-P", "123456", "--clearpass")
    assert code == 0
    assert out == "Password cleared successfully!\n"
    assert connect.password == b"000000"


@pytest.mark.parametrize(
    ("args", "message"),
    [
        (["-P", "12x"], "argument -P/--password: must be 0 to 6 digits"),
        (["-P", "1234567"], "argument -P/--password: must be 0 to 6 digits"),
        (["--setpass", ""], "argument --setpass: must be 1 to 6 digits"),
        (["--setpass", "1234567"], "argument --setpass: must be 1 to 6 digits"),
        (["-c", "LA-123"], "call sign cannot contain '-'"),
        (["-n", "x" * 21], "name must be at most 20 characters"),
        (["-u", "16"], "unit model must be between 0 and 15, not 16"),
        (["-A", "x"], "argument -A/--refa: invalid int value: 'x'"),
    ],
)
def test_invalid_input_is_rejected_before_contacting_the_device(
    capsys: pytest.CaptureFixture[str], connect: FakeBuoy, args: list[str], message: str
) -> None:
    code, out, err = run(capsys, "-d", "/dev/ttyUSB9", *args)
    assert code == 2
    assert out == ""
    assert err.endswith(f"rs109m: error: {message}\n")
    assert connect.port_name is None


def test_python_dash_m(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(sys, "argv", ["rs109m", "-m", "42"])
    with pytest.raises(SystemExit) as exit_info:
        runpy.run_module("rs109m", run_name="__main__")
    assert exit_info.value.code == 0
    assert "  MMSI: 42\n" in capsys.readouterr().out


def test_reads_unprogrammed_device(
    capsys: pytest.CaptureFixture[str],
    make_buoy: Callable[..., FakeBuoy],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    blank = make_buoy(memory=b"\xff" * 0xFF)
    monkeypatch.setattr(cli, "open_port", lambda _device: blank)
    code, out, _ = run(capsys, "-d", "/dev/ttyUSB9")
    assert code == 0
    assert "  Name: " + "\\xff" * 20 + "\n" in out


@pytest.mark.usefixtures("connect")
def test_set_password_failure(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = run(capsys, "-d", "/dev/ttyUSB9", "-P", "111111", "--setpass", "222222")
    assert code == 1
    assert out == ""
    assert "refused the new password" in err


def test_port_error_is_reported(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    def refuse(device: str) -> FakeBuoy:
        msg = f"could not open port {device}: [Errno 2] No such file or directory"
        raise DeviceError(msg)

    monkeypatch.setattr(cli, "open_port", refuse)
    code, out, err = run(capsys, "-d", "/dev/ttyUSB9")
    assert code == 1
    assert out == ""
    assert (
        err
        == "rs109m: error: could not open port /dev/ttyUSB9: [Errno 2] No such file or directory\n"
    )


def test_interrupt_exits_quietly(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    def interrupt(_device: str) -> FakeBuoy:
        raise KeyboardInterrupt

    monkeypatch.setattr(cli, "open_port", interrupt)
    code, _, err = run(capsys, "-d", "/dev/ttyUSB9")
    assert code == 130
    assert err == "rs109m: interrupted\n"


def test_version(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, _ = run(capsys, "--version")
    assert code == 0
    assert out == f"rs109m {rs109m.__version__}\n"
