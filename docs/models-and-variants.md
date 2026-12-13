# Models and variants

## Manufacturer

| Item | Value |
|---|---|
| Company | Quanzhou Risen Electronics Co., Ltd. |
| Location | Jiangnan High-tech Industrial Zone, Licheng District, Quanzhou, Fujian, China |
| Brand | RECENT |
| Website | en.recentchina.com |
| Other products | Marine VHF radios (handheld and fixed), GMDSS VHF, ATEX radios, DMR/dPMR and analogue radios, HF SDR transceivers, PoC radios |

Listings on made-in-china.com name the brand RECENT and place of origin Fujian. Some eBay listings say "Recent 109M". The vendor ID "RS" in the default configuration most likely refers to the company. The software exists in a "ST_109M" and a "RS_10xM" variant, which suggests rebranded versions for resellers.

## Model family

The manufacturer lists four AIS net locators:

| Model | Power (manufacturer) | Notes |
|---|---|---|
| RS-107M | 5 W | Same programming cable as RS-108 and RS-109 (Socotran) |
| RS-108M | 10 W | |
| RS-109M | 5 W | This device |
| RS-110M | 5 W | Also sold on eBay as "RS110M" |

The manufacturer also sells the AD-109M AC adaptor as an accessory.

## Resellers and brands

| Seller | Notes |
|---|---|
| Socotran | Sells RS-107M, RS-108M and RS-109M, and a programming cable. States a factory default interval of 2 minutes. Provides the software on request |
| East Anglian Radio (UK) | Listed in the main README |
| AliExpress, eBay, Alibaba, made-in-china.com | Many sellers. Brands given include "recent", "Packetman", "JMTech" and unbranded. Some offer the buoy bundled with the programming cable |
| imarinex | Lists a "Marine AIS Buoy RS-109M" with different dimensions (see below) |

## Specifications by source

The printed manual and the manufacturer's website agree on most points. Some sellers list different figures. Values marked with an asterisk differ from the printed manual.

| Parameter | Printed manual | Manufacturer website | imarinex | Other listings |
|---|---|---|---|---|
| RF power | 5 W | 5 W | 5 W | Alibaba: max 15 W*, 3.5 A*. eBay: 3–5 W |
| Transmit current | – | 1.5 A or less | 1.5 A or less | |
| Battery | 3000 mAh, 7.4 V | 3000 mAh, 7.4 V | 3000 mAh, 7.4 V | Examined unit: 2 × 2600 mAh cells* |
| Interval | 0.5–10 min | 1–30 min*, default 2 min | 1–30 min*, default 2 min | Socotran: default 2 min |
| Runtime | More than 360 h, 15 days at 3 min | 15 days or more | 15 days or more | made-in-china: 20 days* |
| Dimensions | 330 × 74 × 65 mm | 74 × 330 × 65 mm | 88 × 203 × 81 mm* | |
| Weight | 336 g | 336 g | 378 g* | |
| Range | – | About 10 nm | About 10 nm | made-in-china: over 12 km. eBay: 3–5 km or 5–10 km |
| Sealing | IPX7 | – | – | eBay: IP68* |

The imarinex dimensions (88 × 203 × 81 mm, 378 g) point to a different, shorter housing, perhaps an older or different model sold under the same name. The 1–30 min interval on the website does not match the 30–600 s range that the configuration byte can store (1–20 steps of 30 s). The firmware of other versions may differ.

## Manual versions

| Version | Notes |
|---|---|
| Printed leaflet "AIS Net Locator User's Manual" | Shipped with a unit bought in 2026. Transcribed in [users-manual.md](users-manual.md) |
| PDF linked from the main README (opcenter.de) | Same specifications as the printed leaflet |
| "AIS Net Locator operating instructions" (manualslib, manualshive, manuals.online) | Different translation of the same content |

## Similar devices from other makers

Many AIS net buoys from other makers work the same way. AIS tracking projects report brands such as "HSD-NET", which renames itself with its battery percentage, and Panbo described the HAB-80. They share the problems described in [Regulatory status](regulatory.md).
