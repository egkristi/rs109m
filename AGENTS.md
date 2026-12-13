# AGENTS.md

Instructions for AI coding agents working in this repository. `CLAUDE.md` imports this file. Human contributors follow [CONTRIBUTING.md](CONTRIBUTING.md); this file adds what an agent needs on top.

## Project

The `rs109m` package is a command-line tool and library that reads and writes the configuration of the RS-109M "Net Locator" AIS buoy over a USB serial adapter. The rest of the repository is reverse-engineering material.

| Path | Contents |
|---|---|
| `src/rs109m/sixbit.py` | AIS six-bit character set and packing |
| `src/rs109m/config.py` | `RS109Config`: the configuration memory and its fields |
| `src/rs109m/device.py` | `RS109Device`: the serial protocol; `open_port()` |
| `src/rs109m/cli.py` | The `rs109m` command (`main()` validates and reports errors, `_run()` does the work) |
| `tests/` | pytest suite; `tests/fakes.py` holds `FakeBuoy`, an in-memory device, and a real captured config |
| `logs/` | Serial captures from the manufacturer's software. Reference data: never edit |
| `docs/README.md` | Index of the device documentation, with quick facts and key findings |
| `docs/users-manual.md` | Transcription of the printed user's manual. Reproduced as printed, spelling included: change only its "Remarks" section |
| `docs/hardware.md`, `docs/radio-and-ais.md`, `docs/configuration.md`, `docs/regulatory.md`, `docs/models-and-variants.md`, `docs/open-questions.md`, `docs/sources.md` | Device documentation. Mark how each fact is known (documented, observed, inferred, claimed) and keep `configuration.md` consistent with `config.py` and `device.py` |
| `docs/audit-*.md` | Audit reports |
| `datasheets/`, `images/`, `default-config.txt` | Hardware documentation |
| `.github/` | CI workflow and Dependabot configuration |

This repository is a fork of Sönke J. Peters' original project and has **no licence**. Don't add a `LICENSE` file, licence metadata, `authors` metadata or copyright headers: those are decisions for the copyright holders.

## Environment

