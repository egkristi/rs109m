# Contributing

Thanks for helping improve the RS-109M configuration tool. This guide covers
the development setup, the checks every change must pass, and the git
workflow.

## Setup

Install [uv](https://docs.astral.sh/uv/). It installs the right Python, the
runtime and development dependencies, and the package itself in editable mode:

```bash
uv sync
```

## Project layout

| Path | Contents |
|---|---|
| `src/rs109m/sixbit.py` | AIS six-bit character packing |
| `src/rs109m/config.py` | `RS109Config`: the configuration memory and its fields |
| `src/rs109m/device.py` | `RS109Device`: the serial protocol; `open_port()` |
| `src/rs109m/cli.py` | The `rs109m` command |
| `tests/` | pytest suite; `tests/fakes.py` has an in-memory buoy |
| `logs/` | Serial captures from the manufacturer's software (reference data, never edited) |
| `docs/` | Device documentation (index in `docs/README.md`), the user's manual transcription and audit reports |

## Checks

Every change must pass all of these, exactly as CI runs them:

```bash
uv run ruff format --check
uv run ruff check
uv run mypy
uv run pytest
```

`uv run ruff format` and `uv run ruff check --fix` fix most style findings.
`pytest` fails if branch coverage drops below 100%.

## Tests

- Every bug fix comes with a regression test that fails without the fix.
- Every new feature comes with tests for its normal use, limits and errors.
- Test the protocol against `FakeBuoy` (in `tests/fakes.py`), not against
  real hardware.
- Prefer test data taken from the captures in `logs/` over values worked out
  by hand.

## Git workflow

1. Create a branch from `main`, named after the work in kebab-case:
   `git switch -c fix-callsign-padding main`.
2. Make one commit per feature or fix, with an imperative subject of at most
   72 characters and a body that explains what was wrong, why it matters and
   how the change fixes it.
3. Commit `pyproject.toml` and `uv.lock` together.
4. Merge into `main` with `git merge --no-ff`, and a merge message that
   summarises the branch.
5. Record user-visible changes under "Unreleased" in `CHANGELOG.md`.

## Hardware

The RS-109M is a radio transmitter on the marine AIS channels; see the warning
in the README. Test with RF shielding or a dummy load, keep a read-only backup
of the config before writing, and never write an MMSI you are not entitled to
use.
