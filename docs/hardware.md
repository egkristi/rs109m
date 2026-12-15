# Hardware

The RS-109M is an orange plastic tube. The upper, narrow part holds the VHF antenna. The lower, wider part holds the circuit board and the battery pack. A screw-on transparent base closes the bottom end and covers the control panel.

All component identifications below come from the photos in [`images/`](../images/) and the datasheets in [`datasheets/`](../datasheets/). The board has not been traced, so the connections in the block diagram are inferred.

## Mechanical design

| Part | Description | Basis |
|---|---|---|
| Housing | Orange tube, 330 × 74 × 65 mm, 336 g with battery | Documented (manual) |
| Mounting | A flat tab on the side with two slots and a hole for lashing the buoy to a pole | Observed (product photos), manual installation diagram |
| Sealing | IPX7. A silicone O-ring seals the transparent base. The manual asks for it to be replaced when aged or damaged | Documented (manual) |
| Panel under the base | Rotary power switch, two DC jacks with rubber plugs, indicator LEDs seen through the base | Observed ([connector photo](../images/buoy_connectors.jpg)) |
| Power switch | The rotary disc carries a magnet that operates a reed switch inside the sealed housing, so no wire passes through the seal | Observed (main README) |
| Installation | Upright on a bamboo pole, about 1 m above the net, antenna up | Documented (manual) |

[![buoy connectors](../images/buoy_connectors_800px.jpg)](../images/buoy_connectors.jpg)

The manual's panel drawing labels the jacks "Charge" and "Program" and marks the switch positions "ON" and "OFF".

## Block diagram

Inferred from the photos and datasheets. Signal names in brackets are assumptions.

```mermaid
flowchart LR
    subgraph Panel["Panel under the transparent base"]
        CHG["Charge jack<br/>DC 9.2 V / 1 A"]
        PROG["Program jack<br/>UART 115200 8N1"]
        SW["Rotary switch<br/>with magnet"]
        LED["LEDs<br/>charge: red/yellow<br/>status: red/green"]
    end

    CHG --> PWR["Charging and power stage<br/>2 × SOIC-8, 2 × SS24,<br/>10 µH, R300/R250 shunts"]
    PWR <--> BAT["Battery<br/>2S Li-ion, 7.4 V<br/>2 × 18650"]
    SW -. magnet .-> REED["Reed switch"]
    BAT --> REED --> REG["3.3 V regulator<br/>(QFN + shielded inductor)"]
    BAT --> PA

    REG --> MCU["MCU<br/>STM32F103C8 footprint<br/>LQFP-48, unmarked"]
    REG --> RF["Si4463 transceiver<br/>+ reference oscillator"]
    REG --> GNSS["ATGM332D-5N-31<br/>GPS + BeiDou"]

    PATCH["Ceramic patch<br/>antenna"] --> GNSS
    GNSS -- "NMEA (TX only)" --> MCU
    MCU -- "[SPI]" --> RF
    RF --> PA["RF power amplifier<br/>2 × SOT-89 stages"]
    PA --> LPF["Low-pass filter<br/>air-core coils"]
    LPF --> ANT["Helical VHF<br/>antenna"]

    PROG -- "[RX/TX]" --> MCU
    BAT -- "divider to PB1" --> MCU
    MCU --> LED
    SWD["SWD pads<br/>G C D V"] --- MCU
```

## Components

