# Radio and AIS behaviour

This page covers what the RS-109M puts on the air and how that looks to other AIS users. Nothing here has been confirmed with an RF capture of an RS-109M. The analysis rests on the specifications, the configuration block and the AIS standards. [Open questions](open-questions.md) describes how to check it.

## RF parameters

| Parameter | Value | Basis |
|---|---|---|
| Frequencies | 161.975 MHz and 162.025 MHz | Documented (manual) |
| Modulation | GMSK, 9600 bit/s | Documented (manual) |
| Channel spacing and bandwidth | 25 kHz | Documented (manual, manufacturer) |
| Output power | 5 W (+37 dBm) | Documented (manual) |
| Frequency stability | ±0.5 ppm (about ±80 Hz at 162 MHz) | Documented (manual) |
| "Transmission frequency offset" | 1.8 kHz | Documented (manual). Probably the peak frequency deviation; meaning not stated |
| Transmit current | 1.5 A or less | Documented (manufacturer) |
| Transmit interval | 30–600 s in 30 s steps | Documented (manual), Observed (config block) |
| Antenna | Internal helical whip, vertical polarisation when upright | Observed |

## AIS in brief

AIS shares two VHF channels between all stations:

| Channel | Frequency | Marine channel |
|---|---|---|
| AIS 1 | 161.975 MHz | 87B |
| AIS 2 | 162.025 MHz | 88B |

Each channel is divided into one-minute frames of 2250 slots, so each slot is 26.67 ms long. A standard position report fits in one slot. Stations must not transmit at random:

- **Class A** ships use SOTDMA. They listen, find free slots and announce which slots they will use next.
- **Class B "CS"** units use CSTDMA (IEC 62287-1). They listen at the start of a slot and transmit only if the slot is free. They send position in Message 18 and static data in Message 24, at 2 W.
- **Class B "SO"** units use SOTDMA at 5 W.
- **AIS AtoN** (aids to navigation) send Message 21 and use MMSIs of the form 99MIDxxxx.

A Class B unit moving at 2 knots or less reports every 3 minutes, which is the same as the RS-109M's typical interval.

## What the configuration maps to

