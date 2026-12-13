# Regulatory status

This is a summary of public sources, not legal advice. Rules differ between countries and change over time. Check with the national authority before using any radio device at sea.

## Summary

| Jurisdiction | Status of AIS-channel net buoys like the RS-109M | Source |
|---|---|---|
| International (ITU) | Net markers are AMRD Group B. Since WRC-19, Group B may use only 160.900 MHz (channel 2006), at 100 mW e.i.r.p. or less, with the antenna 1 m or less above the sea | CEPT ECC/DEC/(22)02 explanatory memorandum, ITU-R M.2135 |
| CEPT (Europe) | ECC/DEC/(22)02 of 1 July 2022 harmonises AMRD. Legacy Group B devices on AIS 1 / AIS 2 should no longer be placed on the market, and their use is not tolerated after 31 December 2024 | ECC/DEC/(22)02, Nkom |
| Norway | Using the AIS frequencies to mark fishing gear has never been allowed without a permit, and is not allowed now | Nkom, Frekvensforum 2025 |
| USA | Marketing, sale and use of non-compliant AIS fishing net buoys is prohibited (FCC Enforcement Advisory 2018-04) | FCC DA 18-1211 |

## Why regulators object

AIS is a collision-avoidance system. The FCC, the US Coast Guard and NTIA give these reasons:

- The buoys appear as ships, not as fishing gear, so navigators cannot tell a net from a vessel that must be avoided.
- They are not type-tested to ITU-R M.1371 and the IEC equipment standards.
- They can occupy AIS slots without coordination and disrupt traffic. Panbo reported that one such buoy (HAB-80) has no receiver at all.
- They send an identity without the navigational information that AIS users rely on.

## International: WRC-19, ITU-R M.2135 and M.585

- **AMRD** (autonomous maritime radio devices) are devices at sea that transmit on their own, such as net markers, diver locators and man-overboard (MOB) devices.
- **Group A** enhances the safety of navigation (for example DSC-capable MOB devices and mobile aids to navigation). Group A may use AIS 1, AIS 2 and DSC channel 70.
- **Group B** does not enhance the safety of navigation. The IMO placed fishnet markers in this group.
- WRC-19 limited Group B to 160.900 MHz (channel 2006), at most 100 mW e.i.r.p., with the antenna at most 1 m above the sea surface.
- **ITU-R M.2135** describes the technical characteristics of AMRD. Annex 3 covers Group B devices that use AIS technology, and Annex 5 lists their harmonised messages.
- **ITU-R M.585-9** (2022) limits AIS-based Group B identities to the prefix 979. The remaining six digits are a pseudorandom number set by the manufacturer.

The RS-109M breaks every one of these limits: it transmits on AIS 1 / AIS 2, at 5 W, with any MMSI, and presents itself as a ship.

## Europe: ECC/DEC/(22)02

The ECC decision of 1 July 2022 implements the WRC-19 rules in CEPT countries. It states that legacy Group B devices that use AIS 1 and AIS 2 should no longer be placed on the market, and sets a time limit for tolerating those already in use. Several national authorities and manufacturers give that limit as 31 December 2024.

The decision also affects AIS-only MOB devices without DSC, which is why it is often discussed in that context.

## Norway

Nkom (the Norwegian Communications Authority) presented the following at Frekvensforum 2025:

- It has never been permitted to use the AIS frequencies for marking fishing gear without a permit, and it is not permitted now.
- CEPT decided in 2022 that AIS-frequency fishing gear marking is not allowed after 31 December 2024.
- Alternatives: VHF on 160.900 MHz, allowed under the general authorisation regulation (fribruksforskriften) § 29a, or equipment that uses 4G/5G or satellite.

An AIS transmitter on a vessel needs a ship radio licence from the Norwegian Maritime Authority (Sjøfartsdirektoratet). The RS-109M is not a Class B transponder: it is not tested to IEC 62287-1, and it has no known CSTDMA. It is therefore not a substitute for one on a boat.

## USA

- **FCC Enforcement Advisory No. 2018-04 (DA 18-1211, 28 November 2018)**: AIS channels are reserved for marine navigation safety, and FCC rules do not authorise AIS devices for marking fishing nets. Anyone selling the buoys should stop, and owners should not use them. Violations can bring significant monetary penalties.
- **WT Docket No. 21-230 (2021)**: the FCC asked whether to authorise fishing-equipment markers on the AIS channels or on 160.900 MHz. The US Coast Guard and NTIA opposed allowing them on the AIS channels and pointed to channel 2006 and ITU-R M.2135. The sources reviewed here show no authorisation for the AIS channels.

## Claims in listings

Listings for the RS-109M claim CE, FCC and RoHS certification, and listings for similar buoys cite "EC62287-1". Panbo suspects a typo. The real Class B standard is IEC 62287-1, and nothing suggests these buoys meet it. The FCC advisory describes the buoys as non-compliant and not certified. Treat certification claims in listings as unverified.

## Legal alternatives

| Option | Description |
|---|---|
| AMRD Group B on 160.900 MHz | Net markers that follow ITU-R M.2135: at most 100 mW e.i.r.p., antenna at most 1 m up, 979 identity. They are shown on dedicated receivers, not on the ships' AIS displays. In Norway covered by fribruksforskriften § 29a |
| Cellular or satellite trackers | GNSS trackers that report over 4G/5G or satellite. Named by Nkom as an alternative |
| AtoN-based net markers with regional approval | Panbo (2020) describes an SRT buoy tracker based on a certified Type 1 AIS AtoN, sold as the em-trak BT100. It shows as a buoy, not a ship, and was legal in Europe with an EU certificate. Check current approval in your country |

For tracking your own boat, use a type-approved Class B transponder with an MMSI from your ship radio licence.
