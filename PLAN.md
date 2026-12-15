# RS-109M follow-up plan

Open work after the [audit of 13 December 2026](docs/audit-2026-12-13.md) and the first read of a real buoy ([device note](docs/ANALYSIS-20261213-143851.md)). Fixes already made are in the audit, not here.

Each item below was checked against the code on 13 December 2026; **Evidence** shows how. Priorities:

- **P1:** can mislead the operator, or loses data, in normal use.
- **P2:** wrong results for unusual input or library users.
- **P3:** documentation.

For every code change, follow the [definition of done](AGENTS.md#definition-of-done): a regression test shown to fail on the old code, the four checks, and CHANGELOG and README updates where behaviour changes.

## P1: operator safety

### 1. Reject option combinations that silently skip work

**Done:** `e40b69e`.

`_run()` in [cli.py](src/rs109m/cli.py) returns early or ignores options:

- `--setpass` or `--clearpass` without `-d` prints the default config and exits 0. No password is changed, and nothing says so.
- `--setpass`/`--clearpass` with `-W` (or with field options) changes the password and returns before writing. The write is silently skipped.
- `--setpass` together with `--clearpass` does only the clear.

**Evidence:** `rs109m --setpass 1234` and `rs109m --clearpass` both exit 0 with no device.

**Fix:** in `main()`, before the port is opened, reject each combination with `parser.error` (exit 2). Offline previews (field options without `-d`) keep working. Tests check exit 2, the stderr message, empty stdout and that the port is never opened (`connect.port_name is None`).

### 2. Save and restore raw configuration images from the CLI

A usable backup today needs a script: the CLI prints a decoded listing and a hex array, and cannot write a raw image back. `backups/restore_backup.py` (local, not in git) does both, but it has only been tested against `FakeBuoy`.

**Proposal (needs the owner's OK, since it adds CLI options):**

- `--save FILE`: write exactly the bytes read (64, or 255 with `-E`) to `FILE`, refusing to overwrite an existing file.
- `--load FILE`: use a raw image as the starting config instead of reading the device. Writing it still needs `-W` and `-d`. Reject files that are not 64 or 255 bytes, and a 64-byte file with `-E`.
- After `-W`, read the config back and compare, ignoring reference A, which the buoy overwrites with its battery voltage (bytes 38–39; see the device note). Only once item 9 confirms that a read after a write works.

Document in README and [configuration.md](docs/configuration.md) that `-R -W` starts from the built-in defaults, not from the device, and that a 64-byte backup cannot restore bytes 64–254 after an extended (`-E`) write.

### 3. Decode the call sign without inventing or hiding characters

**Done:** `0004f9f`. `@` at the end is treated as padding, as AIS uses it.

The getter decodes all 48 bits of bytes 32–37, which is 8 six-bit groups, and then drops every character that isn't a letter or digit. Bytes 32–37 hold 7 characters (42 bits); the top 6 bits of byte 37 are spare.

- Spare bits that happen to hold a valid character add an eighth character: spare bits `0x31` turn `BO12345` into `1BO12345`.
- Characters the device may really hold, such as `@` (unused) or punctuation, are hidden instead of shown.

**Fix:** decode exactly 7 groups. Strip only the padding the setter adds (trailing spaces, and the `0xff` "not set" form). Keep the raw image unchanged. Test with the empty form, nonzero spare bits, and every captured call sign.

## P2: robustness

### 4. Validate library input instead of silently adjusting it

AGENTS.md says to reject what doesn't fit instead of silently changing it. Three entry points do change their input:

| Call | Now | Should |
|---|---|---|
| `RS109Config(data)` with more than 255 bytes | silently cut to 255 | raise `ValueError` |
| `RS109Config.to_bytes(-1)` / `to_bytes(300)` | 254 / 255 bytes | raise `ValueError` outside 0–255 |
| `pad_password("1234567")`, `("12ab")`, `("")` as a new password | `123456`, `12ab00`, `000000` | raise `ValueError` unless 1–6 ASCII digits (0–6 for a current password), as the CLI does |

Test the exact boundaries, and that invalid values send nothing to the device.

### 5. Report an uncertain password change as uncertain

`set_password` and `clear_password` retry up to 3 times. If the first attempt is applied but its acknowledgement is lost, the retries use the old password, fail, and the tool reports "the device refused". In fact the password has already changed.

**Fix:** if an attempt got no reply at all, say the outcome is unknown and how to check, for example by logging in with the new password. Extend `FakeBuoy` to apply a change and drop its ACK, and cover both commands.

### 6. Retry short reads, and keep port setup errors clean

- `read_config` accepts a reply when the 2-byte header matches, then fails without a retry if the payload is short. Reading is harmless to repeat, so retry the whole command. Don't do this for writes.
- In `open_port()`, the final `port.timeout = 3` is outside the `try`. If pyserial raises there, the user gets a traceback and the port stays open. Move it inside. Setting RTS can also raise a plain `OSError`, so catch that too.
- Short writes are not an issue: pyserial's blocking `write()` either sends everything or raises `SerialTimeoutException`, which is already turned into a `DeviceError`. Not needed.

### 7. Show the name exactly

The name getter strips leading spaces as well as the trailing padding, and prints control bytes (such as a newline) raw, which can break the listing. Strip only trailing spaces, and escape control bytes in the output as non-ASCII bytes already are (`\xNN`).

## P3: documentation

### 8. Correct the evidence record

- [configuration.md](docs/configuration.md) gives the extended area as bytes 64–255. A 255-byte read covers 0–254, so it is 64–254.
- [hardware.md](docs/hardware.md) says the firmware "must" power the GNSS module down between fixes. That is an inference from an estimated power budget, so say "probably", and match [open questions](docs/open-questions.md).
- Add to open questions what the first hardware session found: the 255-byte read works, reference A is live and read 10.0 V (above a full 2-cell pack, so the scaling or charger state is unknown), and extended writes, persistence and on-air content are still untested.

## Decisions and hardware tests

### 9. Hardware tests before trusting writes

In this order, with RF shielding or a dummy load, and a fresh read-only backup first:

1. A dry run of the restore (`backups/restore_backup.py` without `--write`). Confirms the comparison on real hardware. **Passed** 13 December 2026: only reference A differed.
2. One 64-byte write of the unchanged backup, then a read in the same session. Confirms that a write and a read-back work in one session, which item 2's verification needs. **Passed** 13 December 2026: the buoy confirmed the write, and the read-back matched except reference A. A pre-write dump was saved first.
3. Power-cycle and read again. Confirms the write persists. **Passed** 13 December 2026: after switching off and on, only reference A differed.
4. With an AIS receiver: what is transmitted for a short (padded) call sign, and as reference A. **Partly done** 15 December 2026 via the Norwegian shore network: the 6-character call sign shows correctly, and reference A is transmitted as the buoy's own value (100), not the configured one. The raw padding character still needs a decoded Message 24B.

Each write needs the owner's explicit go-ahead at the time (AGENTS.md, Hardware safety).

### 10. The buoy's identity in the repository

The device note includes this buoy's MMSI in its hex dump, field table and restore commands. It was pushed after the owner was told it contained the MMSI. Whether to anonymize future notes is the owner's choice. Rewriting git history to remove it is a separate decision.

### 11. Licence

Unchanged: no licence or authorship metadata until the copyright holders decide ([audit O1](docs/audit-2026-12-13.md#open-items)).

## Dropped from the previous version

- *Back up the same extent that will be written*, as documentation only: replaced by item 2, which makes it a tool feature.
- *Handle partial writes*: pyserial already sends the whole frame or raises (item 6).
- *Keep the device identity out of tracked examples*, as a to-do: now a decision (item 10), since the owner chose to publish it.
