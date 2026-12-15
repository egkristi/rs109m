# Configuration interface and protocol

The manual says the programming port is for distributors only, to set the vessel name, MMSI, transmission interval, call sign and "other extension information". The protocol was worked out from the logs in [`logs/`](../logs/), recorded while the manufacturer's software talked to a buoy. The [`rs109m`](../src/rs109m/) package implements it: `device.py` holds the command set and `config.py` the byte map, and both module docstrings document the formats. The [audit report](audit-2026-12-13.md) describes how the layouts were checked against every capture.

> The buoy starts transmitting on the AIS channels shortly after power-on. Configure it inside a shielded box or with the RF output into a dummy load. The antenna is internal, so a metal enclosure is the practical option. See [Regulatory status](regulatory.md).

## Physical interface

| Item | Value |
|---|---|
| Connector | "Program" jack under the transparent base. Pinout not documented. See [Programming cable](hardware.md#programming-cable) |
| Serial settings | 115200 bit/s, 8 data bits, no parity, 1 stop bit |
| Timing | The init command must arrive within the first few seconds after power-on |
| Handshake | None. The `rs109m` tool toggles RTS once after opening the port to wake or reset the device, as the manufacturer's software does |

## Session

```mermaid
sequenceDiagram
    participant PC
    participant Buoy
    Note over Buoy: Switched on, accepts init for a few seconds
    PC->>Buoy: 59 01 42 06 "000000" (init with password)
    alt password correct (or zero length)
        Buoy-->>PC: 95 20
    else wrong password
        Buoy-->>PC: 95 21
    end
    PC->>Buoy: 51 40 (read 0x40 bytes)
    Buoy-->>PC: 25 40 + 64 bytes
    PC->>Buoy: 55 40 + 64 bytes (write)
    Buoy-->>PC: 75 40
```

The manufacturer's software opens and closes the port around every command and sends a fresh init before each one (see `logs/rs101.txt`).

## Commands

All values in hexadecimal. Passwords are ASCII digits.

| Command | Bytes sent | Reply | Notes |
|---|---|---|---|
| Init | `59 01 42 LL` + password | `95 20` OK, `95 21` wrong password | LL is the password length: 06, or 00 for no password |
| Clear password | `59 02 42 06` + current password | `95 20` | |
| Set password | `59 03 42 06` + current password + new password | `95 20` | Both passwords are 6 digits. Shorter ones are padded with "0" from the default |
| Read config | `51 NN` | `25 NN` + NN bytes | NN = 40 normally, up to FF |
| Write config | `55 NN` + NN bytes | `75 NN` | The whole block is written at once |

### Password

The default password is 000000. Valid passwords are 0–999999. An init with zero password length (`59 01 42 00`) is accepted on at least some units even when a password is set, so the password is no real protection.

## Configuration block

The normal block is 0x40 (64) bytes. Fields are bit-packed to save space. The table matches `src/rs109m/config.py`, which was verified against every capture in `logs/`.

| Bytes | Field | Encoding | Range | Software field |
|---|---|---|---|---|
| 0 | Transmit interval | Value × 30 s | 1–20 (30–600 s) | TX Timer |
| 1–4 | MMSI | Unsigned 32-bit, little-endian | 9 digits | MMSI |
| 5–24 | Name | 20 ASCII characters, upper case, padded with spaces | 20 characters | Name |
| 25–27 | Serial number and unit model | 24-bit little-endian value: serial in bits 0–19, unit model in bits 20–23 (high nibble of byte 27) | Serial 0–1048575, model 0–15 | VendorNum, VendorMode |
| 28–30 | Vendor ID | 18-bit little-endian value of 3 AIS 6-bit characters, first character in the highest bits. Short IDs are padded with spaces. Byte 30 bits 2–7 are not part of it | 3 characters | VendorId |
| 31 | Ship and cargo type | 8-bit value (AIS ship type) | 0–255 | ShipAndCargo |
| 32–37 | Call sign | 42-bit little-endian value of 7 AIS 6-bit characters, first character in the highest bits. Padded with spaces at the end; empty is stored as six 0xFF bytes | 7 characters | CallSign |
| 38–41 | Reference A, B, C, D | 30 bits, big-endian: A (9 bits), B (9), C (6), D (6) | A, B 0–511; C, D 0–63 | Reference point A–D |
| 42–63 | Unused | 0xFF | | |
| 64–255 | Extended area | Unknown, normally 0xFF | | Not shown |

Each field holds the value that goes into the matching field of AIS Message 24, with the same bit width. See [Radio and AIS](radio-and-ais.md#what-the-configuration-maps-to). Only the byte order differs between fields: little-endian for the serial/model, vendor ID and call sign values, and big-endian for the dimension word. The name is stored as plain ASCII and converted to 6-bit characters when sent.

The software also shows "Ship length (A+B)" and "Ship width (C+D)". These are computed and not stored.

### Battery fields

Some units overwrite configured values with battery data:

- **Reference A**: battery voltage in 0.1 V units (for example 74 = 7.4 V).
- **Serial number**: battery level in % on other variants.

On these units the transmitted value is presumably the battery data, whatever is configured. Which variant a buoy is can only be seen by receiving its messages. One RS-109M overwrote Reference A with 100 and transmitted it, on the charger and on battery, with unit model 0 and 1 (observed; see [Observed on hardware](#observed-on-hardware) and [Observed on the air](radio-and-ais.md#observed-on-the-air)).

### Extended area

`rs109m -E` reads and writes 0xFF bytes instead of 0x40. The main README notes that sending a write command without data can store bytes from an unknown memory region in the configuration, and that writing a copy of the default 0xFF-byte block restores it. The meaning of bytes 0x40–0xFE is unknown.

### Default and logged configurations

Decoded with the `rs109m` package:

| Field | Factory default (`DEFAULT_CONFIG` in `config.py`) | Unit in the logs (`rs000.txt`, `rs101.txt`) |
|---|---|---|
| Interval | 120 s | 240 s (4 min) |
| MMSI | 109040173 | 109040175 |
| Name | 109040173 | BLAH |
| Ship type | 0 | 1 |
| Call sign | BO12345 | AZ01234 |
| Vendor ID | RS | BYY |
| Unit model / serial | 0 / 1 | 0 / 0 |
| Reference A / B / C / D | 69 / 0 / 0 / 0 | 69 / 10 / 2 / 2 |

The manufacturer's software shows the same defaults (call sign BO12345, vendor ID "RS", serial 1), and a TX Timer of 2 minutes. "RS" likely stands for the manufacturer, Risen (see [Models and variants](models-and-variants.md)). A Reference A of 69 equals 6.9 V on units that report voltage there.

### Observed on hardware

Results from one unit (December 2026), configured with the `rs109m` tool through a CH340 USB serial adapter:

| Observation | Basis |
|---|---|
| The unit arrived with the factory default configuration except the MMSI and name: an MMSI in Ireland's MID range (250…), with the name set to the same number as text. It was not assigned to the buyer, so a new buoy may transmit someone else's MMSI until it is reconfigured | Observed |
| The buoy accepts a login only within a few seconds of power-up. Started before switching on, the tool logged in each time | Observed |
| With a low battery and no charger (green LED flashing slowly), the buoy did not answer a login, including right after power-up | Observed, once |
| The 255-byte read (`-E`) works. Its first 64 bytes equal the 64-byte read | Observed |
| A 64-byte write is confirmed with `75 40`. A read straight after it, in the same session, returns the written bytes | Observed |
| The written configuration survives a power cycle | Observed |
| Reference A (bytes 38–39) is live: 0 straight after power-up, then a value the buoy writes itself about a second later (100 on this unit, on the charger and on battery). Every other byte stays as written | Observed |
| Setting the unit model to 1 changed only byte 27, and did not change what the buoy writes into reference A or transmits as the length | Observed |
| Extended (`-E`) writes | Not tested |

## Manufacturer software

| Item | Description |
|---|---|
| Name | Net Locator PCSW V1.7 |
| Files | `ST_109M_SETTING.exe` and `RS_10xM_SETTING.exe`, functionally identical (different icon and default device name) |
| Platform | Windows, Qt. Starts under Wine on Linux, but serial communication did not work there |
| Availability | On request from the dealer. Some sellers bundle it with the programming cable |
| Fields | MMSI, Name, TX Timer; extended: ShipAndCargo, CallSign, VendorId, VendorMode, VendorNum, Reference point A–D; password change and clear; Chinese/English switch |
| Production mode | Increases the MMSI by one after each write, for programming a batch |

![programming software screenshot](../images/pcsw17_screenshot_en.png)

## Using the rs109m tool

The tool runs with [uv](https://docs.astral.sh/uv/). Full usage, options and exit codes are in the [main README](../README.md#configuration-tool).

```bash
uv run rs109m                                      # no device: decode the factory default
uv run rs109m -d /dev/ttyUSB0 > backup.txt         # read the configuration and keep a backup
uv run rs109m -d /dev/ttyUSB0 -i 600 -W            # change the interval to 600 s and write
```

Start the command, then switch the buoy on: it only accepts a login within a few seconds of power-up. Invalid values are rejected before the port is opened.

## Fixed bugs in the configuration tool

The original `rs109m.py` script had setter bugs that corrupted the configuration it wrote. The [audit of 13 December 2026](audit-2026-12-13.md) found them, and the `rs109m` package fixes each one with a regression test. Examples:

| Audit ID | Bug in the old script | Example |
|---|---|---|
| F01 | Call signs shorter than 7 characters shrank the config and shifted every later field | `-c LA123` corrupted references A–D |
| F03 | Setting the unit model kept the old model bits and erased the top bits of the serial number | Setting 5 and then 3 gave 7 |
| F04 | Setting reference A cleared only 4 of its 6 bits in byte 38 | 511 and then 0 read back as 384 |
| F05 | References accepted 512 (A, B) and 64 (C, D) | 64 for C read back as 0 |

A device configured with the old script may carry these errors. Read it with the current tool and check every field before relying on it.