Use [uv](https://docs.astral.sh/uv/) for everything. Never `pip install` into the system Python.

| Command | Purpose |
|---|---|
| `uv sync` | Create `.venv` with runtime and dev dependencies from `uv.lock` |
| `uv run rs109m ...` | Run the tool |
| `uv add <pkg>` / `uv add --dev <pkg>` | Add a dependency (updates `pyproject.toml` and `uv.lock`) |
| `uv lock --upgrade` | Refresh pinned versions |
| `uv build` | Build the sdist and wheel |

`pyserial` is the only runtime dependency. Don't add runtime dependencies unless the user asks.

## Definition of done

A change is finished only when all of these hold:

1. All four checks pass, exactly as CI runs them:

   ```bash
   uv run ruff format --check
   uv run ruff check
   uv run mypy
   uv run pytest
   ```

   `pytest` enforces 100% branch coverage and treats warnings as errors.
2. Every bug fix has a regression test, and you have confirmed that the test fails without the fix (run it against the previous code). Every new feature has tests for normal use, limits and errors.
3. User-visible changes are recorded under "Unreleased" in `CHANGELOG.md`.
4. If a CLI option changed, the `--help` block in `README.md` is regenerated from `COLUMNS=80 uv run rs109m --help`.
5. If a convention in this file changed, this file is updated in the same branch.

Never make a check pass by weakening it. Don't lower the coverage threshold, add entries to the ruff ignore lists, relax mypy settings, or skip tests. If a suppression really is needed, make it narrow and give a reason: `# noqa: S105 (reason)` or `# type: ignore[code]`.

## Code conventions

- **Python:** 3.11 or newer (`requires-python = ">=3.11"`, the oldest CPython release that still gets security fixes). Use modern syntax (`X | None`, built-in generics).
- **Layers:** `sixbit.py` and `config.py` are pure (no I/O). Only `device.py` touches the serial port. Only `cli.py` prints, and only `cli.py` decides exit codes.
- **Types:** every function is fully annotated and passes `mypy --strict`. Don't use `Any`; use `object` or a `Protocol`. `device.SerialPort` is the protocol that both a real port and `FakeBuoy` satisfy.
- **Docstrings:** Google style, as ruff's pydocstyle checks. Module docstrings document formats, such as the byte map in `config.py` and the command table in `device.py`. Keep them correct when the code changes.
- **Errors:**
  - Setters raise `ValueError` with a message that names the field and the problem, and leave the config unchanged.
  - `device.py` raises `DeviceError`, and wraps `serial.SerialException` in it.
  - `cli.py` turns these into `rs109m: error: ...` on stderr with exit status 1 (device or port), 2 (invalid input) or 130 (interrupted).
  - Validate all input before opening the port.
- **No silent changes to input:** reject what doesn't fit instead of truncating, wrapping or dropping it. The one deliberate exception is the interval, which is clamped to 30–600 s and rounded down to 30 s steps (documented in its setter).
- **Constants:** name magic numbers (field sizes, limits, masks with meaning) as module constants. Bit masks inside a field's own getter and setter are fine inline.
- **CLI flags are a user interface:** don't rename or remove them.
- **Formatting:** ruff format, 100-character lines.

## Domain reference

### Config memory

The manufacturer's software reads and writes 0x40 bytes; `-E` uses 0xff. Multi-byte integers are little-endian. These layouts were verified against the captures in `logs/` (see `docs/audit-2026-12-13.md`).

| Byte(s) | Field | Encoding |
|---|---|---|
| 0 | TX interval | Seconds / 30 |
| 1–4 | MMSI | Integer, 0–999999999 |
| 5–24 | Name | 20 ASCII characters, upper case, space padded |
| 25, 26, 27 bits 0–3 | Serial number | 20-bit integer |
| 27 bits 4–7 | Unit model | 0–15 |
| 28–30 | Vendor ID | 3 six-bit characters, space padded. Char 0: byte 29 bits 4–7 and byte 30 bits 0–1. Char 1: byte 28 bits 6–7 and byte 29 bits 0–3. Char 2: byte 28 bits 0–5. Byte 30 bits 2–7 are not part of it |
| 31 | Ship type | 0–255 |
| 32–37 | Call sign | 7 six-bit characters, space padded at the end, then reversed and packed. Empty is stored as six `0xff` bytes. Byte 37 bits 2–7 are spare, not an eighth character |
| 38–41 | References A, B, C, D | 9 + 9 + 6 + 6 bits: A = byte 38 bits 0–5 and byte 39 bits 5–7; B = byte 39 bits 0–4 and byte 40 bits 4–7; C = byte 40 bits 0–3 and byte 41 bits 6–7; D = byte 41 bits 0–5 |
| 42 onwards | Unused | `0xff` |

Six-bit packing is little-endian: character `i` occupies bits `6i` to `6i+5`, counting from bit 0 of the first byte. The character set is `sixbit.CHARSET`. Some buoys report battery level (%) in the serial number, and battery voltage in 1/10 V in reference A.

Known gaps: the log headers of `rs013`, `rs015` and `rs016` disagree with their own bytes (header typos), and no capture shows a call sign shorter than 7 characters. What the device transmits for a padded call sign is unverified.

### Serial protocol

115200 baud, 8N1. The device only accepts a login within a few seconds of power-up.

| Command | Request | Reply |
|---|---|---|
| Login | `59 01 42 <len> <password>` (`len` 0 bypasses the password) | `95 20` |
| Clear password | `59 02 42 06 <password>` | `95 20` |
| Set password | `59 03 42 06 <old> <new>` | `95 20` |
| Read config | `51 <n>` | `25 <n> <n bytes>` |
| Write config | `55 <n> <n bytes>` | `75 <n>` |

Passwords are up to six digits, padded to six with `0`. Each command is tried 3 times. A wrong password falls back to the zero-length login.

## Testing

- There is no hardware in an agent's environment. Test the protocol with `FakeBuoy` (via the `buoy`, `make_buoy` and `connect` fixtures), never with a real port.
- Take test data from the captures in `logs/` (as `LOGGED_CONFIG` and the vendor ID table do), not from values worked out by hand.
- For config fields, check that the value round-trips, that setting it leaves every other field and the config length unchanged, and both range limits.
- For CLI changes, test stdout, stderr and the exit status, and check that invalid input never reaches the device (`connect.port_name is None`).
- `uv run rs109m <options>` without `-d` is a safe manual end-to-end check.

## Hardware safety

The buoy transmits on the marine AIS channels (see the warning in `README.md`).

- Only run the tool against a real device (`-d`) when the user asks. `-W`, `--setpass` and `--clearpass` change the device, so each run needs the user's explicit go-ahead.
- Before any write, save a read-only dump: `uv run rs109m -d <port> > backup.txt`.
- Opening the port needs the user to be in the `dialout` group. Never change system permissions yourself; ask the user.

## Git workflow

### Branches

Never commit directly to `main`.

1. Before changing anything, start a branch from `main` named after the work in short kebab-case, e.g. `fix-callsign-padding`:

   ```bash
   git switch -c <branch> main
   ```

2. Commit on the branch, following the commit rules below. Every commit must pass the four checks.
3. When the work meets the definition of done, merge it with a merge commit, so the branch stays visible in the history:

   ```bash
   git switch main
   git merge --no-ff <branch> -F <message-file>
   ```

   `git merge -F -` does not read stdin, so write the message to a file first. The merge message summarises what the branch delivers and lists its commits.
4. Delete the merged branch: `git branch -d <branch>`.

Don't push, rebase or force-update anything that has been pushed unless the user asks. CI runs on pushes to `main` and on pull requests.

### Commits

- Make one commit per feature or fix. Don't mix unrelated changes in one commit. A refactor that must not change behaviour gets its own commit, separate from the fixes.
- Subject line: imperative mood, at most 72 characters, e.g. "Fix unit model setter corrupting the serial number".
- Body: what was wrong or missing, why it matters (the user-visible effect, with a concrete example), how the change fixes it, and how it was verified.
- Commit `pyproject.toml` and `uv.lock` together. Never commit generated files (`.venv/`, `.coverage`, `dist/`, caches); `.gitignore` covers them.
