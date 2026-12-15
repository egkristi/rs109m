# Open questions

What is still unknown about the RS-109M, and how it could be checked. Any test that makes the buoy transmit must be done with the RF contained: in a closed metal box, or with the antenna replaced by a 50 Ω dummy load through an attenuator. A transmitting buoy on the AIS channels interferes with real ships. See [Regulatory status](regulatory.md).

Receiving AIS is legal and harmless. An RTL-SDR dongle with [AIS-catcher](https://github.com/jvde-github/AIS-catcher), or a dAISy receiver, is enough for most of the radio questions.

## Radio behaviour

| Question | Why it matters | How to check |
|---|---|---|
| Which message types does it send (18, 19, 24A/B, or something else)? | Confirms that it poses as a Class B ship | Shielded buoy, receiver next to it inside the box or through a small coupling loop. Decode the NMEA `!AIVDM` sentences |
| Is the "CS unit" flag in Message 18 set? | Shows whether it claims to be a carrier-sense Class B unit | Same capture, decode bit 141 of Message 18 |
| Does it alternate between AIS 1 and AIS 2? | AIS stations alternate. A buoy that uses one channel only loads it more | Capture both channels and compare timestamps |
| How often is Message 24 sent compared to Message 18? | Affects channel load and battery life | Count messages over an hour |
| Does it listen before transmitting? | Without carrier sense, it collides with ships at random | Watch the supply current for an RX phase before each burst, or sniff the SPI bus to the Si4463 |
| Which battery encoding does this unit use (Reference A, serial number or name)? | Variants differ | Partly answered: one unit transmits Reference A = 100 on battery and on the charger, so it is not the pack voltage in 0.1 V; possibly a percentage. See the [device note](ANALYSIS-20261213-143851.md#on-air-results). Log Message 24B over a long run on battery |
| Real output power and spectrum | The spec says 5 W. Harmonics and the frequency error matter for interference | Dummy load with attenuator, power meter or spectrum analyser |

## Hardware

| Question | How to check |
|---|---|
| Which transistors form the PA? | Read the SOT-89 markings with a magnifier or microscope |
| What does the large three-pad footprint between the PA stages hold, if anything? | Look at the board at an angle, or measure continuity |
| What is the reference oscillator's frequency, and is it a TCXO? | Read the marking under a microscope, or measure with a frequency counter |
| What is the HC-49 crystal's frequency? | Read the marking, or measure on the MCU's OSC pins |
| Which charger and regulator ICs are used? | Read the SOIC-8 and QFN markings under magnification |
| Is the GNSS module powered down between fixes? | Measure current over one interval. The [power budget](hardware.md#power-budget-estimate) says it must be |
| What is the pinout of the "Program" jack? | Continuity from the jack to the MCU's UART pins (PA9/PA10 on an STM32F103) |
| Is the MCU a genuine STM32F103 or a clone? | Read the device ID over SWD |

## Firmware

| Question | How to check |
|---|---|
| Is the flash readable over SWD, or is read-out protection set? | Connect an ST-Link to the G/C/D/V pads and run OpenOCD with `target/stm32f1x.cfg`. Read the option bytes only: removing the protection mass-erases the flash, firmware included (ST PM0075). The upstream author found it set on his unit ([speters/rs109m #12](https://github.com/speters/rs109m/issues/12)). Not checked on this repository's unit |
| What is stored in the extended area (bytes 0x40–0xFE)? | `rs109m -E` on several units, compare the results |
| Can the firmware be patched so it stops putting the battery reading into reference A? | Only if the flash is readable (question above). No firmware source or binary has been published by the maker or the known forks. See [Firmware options](ANALYSIS-20261213-143851.md#firmware-options-for-the-length) |
| Can the buoy be reprogrammed for 160.900 MHz and 100 mW (AMRD Group B)? | Would need a firmware dump or new firmware. Even then the device would need conformity assessment before legal use |

## Configuration tool

The open items from the [audit of 13 December 2026](audit-2026-12-13.md#open-items) that need hardware:

| Question | How to check |
|---|---|
| What does the buoy transmit for a call sign shorter than 7 characters? (O3) | Partly answered: a 6-character call sign (LE7902) showed correctly on the Norwegian shore network, 13 December 2026. The raw padding character (space or `@`) needs a decoded Message 24B |
| Is the interval in `logs/rs013.txt` 7 or 10 minutes? (O3, O6) | Program byte 0 = `0x14`, time the transmissions |
| Do `-E` reads and writes work as expected? (O3) | Read with `-E`, write the same block back, read again and compare |
| Does the device accept a read right after a write in the same session? (O4) | **Yes**, on one unit (13 December 2026): a 64-byte write followed by a read in the same session returned the written bytes, and they survived a power cycle (charger connected throughout). See the [device note](ANALYSIS-20261213-143851.md#hardware-write-tests). Extended (`-E`) writes are still untested |
