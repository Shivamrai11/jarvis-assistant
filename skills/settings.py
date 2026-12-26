"""Bluetooth on/off and Windows settings pages."""
import asyncio
import os

from skills import tool

PAGES = {
    "bluetooth": "ms-settings:bluetooth",
    "wifi": "ms-settings:network-wifi",
    "display": "ms-settings:display",
    "sound": "ms-settings:sound",
    "battery": "ms-settings:batterysaver",
}


async def _set_bluetooth(on):
    from winrt.windows.devices.radios import (
        Radio, RadioAccessStatus, RadioKind, RadioState)

    if await Radio.request_access_async() != RadioAccessStatus.ALLOWED:
        raise PermissionError("Windows denied access to the radios")
    for radio in await Radio.get_radios_async():
        if radio.kind == RadioKind.BLUETOOTH:
            state = RadioState.ON if on else RadioState.OFF
            if await radio.set_state_async(state) != RadioAccessStatus.ALLOWED:
                raise PermissionError("Windows refused the change")
            return f"Bluetooth turned {'on' if on else 'off'}."
    raise RuntimeError("No Bluetooth adapter found")


@tool("Turn Bluetooth on or off.",
      {"on": {"type": "boolean"}}, ["on"])
def set_bluetooth(on):
    return asyncio.run(_set_bluetooth(on))


@tool("Open a Windows settings page so the user can change things there.",
      {"page": {"type": "string", "enum": list(PAGES)}}, ["page"])
def open_settings(page):
    os.startfile(PAGES[page])
    return f"Opened {page} settings."