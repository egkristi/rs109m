# Sources

Retrieved December 2026 unless noted.

## In this repository

- [Main README](../README.md): protocol, hardware observations, manufacturer software
- [Protocol logs](../logs/) from Net Locator PCSW 1.7
- [`src/rs109m/`](../src/rs109m/): configuration tool. `config.py` documents the byte map and `device.py` the command set
- [Audit report, 13 December 2026](audit-2026-12-13.md): bugs fixed in the tool and verification against the captures
- [Photos](../images/): PCB, connectors, programming cable, charger, software screenshot, printed manual
- [Si4463 datasheet](../datasheets/Si4464-63-61-60.pdf), Silicon Labs, rev. 1.3
- [ATGM332D-5N datasheet](../datasheets/ATGM332D-5N_en.pdf), Hangzhou ZhongKe Microelectronics

## Manufacturer and sellers

- Quanzhou Risen Electronics, RS-109M product page: https://en.recentchina.com/p/134.html
- Quanzhou Risen Electronics, AIS net locator range: https://en.recentchina.com/p/104
- Socotran, RS-109M: https://m.reach.dog/shop/socotran-professional-two-way-radio/products/fishing-net-tracker-locator-gps-marine-ais-netsonde-net-sonde-for-boating-rs-109m
- Socotran, RS-107M / RS-108M: https://m.reach.dog/shop/socotran-professional-two-way-radio/products/net-tracker-fishing-net-locator-gps-marine-ais-net-buoy-for-boating-rs-107m-rs-108m
- imarinex, Marine AIS Buoy RS-109M: https://www.imarinex.com/product/marine-ais-buoy-rs-109m/
- made-in-china.com, RECENT RS-109M: https://larry1167.en.made-in-china.com/product/vFXAgGodyehq/China-Universal-Marine-Boat-Use-Fishing-Net-Buoy-AIS-Net-Locator-with-Antenna-and-Charger-Recent-RS-109m.html
- madeinchina.com, JMTech RS-109M: https://madeinchina.com/mall/show-816574.html
- Alibaba, RS-109M listing: https://www.alibaba.com/product-detail/Hot-Sale-Ais-Net-Buoy-Locator_1601390362398.html
- eBay listings: https://www.ebay.de/itm/336205416356, https://www.ebay.de/itm/357550382220, https://www.ebay.de/itm/275682765467

## Manuals

- RS-109M manual PDF: https://opcenter.de/pub/Boot/RS_109M_manual.pdf
- AIS RS-109M operating instructions: https://www.manualslib.com/manual/2491120/Ais-Rs-109m.html

## Other analyses of the device

- speters/rs109m (upstream of this fork): https://github.com/speters/rs109m
  - Issue #4, battery shown as ship length, with the resistor fix: https://github.com/speters/rs109m/issues/4
  - Issue #12, no configuration fix, flash read-out protected: https://github.com/speters/rs109m/issues/12
- fulmar2/rs109m: https://github.com/fulmar2/rs109m
- alevikpes/ais-tx-rs109m-configurator: https://github.com/alevikpes/ais-tx-rs109m-configurator
- ra1amx/109: https://github.com/ra1amx/109
- MAIANA, open-source AIS transponder with Si446x radios: https://github.com/peterantypas/maiana
- ST PM0075, STM32F10xxx flash programming manual (read-out protection): https://www.st.com/resource/en/programming_manual/cd00283419.pdf

## AIS technology

- gpsd, AIVDM/AIVDO protocol decoding (Message 18 and 24 layouts): https://gpsd.gitlab.io/gpsd/AIVDM.html
- ITU-R M.1371 (AIS technical characteristics): https://www.itu.int/rec/R-REC-M.1371/en
- IEC 62287-1 (Class B CSTDMA), preview: https://www.vde-verlag.de/iec-normen/preview-pdf/info_iec62287-1{ed3.1}en.pdf
- Canadian Coast Guard, SOTDMA and CSTDMA: https://e-navigation.canada.ca/topics/traffic/docs/sotdma-cstdma-en
- MAIANA open-source AIS transponder (two Si4463): https://github.com/peterantypas/maiana
- dAISy AIS receiver (Si4362): https://github.com/astuder/dAISy

### How net buoys appear on receivers

- Panbo, "AIS fishing net buoys, the wrong way & the right way" (20 April 2020): https://panbo.com/ais-fishing-net-buoys-the-wrong-way-the-right-way/
- aiscast issue #264, recognising AIS net buoys: https://github.com/openwatersio/aiscast/issues/264
- aiscast pull request #266, net buoy and beacon heuristics: https://github.com/openwatersio/aiscast/pull/266
- NTIA comments in WT Docket 21-230: https://www.ntia.doc.gov/fcc-filing/2021/ntia-comments-use-automatic-identification-system

## Regulation

- ECC/DEC/(22)02 on AMRD in CEPT: https://docdb.cept.org/document/28560 (text: https://docdb.cept.org/download/4054)
- ITU-R M.2135-1, AMRD technical characteristics: https://www.itu.int/rec/R-REC-M.2135/en
- ITU-R M.585-9, maritime identities: https://www.itu.int/dms_pubrec/itu-r/rec/m/R-REC-M.585-9-202205-I!!PDF-E.pdf
- Nkom, "AIS frekvenser og merking av fiskeredskap", Frekvensforum 2025: https://nkom.no/arrangementer/frekvensforum-2025/_/attachment/inline/dbe053dc-7e60-4290-aa6f-4af694b120ce:19c6f1e80b288a3202e1e770a572acbcbb86e5be/AIS%20frekvenser%20og%20merking%20av%20fiskeredskap.pdf
- Sjøfartsdirektoratet, radio licence: https://www.sdir.no/en/vessels/radiolisens-for-yrkesfartoy/
- FCC Enforcement Advisory 2018-04, DA 18-1211: https://docs.fcc.gov/public/attachments/DA-18-1211A1.pdf
- FCC NPRM WT Docket 21-230 (Federal Register, 7 July 2021): https://www.govinfo.gov/content/pkg/FR-2021-07-07/html/2021-14362.htm
- US Coast Guard letter to NTIA on WT Docket 21-230: https://www.ntia.gov/files/ntia/publications/attachment_1_-_uscg_letter_to_ntia_on_fcc_ais_nprm_8.3.21.pdf
- Ocean Signal technical bulletin on ECC/DEC/(22)02: https://oceansignal.com/wp-content/uploads/2024/06/TB51-MOB1-Declaration.pdf