| Function | Part | Basis | Notes |
|---|---|---|---|
| Microcontroller | Unmarked LQFP-48. Footprint and pinout match the STM32F103C8 | Observed (main README) | Carries no marking, so it may be a clone or another STM32-compatible part |
| MCU clock | HC-49/S crystal near the MCU, marking only partly legible ("7.3872" or "7.9872") | Observed | Exact frequency not confirmed |
| Radio IC | Silicon Labs Si4463, QFN-20 | Observed (main README) | Sub-GHz transceiver, see [below](#radio-ic-si4463) |
| Radio reference | Small 4-pad oscillator next to the Si4463 | Observed | Probably a TCXO. The spec's ±0.5 ppm stability is hard to meet with a plain crystal. Marking not legible |
| Power amplifier | Two SOT-89 RF transistors in cascade, with coils and capacitors for matching | Observed | Markings not legible in the photos. A large three-pad footprint between the stages looks unpopulated |
| Harmonic filter | Air-core coils and capacitors between the PA and the antenna feed | Observed | Typical LC low-pass filter |
| VHF antenna | Normal-mode helical whip in foam spacers, in the upper tube | Observed ([PCB photo](../images/pcb_complete.jpg)) | Soldered to the end of the board |
| GNSS receiver | ATGM332D-5N-31 (label: PN C10206, 5N-31) | Observed, datasheet | Model code 31 means GPS + BDS, AT6558 chip |
| GNSS antenna | Ceramic patch on the antenna end of the board | Observed | Faces up when the buoy stands upright |
| Battery | Two 18650 Li-ion cells in series, marked "ICR18650KD 2600mAh 3.7V" | Observed ([back of PCB](../images/pcb_back.jpg)) | The spec says 3000 mAh. Cells may differ between batches |
| Charging and power | Two SOIC-8 ICs (one marked "HAM SEMI"), two SS24 Schottky diodes, a 10 µH shielded inductor (marked 100), shunt resistors marked R300 (0.30 Ω) and R250 (0.25 Ω) | Observed | Consistent with a switch-mode 2-cell charger and/or converter. Parts not identified |
| Regulation | Small QFN with a shielded inductor; SOT-23 parts marked "432A" | Observed | Likely a switching regulator and TL432-type shunt references |
| Battery sense | Resistor divider (43k/56k or 47k/56k) to PB1 (pin 19) | Observed (main README) | Source of the battery value the buoy transmits as reference A. See [Length fix](#length-fix-disabling-the-battery-sense) |
| Debug port | Pads G, C, D, V (ground, SWCLK, SWDIO, VCC) | Observed (main README) | Not tested. See [Open questions](open-questions.md) |
| Indicators | Status LED red/green, charge LED red/yellow | Documented (manual) | See [LEDs](#leds) |

## PCB photos

[![pcb front side](../images/pcb_front_800px.jpg)](../images/pcb_front.jpg)

From left to right on the front side:

1. **Cap end**: charging and power section (the two SOIC-8 ICs, the 10 µH inductor, the SS24 diodes and the R300/R250 shunts), small parts at the board edge (probably the LEDs), and the wires to the jacks.
2. **Middle**: cable ties holding the battery pack on the back, the MCU with the SWD pads (G C D V) below it, the Si4463 and its oscillator above it, and the HC-49 crystal.
3. **RF section**: the two SOT-89 PA stages, matching coils, and the air-core low-pass filter along the top edge.
4. **Antenna end**: the ATGM332D GNSS module, the ceramic patch antenna, and the VHF antenna feed point.

[![pcb back side](../images/pcb_back_800px.jpg)](../images/pcb_back.jpg)

The back carries the two 18650 cells, wrapped in tape and held by cable ties, with foam pads at both ends.

## Power system

| Item | Value | Basis |
|---|---|---|
| Pack | 2 cells in series, 7.4 V nominal, about 6.0–8.4 V over the charge range | Documented (7.4 V), Inferred (range, generic Li-ion) |
| Low-battery indication | Green LED flashes slowly below 7.0 V (3.5 V per cell) | Documented (manual) |
| Charger | DC 9.2 V / 1 A adapter. 9.2 V is above the 8.4 V end-of-charge voltage of a 2-cell pack | Documented (manual), Inferred |
| Charge time | About 4–5 hours. Red LED while charging, yellow when full | Documented (manual) |
| Transmit current | 1.5 A or less | Documented (manufacturer website) |
| DC input during transmission | About 7.4 V × 1.5 A ≈ 11 W. For 5 W out, that is about 45 % PA efficiency | Inferred |

The manual says to switch the buoy off while charging.

### Power budget estimate

These are estimates from the published figures, not measurements.

| Quantity | Value |
|---|---|
| Energy in the pack (2600 mAh / 3000 mAh at 7.4 V) | about 19 Wh / 22 Wh |
| Average power over the claimed 360 hours | about 53 mW / 62 mW (7–8 mA at 7.4 V) |
| GNSS module, continuous tracking (datasheet: under 25 mA at 3.3 V) | about 83 mW |
| One AIS burst (one 26.7 ms slot at about 11 W) | about 0.3 J |
| Transmissions at a 3-minute interval, per day | 480 bursts, about 140 J (≈ 2 mW average), plus Message 24 bursts if sent |

The GNSS module alone needs more than the whole average budget. So the firmware must power the module down between fixes and wake it before each report. That fits the manual's "GPS/BeiDou update time", which is set together with the transmit interval. The radio bursts themselves cost very little. Most of the energy goes to getting a GNSS fix, so a short interval (30 s) drains the battery much faster than a long one.

## GNSS receiver

ATGM332D-5N-31 from Hangzhou ZhongKe Microelectronics, based on the AT6558 chip. From the [datasheet](../datasheets/ATGM332D-5N_en.pdf):

| Parameter | Value |
|---|---|
| Constellations (this variant) | GPS + BeiDou (BDS). No GLONASS |
| Time to first fix | Cold start 32 s or less, hot start 1 s or less |
| Sensitivity | Tracking −162 dBm, cold-start acquisition −148 dBm |
| Accuracy | 2.5 m CEP50 |
| Update rate | 1 Hz default, up to 10 Hz |
| Supply | 2.7–3.6 V, under 25 mA continuous at 3.3 V |
| Interface | UART, NMEA 0183, 9600 bit/s default |
| Size | 12 × 16 mm |

Only the module's TX line is connected to the MCU (main README). The MCU can therefore read NMEA sentences but cannot reconfigure the module, so the module runs its factory defaults. Power to the module is presumably switched by the MCU.

The manual says the green LED flashes while the buoy searches for a fix, and that more than 90 seconds without a fix means a reception problem, for example indoors.

## Radio IC (Si4463)

From the [datasheet](../datasheets/Si4464-63-61-60.pdf):

| Parameter | Value |
|---|---|
| Frequency range | 142–1050 MHz (AIS at 162 MHz is inside it) |
| Modulation | (G)FSK, 4(G)FSK, (G)MSK, OOK |
| Data rate | 100 bit/s to 1 Mbit/s |
| Output power | Up to +20 dBm (100 mW). Supports an external FET PA for +27 to +30 dBm with built-in ramp control |
| Receiver | −126 dBm sensitivity at low data rates; 64-byte RX and TX FIFOs |
| Supply | 1.8–3.6 V |
| Control | SPI |

The Si4463 is a transceiver, so the hardware could receive. Whether the firmware ever does (for example to sense the channel before transmitting) is unknown. See [Channel access](radio-and-ais.md#channel-access) and [Open questions](open-questions.md).

To reach 5 W (+37 dBm), the 100 mW from the Si4463 must be amplified by about 17 dB. That matches the two-stage SOT-89 amplifier on the board.

## LEDs

From the manual:

| LED | State | Meaning |
|---|---|---|
| Green | Quick flash | GPS positioning, battery above 7.0 V |
| Green | Slow flash | GPS positioning, battery below 7.0 V. Charge soon |
| Red | On | Transmitting AIS |
| Green and red | On together for 2 s | Power-on initialisation |
| Charge LED | Red / yellow | Charging / fully charged |

## Length fix: disabling the battery sense

Not tested by the authors of this documentation. Described here so it can be done later.

**The problem.** The firmware writes a battery reading into reference A (dimension to bow) after power-up and transmits it. Receivers show the length as A + B, so the buoy appears 70–100 m long whatever is configured. One unit showed 100 m on the charger and on battery (see [Observed on the air](radio-and-ais.md#observed-on-the-air)). No configuration setting changes this, and the firmware cannot be read out to patch it ([speters/rs109m #4, #12](sources.md#other-analyses-of-the-device)).

**The mod** (reported by the upstream author and three owners in issue #4, not tested here). The battery reaches the MCU's ADC pin (PB1, pin 19) through a two-resistor divider: one resistor from the battery side to the pin, one from the pin to ground. Remove only the battery-side resistor. The remaining resistor then pulls the pin to 0 V, the firmware measures 0, and reference A becomes 0.

1. Find the divider. Upstream issue #4 marks it on two board photos. Boards differ, so confirm on yours by measuring with the battery connected: the battery-side resistor has the pack voltage (about 7–8 V) on one end and a few volts on the other. The ground-side resistor runs from those few volts to ground.
2. Disconnect the battery and remove the battery-side resistor with a fine soldering iron and magnification.
3. Power up and read the config: reference A should stay 0.
4. Write the length into reference B and the width into C and D, for example `rs109m -d /dev/ttyUSB0 -W -A 0 -B 6 -C 1 -D 1` for a 5.6 × 2.2 m boat (AIS carries whole metres).

**Mistakes to avoid.**

- Removing the ground-side resistor instead puts the full pack voltage (up to 8.4 V) on a 3.3 V ADC pin, which can destroy the MCU.
- Removing both leaves the pin floating, so the reading, and the transmitted length, becomes random. One owner did this and had to solder one back.

**Expected effects.**

| Effect | Basis |
|---|---|
| Length shown as B alone (for example 6 m), width as C + D | Reported (issue #4) |
| Receivers draw the antenna at the bow, since A = 0 | Inferred (AIS geometry) |
| No battery information on receivers | Inferred |
| The status LED probably always shows low battery (slow green flash) | Inferred: the firmware sees 0 V |
| Any firmware action based on the voltage, such as a low-battery cut-off, no longer works, so the pack could run flat unnoticed. Keep it charged | Inferred, not known whether the firmware has one |
| Reversible by soldering the resistor back | Inferred |

A trimmer potentiometer in place of the divider could fake a fixed A, but the value drifts with temperature and supply, so the upstream author's simpler advice is to remove the one resistor.

This fixes only the length. The buoy is still not type-approved and still reports a fixed navigational status (see [Regulatory status](regulatory.md)).

### Firmware options for the length

Researched in December 2026 as an alternative to the resistor fix. Nothing was tried on hardware.

- **No firmware is available.** Neither the maker nor the known projects ([sources](sources.md#other-analyses-of-the-device)) have published source code or a binary.
- **The flash is probably read-protected.** The MCU has SWD pads (G, C, D, V), but the upstream author found read-out protection set on his unit ([speters/rs109m #12](https://github.com/speters/rs109m/issues/12)). On the STM32F1, removing the protection mass-erases the flash, so the original firmware is lost (ST PM0075). Whether a unit is protected can be checked without changing anything, by reading the option bytes with an ST-Link.
- **Patching** the reference A behaviour is possible only if the flash turns out readable. It would still be reverse-engineering work on an undocumented binary.
- **Replacement firmware** is possible in principle. [MAIANA](https://github.com/peterantypas/maiana), an open-source AIS transponder, uses the same Si446x radio family. But it means mapping the whole board (radio, PA, GNSS, LEDs, programming port) and writing AIS transmission and slot handling. The buoy has no receive path, so it cannot listen before transmitting. Months of work, and the result would still not be type-approved.

| Option | Fixes the length | Effort | Risk |
|---|---|---|---|
| Check the read-out protection (read only) | No, decides whether patching is possible | Small | None if only read |
| Patch the firmware, if readable | Yes | Large | Medium |
| Replacement firmware | Yes | Very large | Original firmware erased |
| [Resistor fix](#length-fix-disabling-the-battery-sense) | Yes | Small | Low, reversible |
| Type-approved Class B transponder | Yes, and legal | Purchase | None |

Conclusion: the resistor fix is the practical route and a Class B transponder the proper one. Firmware work is worth considering only if the read-out check finds the flash unprotected.

## Programming cable

The dealer's programming cable ([photo](../images/programming_cable.jpg)) has a USB-A plug at one end and two barrel plugs at the other.

| Side | Description | Basis |
|---|---|---|
| [Top of the USB board](../images/rs109m_usbserial_top.jpg) | Pads labelled TX, 5V, RX and GND. A crystal (X1) next to the USB plug | Observed |
| [Bottom of the USB board](../images/rs109m_usbserial_bot.jpg) | One SSOP-28 USB-to-serial chip and several small SOT-23 transistors | Observed |
| Chip type | 28 pins plus an external crystal fits a Prolific PL2303-type chip. Another user's cable enumerated as a CH341 serial converter, so cables vary | Inferred, other fork |
| Pinout at the buoy | Not documented. The cable may carry one data line per barrel plug, with the sleeve as ground, but this is unverified | Unknown |

The `rs109m` tool (`src/rs109m/device.py`) toggles RTS after opening the port. A comment in the code says this wakes or resets the device, as the manufacturer's software does.

## Charger

The adapter ([photo](../images/psu_usstyle.jpg)) is a small wall-plug switch-mode supply. The manual requires the supplied adapter with output DC 9.2 V / 1 A and warns that another adapter may damage the buoy. The manufacturer sells it as accessory AD-109M.
