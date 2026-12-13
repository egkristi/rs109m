# AIS Net Locator User's Manual (RS-109M)

Transcription of the printed user's manual that came with an RS-109M bought on AliExpress in 2026. The leaflet is titled "AIS Net Locator User's Manual" and does not print the model number. Text and tables below are reproduced as printed, including the original spelling.

[![AIS Net Locator User's Manual](../images/rs109m_users_manual_800px.jpg)](../images/rs109m_users_manual.jpg)

## Unpacking and Checking the Equipment

Please carefully unpack the product and check the main equipment and accessories listed in the following table.

| Item | Quantity |
|---|---|
| Net Locator | 1 |
| User's Manual | 1 |
| AC Adaptor | 1 |

## Main Features

- GPS and BeiDou dual mode high precise positioning. The Net Locator location information can be displayed on AIS Receiver.
- Battery power information can be displayed on AIS Receiver.
- AIS signal transmission time interval can be set from 0.5 minutes to 10 minutes.
- IPX7 Waterproof.
- Charging once can work continuously for more than 15 days (The transmission interval is set to 3 minutes).
- Easy to bundle, easy to power ON/OFF.

## Panel Description

1. Internal Antenna
2. Transparent Base
3. Programming Port
4. Charging Port
5. Power Switch
6. Charging Indicator Light (Red and Yellow)
7. Operating Indicator Light (Red and Green)

The panel drawing shows the two ports under the transparent base marked "Charge" and "Program", and the power switch with "ON" and "OFF" positions. See also the [connector photo](../images/buoy_connectors.jpg).

※NOTE:

- The programming port is only for distributors to set vessel name, MMSI code and transmission time interval, call sign and other extension information.
- Never remove the panel or it will cause water ingress.

## Charging the Battery Pack

Charge the battery before using.

- Insert the adaptor to the AC power output.
- Rotate to remove the transparent base.
- Open the charging port cover. Insert the adaptor output terminal to the charging port to start charging. Red light on during the charging.
- Yellow light on when full charging. The charging time is about 4–5 hours.
- Rotate to fix the transparent base tightly after charging to make sure waterproof.

※NOTE:

- Power OFF when charging.
- Never shot circuit the charging port.
- Please use the supplied adaptor (output DC9.2V/1A) to charge, or the Net Locator may be damaged.

## Power ON/OFF

- Power ON: Switch the power button to ON. Red and green lights on for 2 seconds and then off to enter the normal operating mode.
- Power OFF: Switch the power button to OFF.

## Operating Indicator Light Description

| Indicator Light | Status | Description |
|---|---|---|
| Green Light | Quick Flash | The voltage is higher than 7.0V while GPS positioning. |
| Green Light | Slow Flash | The voltage is lower than 7.0V while GPS positioning. Please charge the device in time. |
| Red Light | Light Up | Enter the AIS signal transmission mode. |
| Green & Red Lights | Light up simultaneously | Boot initialization. |

## Main Technical Specifications

| Items | Specifications |
|---|---|
| Output Power | 5W |
| Operating Time | >360 Hours |
| Li-ion Battery (DC7.4V) | 3000mAh |
| Weight (with battery) | 336g |
| Frequency Range | 161.975MHz;162.025MHz |
| Frequency Stability | ±0.5ppm |
| Operating Temperature | −20℃ ~ +60℃ |
| GPS/BeiDou Update Time | 0.5 Minutes~10 Minutes (Can be set) |
| Dimensions (W\*D\*H) | 330mm\*74mm\*65mm |
| Transmission Frequency Offset | 1.8kHz |
| Frenquency Spacing | 25kHz |
| Baud Rate | 9600bps(GMSK) |

## Note

- GPS green flashes constantly. If the GPS status lasts more than 90sec, then GPS works abnormally. Please check if the GPS receiving signal in the environment is affected by obstructions, such as using indoors.
- Extending the transmission time interval can increase the standby and operating time effectively. Users can contact with distributors to set according to demand.
- Please rotate to fix the transparent base tightly.
- Please contact distributors for replacement if the silicone waterproof ring is aging or damaged.

## Installation Diagram

The drawing shows the Net Locator tied to a bamboo pole that stands up through the fishing net, with a heavy object at the bottom of the pole. Labels in the drawing:

- Bamboo Pole
- Pull a fixed nylon rope through the hole, knotted at one end, the other end fixed on the bamboo pole.
- The height distance between net locator and fishing net is about 1 meter.
- Fixed Rope
- Knot tight.
- Fishing Net (with Buoys)
- Tighten the heavy object.

NOTE: The net locator should be as vertical as possible, perpendicular to the sea level with the internal antenna upturned, so as to achieve the best communication effect.

## Remarks (not part of the manual)

- The settable interval of 0.5–10 minutes matches the 30–600 s range of `rs109m.py -i` (stored in 30 s steps, see [Configuration](configuration.md#configuration-block)).
- 161.975 MHz and 162.025 MHz are the two AIS channels, AIS 1 and AIS 2. See [Radio and AIS](radio-and-ais.md).
- "Battery power information" is sent in an AIS data field, see [Radio and AIS](radio-and-ais.md#how-the-buoy-shows-up-on-a-receiver).
- The manual says nothing about legality. See [Regulatory status](regulatory.md).
- Other versions of the manual are listed in [Models and variants](models-and-variants.md#manual-versions).
