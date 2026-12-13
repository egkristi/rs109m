"""Command-line interface: ``rs109m``."""

import argparse
import re
from collections.abc import Sequence

from rs109m.config import CONFIG_SIZE, EXTENDED_CONFIG_SIZE, RS109Config
from rs109m.device import PASSWORD_LENGTH, DeviceError, RS109Device, open_port


def build_parser() -> argparse.ArgumentParser:
    """Return the argument parser."""
    parser = argparse.ArgumentParser(
        prog="rs109m", description="RS-109M Net Locator AIS buoy configurator"
    )
    add = parser.add_argument
    add("-d", "--device", help="serial port device (e.g. /dev/ttyUSB0)")
    add("-m", "--mmsi", help="MMSI")
    add("-n", "--name", help="ship name")
    add("-i", "--interval", help="transmit interval in s [30..600]")
    add("-t", "--type", help="ship type, eg sail=36, pleasure craft=37")
    add("-c", "--callsign", help="call sign")
    add("-v", "--vendorid", help="AIS unit vendor id (3 characters)")
    add("-u", "--unitmodel", help="AIS unit vendor model code")
    add("-s", "--sernum", help="AIS unit serial num (some buoys report battery level %% here)")
    add(
        "-A",
        "--refa",
        help="Reference A (distance AIS to bow (m); some buoys report battery voltage here)",
    )
    add("-B", "--refb", help="Reference B (distance AIS to stern (m)")
    add("-C", "--refc", help="Reference C (distance AIS to port (m)")
    add("-D", "--refd", help="Reference D (distance AIS to starboard (m)")
    add("-P", "--password", help="password to access Net Locator")
    add("--setpass", help="set new password (use -P for current password, default 000000)")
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
    return parser


def apply_changes(config: RS109Config, args: argparse.Namespace) -> None:
    """Set every field given on the command line."""
    fields = {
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
    for option, field in fields.items():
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
            f"  Reference point A (m): {config.ref_a} "
            f"(may be battery voltage {config.ref_a / 10:.1f}V on some buoys)",
            f"  Reference point B (m): {config.ref_b}",
            f"  Reference point C (m): {config.ref_c}",
            f"  Reference point D (m): {config.ref_d}",
            "",
            "[ " + ", ".join(f"0x{byte:02x}" for byte in raw) + " ]",
        ]
    )


def main(argv: Sequence[str] | None = None) -> int:
    """Run the tool and return the process exit code."""
    args = build_parser().parse_args(argv)
    length = EXTENDED_CONFIG_SIZE if args.extended else CONFIG_SIZE
    config = RS109Config()
    device = None
    port = None

    try:
        if args.device is not None:
            port = open_port(args.device)
            device = RS109Device(port)

            if args.password is not None and not re.fullmatch(
                f"[0-9]{{0,{PASSWORD_LENGTH}}}", args.password
            ):
                print(
                    f"Password: incorrect format, should match [0-9]{{0,{PASSWORD_LENGTH}}}"
                )
                return 1

            device.login(args.password)

            if args.clearpass:
                device.clear_password(args.password)
                print("Password cleared successfully!")
                return 0

            if args.setpass is not None:
                if not re.fullmatch(f"[0-9]{{1,{PASSWORD_LENGTH}}}", args.setpass):
                    print(
                        "New password: incorrect format, should match "
                        f"[0-9]{{1,{PASSWORD_LENGTH}}}"
                    )
                    return 1
                device.set_password(args.password, args.setpass)
                print("Password set successfully!")
                return 0

            if not args.noread:
                config = RS109Config(device.read_config(length))
        else:
            print("Operating on default config:")
            print()

        apply_changes(config, args)
        print(format_config(config, length))

        if device is not None and args.write:
            device.write_config(config.to_bytes(length))
            print("Config written successfully!")
        elif args.write:
            print("Must supply serial device with -d option.")
            return 1
    except DeviceError as error:
        print(error)
        return 1
    finally:
        if port is not None:
            port.close()
    return 0