The configuration block (see [Configuration](configuration.md#configuration-block)) holds exactly the static data that a Class B unit sends in AIS Message 24. Every field has the same bit width:

| Config bytes | Field | Bits | Message 24 field | Part |
|---|---|---|---|---|
| 1–4 | MMSI | 30 used | MMSI (bits 8–37) | A and B |
| 5–24 | Name, 20 characters | 20 × 6 on air | Vessel name (bits 40–159) | A |
| 31 | Ship and cargo type | 8 | Ship type (bits 40–47) | B |
| 28–30 | Vendor ID, 3 characters | 18 | Vendor ID (bits 48–65) | B |
| 27 high nibble | Unit model code | 4 | Unit model code (bits 66–69) | B |
| 25–27 low 20 bits | Serial number | 20 | Serial number (bits 70–89) | B |
| 32–37 | Call sign, 7 characters | 42 | Call sign (bits 90–131) | B |
| 38–41 | Reference A, B, C, D | 9 + 9 + 6 + 6 | Dimension to bow, stern, port, starboard (bits 132–161) | B |

The manufacturer's software also names these fields as in the AIS standard ("ShipAndCargo", "VendorId", "VendorMode", "VendorNum", "Reference point A–D").

**Inferred:** the buoy announces itself as a Class B ship station. It most likely sends its position in Message 18 (Class B position report) and its static data in Message 24 Parts A and B. Message 18 has no fields that need configuring beyond the MMSI, which explains why the block contains nothing else. An RF capture would confirm this and also show the "CS unit" flag in Message 18 (see [Open questions](open-questions.md)).

The interval byte is the only setting that is not an AIS field. The manual lists both an "AIS signal transmission time interval" and a "GPS/BeiDou update time" of 0.5–10 minutes, but the software has only one "TX Timer" field. The two are therefore most likely the same setting: wake the GNSS, get a fix, transmit, sleep.

## How the buoy shows up on a receiver

Because it uses ship messages, the buoy appears on plotters and AIS apps as a vessel, not as a buoy or an aid to navigation:

| What the receiver shows | What it really is |
|---|---|
| A vessel symbol at the buoy's position | The net position |
| Vessel name | The configured name. Some brands rename themselves with the battery level, for example "…-NET-88%" |
| Ship type | The configured value. Default is 0 (not available) |
| Dimension to bow (Reference A) | On some units: battery voltage in 0.1 V. 7.4 V shows as 74 m. One RS-109M sent 100 on battery, possibly a percentage (see [Observed on the air](#observed-on-the-air)) |
| Ship length (A + B) | Reference A plus B. With A carrying the voltage, a buoy looks 70–85 m long |
| Serial number (Part B) | On some units: battery level in % |
| Speed and course | From GNSS. Near zero for a moored net, but drifting gear shows a speed |

Regulators and navigators object exactly to this. The US NTIA noted that such devices appear as ships rather than as fishing equipment, which causes dangerous confusion. AIS tracking projects now filter them by heuristics: names ending in a battery percentage or a voltage, ship type 0, and identical 10 × 10 m dimensions. See [Sources](sources.md#how-net-buoys-appear-on-receivers).

### Observed on the air

One unit, configured as a pleasure craft (ship type 37) with a 6-character call sign, references B = 0 and C = D = 1, was received by the Norwegian Coastal Administration's shore network and shown on its public NAIS service (December 2026):

| Shown on the receiver | Matches the configuration? |
|---|---|
| Name, ship type, call sign | Yes. The 6-character call sign shows without padding characters |
| Width (C + D) = 2 m | Yes: C and D are transmitted as configured |
| Length (A + B) = 100 m | No: B was 0, so the buoy transmitted A = 100, its own value, not the configured one. The same on the charger and on battery, and with unit model 0 and 1 |
| Transponder class: Class B | The buoy identifies as a Class B station |
| Navigational status: under way using engine | Fixed by the firmware, not configurable |
| Draught: not available | Class B messages have no draught field |

A = 100 on battery cannot be the pack voltage in 0.1 V: a full 2-cell pack is 8.4 V (84). A battery level in percent (100 = full, just after charging) fits better, but this is inferred. So on this firmware the length cannot be set or muted through the configuration: AIS reports "not available" only when A and B are both 0, and the firmware does not let A stay 0. See the [length fix](hardware.md#length-fix-disabling-the-battery-sense) for a hardware workaround.

### MMSI

The MMSI is freely configurable (any 9-digit number). The factory default configuration (`DEFAULT_CONFIG` in the `rs109m` package) uses 109040173, whose leading digits 109 are not an allocated country code (MID). Whatever number a user enters is either invented or belongs to another station, for example the fishing vessel itself. Neither is a valid identity for a net marker, and a ship's MMSI on a net makes the net look like that ship. ITU-R M.585-9 reserves identities starting with 979 for AIS-based AMRD Group B devices, which must use 160.900 MHz and not the AIS channels. See [Regulatory status](regulatory.md).

## Channel access

No documentation says that the RS-109M senses the channel or reserves slots. The Si4463 can receive, and the GNSS module provides the UTC time needed to find slot boundaries, so the hardware could implement carrier sense. Whether the firmware does is unknown.

If it does not, every report is a random transmission into a shared TDMA channel. That can collide with a ship's message in the same slot. Panbo reported that a similar net buoy (HAB-80) leaves out the receivers that real Class A and B units have, so it cannot listen before it transmits. The FCC advisory and the US Coast Guard also cite the risk of disrupting AIS traffic.

Whether the buoy uses both channels (alternating, as AIS stations do) or only one is also unconfirmed. The manual lists both frequencies.

## Range estimate

The manufacturer claims about 10 nautical miles. Two limits apply: the radio horizon and the path loss.

**Radio horizon.** With the buoy antenna about 1 m above the sea (as in the manual's installation diagram), d ≈ 4.12 × (√h₁ + √h₂) km:

| Receiving antenna height | Radio horizon |
|---|---|
| 2 m (small open boat) | 9.9 km = 5.4 nm |
| 5 m | 13.3 km = 7.2 nm |
| 10 m | 17.1 km = 9.3 nm |
| 20 m (large vessel) | 22.5 km = 12.2 nm |

**Path loss.** Close to the sea surface, the plane-earth model (L = 40 log d − 20 log h₁ − 20 log h₂, d and h in metres) fits better than free space. With h₁ = 1 m, h₂ = 10 m, isotropic antennas and no cable loss:

| Distance | Path loss | Received at 5 W (+37 dBm) | at 2 W (+33 dBm) | at 100 mW (+20 dBm) |
|---|---|---|---|---|
| 2 nm | 123 dB | −86 dBm | −90 dBm | −103 dBm |
| 5 nm | 139 dB | −102 dBm | −106 dBm | −119 dBm |
| 10 nm | 151 dB | −114 dBm | −118 dBm | −131 dBm |

A typical Class B receiver is specified to about −107 dBm, and good AIS receivers reach −110 to −115 dBm. On these assumptions, 5 W reaches roughly 5–8 nm, and 10 nm needs a high, sensitive receiving station. A legal AMRD Group B device (100 mW, antenna 1 m or less above the sea) is meant for short range, which is part of the reason for the limit.

These are rough estimates. Waves, the buoy's tilt, antenna efficiency and the receiver all change the result.

## Comparison with other AIS-type devices

| Device type | Channels | Power | Channel access | Messages | Identity |
|---|---|---|---|---|---|
| RS-109M | AIS 1 / AIS 2 | 5 W | Unknown, no evidence of carrier sense | Class B type (18 + 24), inferred | Any configured MMSI |
| Class B "CS" (IEC 62287-1) | AIS 1 / AIS 2 | 2 W | CSTDMA | 18, 24 | Ship MMSI |
| Class B "SO" (IEC 62287-2) | AIS 1 / AIS 2 | 5 W | SOTDMA | 18, 19, 24 | Ship MMSI |
| AIS AtoN | AIS 1 / AIS 2 | Varies | FATDMA / RATDMA | 21 | 99MIDxxxx |
| AMRD Group B (net marker, ITU-R M.2135) | 160.900 MHz (channel 2006) | 100 mW e.i.r.p. max, antenna 1 m max | Per M.2135 | Per M.2135 Annex 5 | 979xxxxxx |
