# RS-109M documentation

The RS-109M "AIS Net Locator" is a battery-powered beacon meant to be tied to a fishing net. It gets its position from GPS/BeiDou and broadcasts it on the two AIS channels, so the net shows up on a shipborne AIS receiver or chart plotter. As shipped it only transmits; it has no data output and does not display other AIS targets.

These documents collect what is known about the device: what is inside it, what it sends, how it is configured, and where it may and may not be used. They build on the findings in the [main README](../README.md) and the [protocol logs](../logs/).

> Using this device on the AIS channels is not permitted in the USA, in CEPT countries after 31 December 2024, or in Norway. Read [Regulatory status](regulatory.md) before powering one up outside a shielded test setup.

## Documents

| Document | Content |
|---|---|
| [Hardware](hardware.md) | Mechanical design, block diagram, component list, power system, GNSS, radio IC, programming cable |
| [Radio and AIS](radio-and-ais.md) | RF parameters, which AIS messages the configuration maps to, how the buoy appears on receivers, channel access, range and battery estimates |
| [Configuration](configuration.md) | Serial protocol, command set, password handling, byte-level map of the configuration block, manufacturer software, known issues in `rs109m.py` |
| [Regulatory status](regulatory.md) | ITU (WRC-19, M.2135, M.585), CEPT ECC/DEC/(22)02, Norway, USA, and legal alternatives |
| [Models and variants](models-and-variants.md) | Manufacturer, model family, resellers, differing specifications, manual versions |
| [User's manual](users-manual.md) | Transcription of the printed leaflet that comes with the buoy |
| [Open questions](open-questions.md) | What is still unknown, and how to test it safely |
| [Sources](sources.md) | All references used |

## Quick facts

| Item | Value | Basis |
|---|---|---|
| Manufacturer | Quanzhou Risen Electronics Co., Ltd., Fujian, China (brand "RECENT") | Manufacturer website |
| Model family | RS-107M, RS-108M (10 W), RS-109M, RS-110M | Manufacturer website |
| Function | Transmit-only AIS position beacon for fishing nets | Manual |
| Transmitter | 5 W, 161.975 / 162.025 MHz, GMSK 9600 bit/s, 25 kHz channels | Manual |
| Transmit interval | 0.5–10 min, stored in 30 s steps | Manual, config block |
| Positioning | ATGM332D-5N-31 module, GPS + BeiDou | PCB photo, datasheet |
| Radio IC | Silicon Labs Si4463 with a discrete power amplifier | PCB photo |
| Microcontroller | Unmarked LQFP-48, footprint of STM32F103C8 | PCB photo |
| Battery | 2-cell Li-ion, 7.4 V nominal. Spec: 3000 mAh. Examined unit: 2 × 18650 cells marked 2600 mAh | Manual, PCB photo |
| Charger | DC 9.2 V / 1 A, 4–5 hours | Manual |
| Runtime | More than 360 hours, more than 15 days at a 3-minute interval | Manual |
| Size and weight | 330 × 74 × 65 mm, 336 g | Manual |
| Sealing | IPX7 | Manual |
| Configuration | Serial 115200 8N1 on the "Program" jack, default password 000000 (bypassable) | Logs, `rs109m.py` |
| On a receiver | Appears as a vessel, with battery voltage in a ship-dimension field | Analysis of the config block |

## Key findings

1. **The manufacturer is identified.** The RS-109M is made by Quanzhou Risen Electronics ("RECENT"), which sells four AIS net locator models. The vendor ID "RS" in the default configuration fits that name. See [Models and variants](models-and-variants.md).
2. **The configuration block is AIS Message 24.** Every field after the name (ship type, vendor ID, unit model, serial number, call sign, dimensions A–D) has exactly the bit width of the matching field in AIS Message 24 Part B. The buoy therefore presents itself as a Class B ship station. See [Radio and AIS](radio-and-ais.md#what-the-configuration-maps-to).
3. **Battery voltage is sent as a ship dimension.** Some units put the voltage (in 0.1 V) in "Reference A", the distance from the antenna to the bow. A buoy at 7.4 V is therefore shown with 74 m to the bow. Other variants put a battery percentage in the serial number or the name.
4. **The battery differs from the spec.** The examined unit holds two 18650 cells marked 2600 mAh, not 3000 mAh.
5. **The GPS must be switched off between fixes.** The GNSS module alone draws more power than the battery can supply on average over the claimed 360 hours. See the [power budget](hardware.md#power-budget-estimate).
6. **The claimed 10 nm range is optimistic.** With the antenna about 1 m above the sea, the radio horizon is about 9 nm to a receiver antenna 10 m up, and a simple path-loss estimate gives 5–10 nm. See [Range](radio-and-ais.md#range-estimate).
7. **Use is not permitted.** Fishing net markers are AMRD Group B. They belong on 160.900 MHz at no more than 100 mW e.i.r.p., not on the AIS channels. See [Regulatory status](regulatory.md).
8. **`rs109m.py` has setter bugs.** Setting the unit model code ORs the new value into the old one, and lowering Reference A can leave old bits set (511 then 0 reads back as 384). See [Known issues](configuration.md#known-issues-in-rs109mpy).

## How sure is each statement?

The documents mark how each fact is known:

- **Documented**: stated in a datasheet, the manual, or an official document.
- **Observed**: seen in a photo, a protocol log, or by running the code.
- **Inferred**: concluded from the above. The reasoning is given.
- **Claimed**: stated by a seller or a listing, not checked.
