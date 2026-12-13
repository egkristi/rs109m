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
| Which battery encoding does this unit use (Reference A, serial number or name)? | Variants differ | Decode Message 24B and compare with a voltmeter reading |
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
| Is the flash readable over SWD, or is read-out protection set? | Connect an ST-Link to the G/C/D/V pads and run OpenOCD with `target/stm32f1x.cfg`. Read the option bytes |
| What is stored in the extended area (bytes 0x40–0xFE)? | `rs109m.py -E` on several units, compare the results |
| Can the buoy be reprogrammed for 160.900 MHz and 100 mW (AMRD Group B)? | Would need a firmware dump or new firmware. Even then the device would need conformity assessment before legal use |

## Configuration tool

| Item | Status |
|---|---|
| Fix the setter bugs listed in [Known issues](configuration.md#known-issues-in-rs109mpy) | Open |
| Add round-trip tests for every field | Open |
