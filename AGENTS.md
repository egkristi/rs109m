# AGENTS.md

Instructions for AI coding agents working in this repository.

## Project

`rs109m.py` is a single-file Python CLI that reads and writes the configuration of the RS-109M "Net Locator" AIS buoy over a USB serial adapter. Everything else in the repo is reverse-engineering material.

| Path | Contents |
|---|---|
| `rs109m.py` | The tool: 6-bit packing helpers (`toxbit`/`fromxbit`), the `RS109_config` class, and the CLI in the `__main__` block |
| `README.md` | User documentation, hardware notes, protocol notes and the `--help` output |
| `default-config.txt` | Default 64-byte config |
| `logs/` | Raw serial captures from the manufacturer's Windows software. Source data: do not edit |
| `datasheets/`, `images/` | Component datasheets and photos |

## Environment (uv)

Dependencies are managed with [uv](https://docs.astral.sh/uv/). Never `pip install` into the system Python.

- `uv sync`: create `.venv` and install the versions pinned in `uv.lock`
- `uv run rs109m.py --help`: run the tool
- `uv run python -c '...'`: run ad-hoc checks in the project environment
- `uv add <pkg>` / `uv remove <pkg>`: change dependencies (updates `pyproject.toml` and `uv.lock`)
- `uv lock --upgrade`: refresh the pinned versions

The only runtime dependency is `pyserial`. Don't add others unless the user asks.

## Code conventions

- Stay compatible with Python 3.8 (`requires-python = ">=3.8"`). No newer syntax or APIs such as `match`, `X | Y` type unions, `list[int]` annotations or `str.removeprefix`.
- Keep it one directly runnable script: both `./rs109m.py` and `uv run rs109m.py` must work.
- `serial` is imported inside the `__main__` block on purpose, so `RS109_config` can be imported and tested without pyserial or hardware. Keep it there.
- Indent with 4 spaces. Don't add tabs.
- Each config field is a getter/setter pair exposed as a `property`. A setter must change only its own bits and leave neighbouring fields untouched. Validate ranges against the field's real bit width (a 9-bit field allows 0 to 511).
- The CLI flags are a user interface: don't rename or remove them. When you add or change one, update the `--help` block in `README.md`.

## Config memory map

The tool works on a 0x40-byte block (0xff bytes with `-E`). Multi-byte integers are little-endian.

| Byte(s) | Field | Encoding |
|---|---|---|
| 0 | TX interval | seconds / 30 (30 to 600 s) |
| 1 to 4 | MMSI | 32-bit integer |
| 5 to 24 | Name | 20 ASCII characters, upper case, space padded |
| 25, 26, low nibble of 27 | Serial number | 20-bit integer |
| High nibble of 27 | Unit model | 0 to 15 |
| 28 to 30 | Vendor ID | 3 six-bit characters, irregular packing (see `get_vendorid`) |
| 31 | Ship type | 0 to 255 |
| 32 to 37 | Call sign | Six-bit AIS characters, stored reversed |
| 38 to 41 | Reference A, B, C, D | 9 + 9 + 6 + 6 bits, packed across byte boundaries (see the `refa` to `refd` setters) |
| 42 onwards | Unused | 0xff |

Some buoys report battery level (%) in the serial number and battery voltage (1/10 V) in reference A.

## Serial protocol

115200 baud, 8N1. The device only accepts a login in the first few seconds after power-up.

| Command | Bytes sent | Reply |
|---|---|---|
| Login | `59 01 42 <len> <password digits>` (`len` 0 bypasses the password) | `95 20` |
| Clear password | `59 02 42 06 <password>` | `95 20` |
| Set password | `59 03 42 06 <old> <new>` | `95 20` |
| Read config | `51 <n>` | `25 <n> <n bytes>` |
| Write config | `55 <n> <n bytes>` | `75 <n>` |

## Testing

There is no automated test suite, and there is no hardware in an agent's environment.

- Test config handling by round-tripping values through `RS109_config` without a device. Check that setting one field leaves every other field unchanged, and test both range limits. For example:

  ```bash
  uv run python -c 'from rs109m import RS109_config as C; c = C(bytearray(C.default_config)); c.sernum = 0xABCDE; c.unitmodel = 4; assert (c.unitmodel, c.sernum) == (4, 0xABCDE)'
  ```

- Pass a copy of the default config, as above. `RS109_config()` with no argument uses the class-level `default_config` bytearray itself, so its setters would modify it.
- Running `uv run rs109m.py <options>` without `-d` applies the options to the built-in default config and prints the result. It is a safe end-to-end check of the CLI.

## Hardware safety

The buoy is a radio transmitter on the marine AIS channels (see the warning in `README.md`).

- Only run the tool against a real device (`-d`) when the user asks you to. Read-only runs are fine when asked. `-W`, `--setpass` and `--clearpass` change the device, so each run needs the user's explicit go-ahead.
- Before any write, save a read-only dump of the current config as a backup.
- Opening the serial port needs the user to be in the `dialout` group. Don't change system permissions yourself; ask the user.

## Git workflow

### Branches

Never commit directly to `main`. Do all work on a branch and merge it into `main` when it is done.

1. Start a branch from `main` before changing anything. Name it after the work in short kebab-case, e.g. `uv-setup` or `fix-refa-setter`:

   ```bash
   git switch -c <branch> main
   ```

2. Commit on the branch, following the commit rules below.
3. When the work is complete and verified, merge it into `main` with a merge commit, so the branch stays visible in the history:

   ```bash
   git switch main
   git merge --no-ff <branch>
   ```

   In the merge commit message, summarise what the branch delivers and list its commits.
4. Delete the merged branch: `git branch -d <branch>`.

Don't push, rebase or force-update anything that has been pushed unless the user asks.

### Commits

- Make one commit per feature or fix. Don't mix unrelated changes, such as a dependency change and a bug fix, in one commit.
- Subject line: imperative mood, at most 72 characters, e.g. "Fix unit model setter corrupting the serial number".
- Body: explain what was wrong or missing, why it matters (the user-visible effect), and how the change fixes it.
- Commit `pyproject.toml` and `uv.lock` together. Never commit `.venv/`.
