"""Command-line interface: ``rs109m``.

Exit status: 0 on success, 1 if the serial port or the device failed, 2 for
invalid command-line input, 130 if interrupted. The configuration goes to
stdout and errors to stderr.
"""

import argparse
import re
import sys
from collections.abc import Callable, Sequence

from rs109m import __version__
from rs109m.config import CONFIG_SIZE, EXTENDED_CONFIG_SIZE, RS109Config
from rs109m.device import PASSWORD_LENGTH, DeviceError, RS109Device, open_port

EXIT_OK = 0
EXIT_DEVICE_ERROR = 1
EXIT_USAGE = 2
EXIT_INTERRUPTED = 130

FIELDS = {
    "mmsi": "mmsi",
    "name": "name",
    "interval": "interval",
    "type": "ship_type",
    "callsign": "callsign",
    "vendorid": "vendor_id",
    "unitmodel": "unit_model",
    "sernum": "serial_number",
    "refa": "ref_a",
    "refb": "ref_b",
    "refc": "ref_c",
    "refd": "ref_d",
}
"""Command-line option (argparse dest) for each RS109Config field."""


def _digits(minimum: int) -> Callable[[str], str]:
    """Return an argparse type that accepts ``minimum`` to six digits."""

    def check(value: str) -> str:
        if not re.fullmatch(f"[0-9]{{{minimum},{PASSWORD_LENGTH}}}", value):
            msg = f"must be {minimum} to {PASSWORD_LENGTH} digits"
            raise argparse.ArgumentTypeError(msg)
        return value

    return check


def build_parser() -> argparse.ArgumentParser:
    """Return the argument parser."""
    parser = argparse.ArgumentParser(
        prog="rs109m", description="RS-109M Net Locator AIS buoy configurator"
    )
    add = parser.add_argument
    add("-d", "--device", help="serial port device (e.g. /dev/ttyUSB0)")
    add("-m", "--mmsi", type=int, help="MMSI")
    add("-n", "--name", help="ship name")
    add("-i", "--interval", type=int, help="transmit interval in s [30..600]")
    add("-t", "--type", type=int, help="ship type, eg sail=36, pleasure craft=37")
    add("-c", "--callsign", help="call sign")
    add("-v", "--vendorid", help="AIS unit vendor id (3 characters)")
    add("-u", "--unitmodel", type=int, help="AIS unit vendor model code")
    add(
        "-s",
        "--sernum",
        type=int,
        help="AIS unit serial num (some buoys report battery level %% here)",
    )
    add(
        "-A",
        "--refa",
        type=int,
        help="Reference A (distance AIS to bow (m); some buoys report battery voltage here)",
    )
    add("-B", "--refb", type=int, help="Reference B (distance AIS to stern (m)")
    add("-C", "--refc", type=int, help="Reference C (distance AIS to port (m)")
    add("-D", "--refd", type=int, help="Reference D (distance AIS to starboard (m)")
    add("-P", "--password", type=_digits(0), help="password to access Net Locator")
    add(
        "--setpass",
        type=_digits(1),
        help="set new password (use -P for current password, default 000000)",
    )
    add(
        "--clearpass",
        action="store_true",
        help="clear password (use -P for current password, default 000000)",
    )
    add(
        "-E",
        "--extended",
        action="store_true",
        help="operate on 0xff size config instead of default 0x40",
    )
    add("-W", "--write", action="store_true", help="write config to Net Locator")
    add("-R", "--noread", action="store_true", help="do not read from Net Locator")
    add("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def apply_changes(config: RS109Config, args: argparse.Namespace) -> None:
    """Set every field given on the command line."""
    for option, field in FIELDS.items():
        value = getattr(args, option)
        if value is not None:
            setattr(config, field, value)


def format_config(config: RS109Config, length: int) -> str:
    """Describe the configuration as the tool prints it."""
    raw = config.to_bytes(length)
    return "\n".join(
        [
            f"  MMSI: {config.mmsi}",
            f"  Name: {config.name}",
            f"  TX interval (s): {config.interval}",
            f"  Ship type: {config.ship_type}",
            f"  Callsign: {config.callsign}",
            f"  VendorID: {config.vendor_id}",
            f"  UnitModel: {config.unit_model}",
            f"  UnitSerial: {config.serial_number} (may be battery level % on some buoys)",
            (
                f"  Reference point A (m): {config.ref_a} "
                f"(may be battery voltage {config.ref_a / 10:.1f}V on some buoys)"
            ),
            f"  Reference point B (m): {config.ref_b}",
            f"  Reference point C (m): {config.ref_c}",
            f"  Reference point D (m): {config.ref_d}",
            "",
            "[ " + ", ".join(f"0x{byte:02x}" for byte in raw) + " ]",
        ]
    )


def _check_password_action(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    """Reject password actions that would be ignored or would skip other work.

    A password change is a session of its own: the tool changes the password
    and stops, so it cannot be combined with reading, changing or writing the
    configuration.
    """
    actions = [
        name
        for name, given in (
            ("--setpass", args.setpass is not None),
            ("--clearpass", args.clearpass),
        )
        if given
    ]
    if not actions:
        return
    if len(actions) > 1:
        parser.error("--setpass and --clearpass cannot be used together")
    action = actions[0]
    if args.device is None:
        parser.error(f"{action} requires -d/--device")
    others = [
        option
        for option, given in (
            ("-W/--write", args.write),
            ("-R/--noread", args.noread),
            ("-E/--extended", args.extended),
        )
        if given
    ]
    others += [f"--{option}" for option in FIELDS if getattr(args, option) is not None]
    if others:
        parser.error(
            f"{action} cannot be combined with {', '.join(others)}: "
            "change the password and the configuration in separate runs"
        )


def main(argv: Sequence[str] | None = None) -> int:
    """Run the tool and return the process exit status."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.write and args.device is None:
        parser.error("-W/--write requires -d/--device")
    _check_password_action(parser, args)
    try:
        # Validate every value before talking to the device.
        apply_changes(RS109Config(), args)
    except ValueError as error:
        parser.error(str(error))

    try:
        return _run(args)
    except DeviceError as error:
        print(f"{parser.prog}: error: {error}", file=sys.stderr)
        return EXIT_DEVICE_ERROR
    except KeyboardInterrupt:
        print(f"{parser.prog}: interrupted", file=sys.stderr)
        return EXIT_INTERRUPTED


def _run(args: argparse.Namespace) -> int:
    """Carry out a validated command line."""
    length = EXTENDED_CONFIG_SIZE if args.extended else CONFIG_SIZE
    if args.device is None:
        print("Operating on default config:\n")
        config = RS109Config()
        apply_changes(config, args)
        print(format_config(config, length))
        return EXIT_OK

    port = open_port(args.device)
    try:
        device = RS109Device(port)
        device.login(args.password)

        if args.clearpass:
            device.clear_password(args.password)
            print("Password cleared successfully!")
            return EXIT_OK

        if args.setpass is not None:
            device.set_password(args.password, args.setpass)
            print("Password set successfully!")
            return EXIT_OK

        config = RS109Config() if args.noread else RS109Config(device.read_config(length))
        apply_changes(config, args)
        print(format_config(config, length))

        if args.write:
            device.write_config(config.to_bytes(length))
            print("Config written successfully!")
        return EXIT_OK
    finally:
        port.close()
