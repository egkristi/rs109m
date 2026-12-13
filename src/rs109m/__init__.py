"""Configure the RS-109M Net Locator AIS buoy over a serial connection."""

from importlib.metadata import version

from rs109m.config import CONFIG_SIZE, EXTENDED_CONFIG_SIZE, RS109Config
from rs109m.device import DeviceError, RS109Device, open_port

__all__ = [
    "CONFIG_SIZE",
    "EXTENDED_CONFIG_SIZE",
    "DeviceError",
    "RS109Config",
    "RS109Device",
    "open_port",
]

__version__ = version("rs109m")
