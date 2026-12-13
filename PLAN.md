# RS-109M audit follow-up

Open work from the review of `8c99a9a`. The [earlier audit](docs/audit-2026-12-13.md)
records fixes already made; those are not backlog items. The numeric field layouts
matched the captures. Prioritize actions that can report the wrong outcome or leave
an operator without a usable backup.

## First: protect backups and make CLI outcomes trustworthy

- [ ] **Keep the device identity out of tracked examples.** The [device note](docs/ANALYSIS-20261213-143851.md)
  explains why backups are private but includes the same identity in its raw hex,
  decoded fields, prose and restore example. Remove or consistently anonymize all
  representations; label any replacement as illustrative. Preserve the non-identifying
  observations. Earlier Git copies are a separate owner decision, not part of this edit.
- [ ] **Back up the same extent that will be written.** Update the [README](README.md),
  [configuration guide](docs/configuration.md) and [agent instructions](AGENTS.md)
  together. Show how to save a successful 64-byte or 255-byte read under the ignored
  backup directory. Explain that the CLI prints a decoded listing and hex, not a
  directly importable image. Document how to check the byte count and how a raw
  image differs from the listing. Make clear that `-R -W` starts from factory
  defaults, and that a 64-byte backup cannot recover the extra 191 bytes of an
  extended write.
- [ ] **Reject CLI combinations that silently skip an operation.** In the
  [CLI](src/rs109m/cli.py), require a device for password changes, reject set and
  clear together, and reject a password action combined with a configuration write
  or settings that would be ignored. Keep offline configuration previews working.
  [CLI tests](tests/test_cli.py) should assert status 2, an actionable stderr message,
  empty stdout and no port access for each conflict.

## Serial protocol and public API

- [ ] **Report uncertain password changes accurately.** In the [device layer](src/rs109m/device.py),
  distinguish a rejection from a missing reply. If a request may have been applied,
  a later failed retry using the old password does not establish refusal. Extend the
  [fake buoy](tests/fakes.py) or a focused test double to apply a change and drop its
  acknowledgement. Cover both set and clear; neither may report a known outcome when
  the evidence is inconclusive.
- [ ] **Retry incomplete reads.** Accept a read only when both header and payload
  are complete within an attempt. In the [protocol tests](tests/test_device.py),
  cover a truncated first response followed by success and a permanently short
  response that exhausts the retry limit. Do not generalize read retries to writes.
- [ ] **Handle partial writes and port setup failures.** Define what a complete
  transport write returns. Do not treat a short count or an unknown count as proof
  that a whole frame was sent, or blindly replay a partially sent mutation. Keep
  post-open configuration, including RTS and final timeout setup, inside the cleanup
  and error-translation path. Test a short write and a post-open OS error; the latter
  should close the port and produce the normal device-error diagnostic, not a traceback.
- [ ] **Validate library passwords before I/O.** Match the CLI's ASCII digit and
  length rules, including rejecting an empty new password. Preserve documented
  defaults and right-padding for valid short values. Test that invalid values send
  nothing rather than being truncated or transformed into a different password.

## Configuration data integrity

- [ ] **Reject impossible image lengths.** In the [configuration model](src/rs109m/config.py),
  retain the documented short-input overlay but reject input longer than 255 bytes
  and export lengths outside 0–255. Exercise the exact boundaries and the negative
  length case in the [model tests](tests/test_config.py).
- [ ] **Decode text without inventing or hiding data.** Strip only trailing name
  padding, preserve leading spaces, and escape embedded control bytes in CLI output
  without changing the raw image. Decode exactly seven call-sign groups (42 bits);
  unused high bits must not produce an eighth character. Cover the empty sentinel,
  nonzero spare bits, and a name containing an interior newline.

## Correct the evidence record

- [ ] In the [configuration guide](docs/configuration.md) and [radio analysis](docs/radio-and-ais.md),
  correct the extended offsets to 64–254 inclusive. Distinguish storage width from
  on-air width (MMSI and name), and the reporting interval from Message 24 fields.
- [ ] In the [variant comparison](docs/models-and-variants.md), distinguish the
  supported interval from the byte's representational capacity. In the
  [power budget](docs/hardware.md), do not infer that GNSS sleep is mandatory from
  an upper bound on current consumption; update the [summary](docs/README.md) and
  [open questions](docs/open-questions.md) accordingly.
- [ ] Reconcile the [device note](docs/ANALYSIS-20261213-143851.md) with the
  [open questions](docs/open-questions.md): a 255-byte read succeeded on one unit;
  extended writes and persistence were not tested. Reference A changed between
  reads; voltage scaling, actual transmitted values, channel use, power and short
  call-sign behavior were not measured in that session.

## Decisions and hardware-dependent verification

- [ ] Before implementing automatic write verification, establish whether the
  device supports a same-session read after a write. Account for confirmed live
  bits without masking neighboring settings. Keep this separate from offline
  regression work; a fake-device test cannot establish persistence or RF behavior.
- [ ] Leave licensing and redistribution to the copyright holders, as noted in the
  [earlier audit](docs/audit-2026-12-13.md#open-items). Do not add licence metadata
  as a technical fix.

For each implementation fix, follow the [repository definition of done](AGENTS.md#definition-of-done):
demonstrate the regression against the previous code, run the four checks, and update
user-facing documentation and the changelog where behavior changes. Keep original
captures unmodified.
