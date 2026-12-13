# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Installable Python package with an `rs109m` command and `python -m rs109m`;
  `RS109Config`, `RS109Device` and `open_port` can be used as a library.
- `--version` option.
- A transcription of the printed user's manual in `docs/users-manual.md`.
- Device documentation under `docs/`: hardware, radio and AIS behaviour, the
  configuration protocol, regulatory status, models and variants, open
  questions and sources.
- Test suite (pytest, 100% branch coverage) built on an in-memory buoy and on
  configs captured from real devices.
- Ruff formatting and linting, strict mypy, GitHub Actions CI on Linux, Windows
  and macOS, and Dependabot.
- Dependency management with uv (`pyproject.toml`, `uv.lock`).

### Changed

- Python 3.11 or newer is required (3.8–3.10 are end-of-life).
- Run the tool as `uv run rs109m` (or install it with `uv tool install .`)
  instead of `./rs109m.py`.
- Errors go to stderr as `rs109m: error: ...`. Exit status is 0 on success,
  1 for port or device failures, 2 for invalid input, 130 when interrupted.
- All input is validated before the serial port is opened, and `-W` without
  `-d` is rejected up front.
- Invalid values are rejected with a clear message instead of a traceback or a
  silent change: MMSI outside 0–999999999, ship type outside 0–255, names
  over 20 characters, call signs over 7 characters, vendor IDs over 3
  characters, and characters AIS cannot transmit.
- Short vendor IDs are padded with spaces, as the manufacturer's software does.
- Serial port errors explain the cause; "permission denied" suggests joining
  the `dialout` group, and a failed login mentions the power-up window.

### Fixed

- The call sign could show an extra character made from unused bits
  (`1BO12345` for `BO12345`), and hid characters other than letters and
  digits. It now shows exactly the seven stored characters, without their
  padding.
- `--setpass` and `--clearpass` without `-d` exited with success but
  changed nothing; combined with `-W` or field options, they changed the
  password and silently skipped the rest. Such combinations, and using both
  options together, are now rejected before the port is opened.
- Call signs shorter than 7 characters shrank the config and shifted every
  later field, which `-W` then wrote to the device.
- Names longer than 20 characters grew the config and shifted every later
  field.
- Setting the unit model kept the old model bits and erased the top four bits
  of the serial number.
- Lowering reference A left stale high bits behind.
- References A–D accepted 512 and 64, which wrapped to wrong values.
- Vendor IDs containing digits or spaces were decoded wrongly.
- Setting a vendor ID printed a debug line.
- Reading a device whose name field holds non-ASCII bytes crashed.
- `-E` without a device read wrote 240 bytes for a 255-byte block.
