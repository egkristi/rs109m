# RS-109M AIS Net Locator AIS buoy

This repo contains a [configuration tool](#configuration-tool) and some info about the [RS-109M](https://opcenter.de/pub/Boot/RS_109M_manual.pdf) Net Locator AIS buoy.

More documentation is in [docs/](docs/README.md): hardware, radio and AIS behaviour, the configuration protocol, regulatory status, models and variants, and a transcription of the printed user's manual.

The device is sold by [Socotran](http://web.archive.org/web/20210806132018/https://socotran.com/products/fishing-net-tracker-locator-gps-marine-ais-netsonde-net-sonde-for-boating-rs-109m) and is also available on Ali\*xpress and e\*ay. In the UK, it is also sold by [East Anglian Radio](http://web.archive.org/web/20210806152420/https://www.eastanglianradio.com/rs-109-ais.html).

[![buoy complete](images/buoy_800px.jpg)](images/buoy.jpg)

Information was gathered by personal observations like photographs of the PCB, and logging of the data stream while configuring.

## Attention

It is questionable if this device could be operated as a proper ("valid", "legal") AIS device!

Take appropriate measures when trying out things (e.g. shield RF, dummy load).

See [FCC statement](http://web.archive.org/web/20210806152632/https://docs.fcc.gov/public/attachments/DA-18-1211A1_Rcd.pdf) concerning the ban of fishing net buoys that use radio frequencies reserved for marine navigation safety.

## Configuration tool

`rs109m` is a command-line configuration tool written in Python (3.11 or newer). Its only runtime dependency is [pyserial](https://pypi.org/project/pyserial/). The code lives in [src/rs109m](src/rs109m).

### Installation

The project uses [uv](https://docs.astral.sh/uv/), which creates a virtual environment, installs the dependency versions pinned in `uv.lock`, and downloads a suitable Python if needed. From a clone of this repository:

```
uv run rs109m --help                     # run without installing
uv run rs109m -d /dev/ttyUSB0            # read the config from the buoy
uv tool install .                        # or install the rs109m command for your user
```

Without uv, `pip install .` into a virtual environment works too; it installs the `rs109m` command. `python -m rs109m` is equivalent to `rs109m`.

On Linux, opening the serial port requires membership of the `dialout` group (`sudo usermod -aG dialout $USER`, then log in again).

### Usage

```
usage: rs109m [-h] [-d DEVICE] [-m MMSI] [-n NAME] [-i INTERVAL] [-t TYPE]
              [-c CALLSIGN] [-v VENDORID] [-u UNITMODEL] [-s SERNUM] [-A REFA]
              [-B REFB] [-C REFC] [-D REFD] [-P PASSWORD] [--setpass SETPASS]
              [--clearpass] [-E] [-W] [-R] [--version]

RS-109M Net Locator AIS buoy configurator

options:
  -h, --help            show this help message and exit
  -d DEVICE, --device DEVICE
                        serial port device (e.g. /dev/ttyUSB0)
  -m MMSI, --mmsi MMSI  MMSI
  -n NAME, --name NAME  ship name
  -i INTERVAL, --interval INTERVAL
                        transmit interval in s [30..600]
  -t TYPE, --type TYPE  ship type, eg sail=36, pleasure craft=37
  -c CALLSIGN, --callsign CALLSIGN
                        call sign
  -v VENDORID, --vendorid VENDORID
                        AIS unit vendor id (3 characters)
  -u UNITMODEL, --unitmodel UNITMODEL
                        AIS unit vendor model code
  -s SERNUM, --sernum SERNUM
                        AIS unit serial num (some buoys report battery level %
                        here)
  -A REFA, --refa REFA  Reference A (distance AIS to bow (m); some buoys
                        report battery voltage here)
  -B REFB, --refb REFB  Reference B (distance AIS to stern (m)
  -C REFC, --refc REFC  Reference C (distance AIS to port (m)
  -D REFD, --refd REFD  Reference D (distance AIS to starboard (m)
  -P PASSWORD, --password PASSWORD
                        password to access Net Locator
  --setpass SETPASS     set new password (use -P for current password, default
                        000000)
  --clearpass           clear password (use -P for current password, default
                        000000)
  -E, --extended        operate on 0xff size config instead of default 0x40
  -W, --write           write config to Net Locator
  -R, --noread          do not read from Net Locator
  --version             show program's version number and exit
```

The configuration is printed on stdout and errors on stderr, so `rs109m -d /dev/ttyUSB0 > backup.txt` saves a clean copy of the current config. Read the config and keep such a backup before writing anything with `-W`.

Exit status: `0` success, `1` serial port or device failure, `2` invalid command-line input (nothing is sent to the device), `130` interrupted.

The buoy only accepts a login within a few seconds of power-up. If you get "login failed", start the command and then switch the buoy on.

### Python API

The package can also be used as a library:

```python
from rs109m import RS109Config, RS109Device, open_port

port = open_port("/dev/ttyUSB0")
device = RS109Device(port)
device.login()
config = RS109Config(device.read_config(0x40))
print(config.mmsi, config.name, config.callsign)
port.close()
```

### Development

See [CONTRIBUTING.md](CONTRIBUTING.md) for the development setup, the quality checks and the git workflow. Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## Internals

Unscrewing the cap gives access to on/off switch (a magnet which acts on a reed relais) and the charging and programming connectors:

[![buoy connectors](images/buoy_connectors_800px.jpg)](images/buoy_connectors.jpg)

The PCB in all its glory:

[![pcb complete](images/pcb_complete_800px.jpg)](images/pcb_complete.jpg)

[![pcb front side](images/pcb_front_800px.jpg)](images/pcb_front.jpg)

[![pcb back side](images/pcb_back_800px.jpg)](images/pcb_back.jpg)


## Manufacturer's software

The software is available upon request from the dealer.
There are two variants (ST_109M_SETTING.exe and RS_10xM_SETTING.exe) which are functionally identical — the RS-10xM version is a rebrand with a different icon and default device name.

It is a Qt application compiled for Windows. I could get it to start with Wine 6.14 on Linux (Linux 5.12.15-arch1-1 x86_64, ArchLinux distribution), but had no chance to get the serial communications running.

![programming software screenshot](images/pcsw17_screenshot_en.png)

Using the software on a Windows VM, I was able to produce some [logs](logs/) to get knowledge of the serial protocol.

"Production mode" seems to do nothing more than incrementing MMSI number on subsequent writes.

## Configuration protocol

See [logs dir](logs/) for data I obtained while doing tiny configuration changes.

The protocol is via serial 115200,8n1.

Device expects an init sequence with a password. This password is a weak protection, as it defaults to 000000 and is in the range of 0..999999.
It seems that the password protection can be bypassed by supplying a zero-length password init sequence.

Initialisation has to take place in the first few seconds after power-up.

After init, you can do 3 things:
 * read config
 * write config
 * set/clear password

Config is done as a whole block of data with some values weirdly stuffed together to save some space.

Original software always reads/writes 0x40 bytes, but there is possibility to access 0xff bytes.

When supplying an "update" command without actually delivering any data, there seems to be a glitch leading to contents from an unknown memory region being stored in config space.
This can be restored by simply copying default memory contents (0xff length) again.

Different buoy variants encode battery status differently:
 * Some buoys send battery voltage as 1/10V in place of the Reference A value.
 * Some buoys report battery level (%) in the vendor serial number field.

Battery voltage is measured via a voltage divider (43k/56k or 47k/56k - can not measure exactly due to small part size) on PB1 (pin 19) of the STM32F103.

## Hardware

Buoy is built around Si4463 radio.

Microprocessor matches the layout of ubiquitous STM32F103C8, but as it has no markings, it could as well be a clone or different STM32 ARM µC.
A SWDIO debug port is available on the PCB (marked G=ground, C=clock, D=swdio, V=VCC), but did not check.

GPS module is ATGM332D with GPS and BDS/BeiDou support, but no GLONASS. It seems to be tied only with its TX pin to an RX pin of the µC.

[Adrain Studer did also some investigations](https://mobile.twitter.com/AdiStuder/status/1380290819056304130) and posted a [pcb photo](http://web.archive.org/web/20210809180746/https://pbs.twimg.com/media/Ex3FZafUcAIMJLL?format=jpg&name=4096x4096).

See [MAIANA AIS project](https://github.com/peterantypas/maiana) for a far more capable Open Source board.
