"""System stats, volume, brightness, screenshots and time."""
from datetime import datetime

import psutil

import config
from skills import tool


@tool("Get CPU, RAM and battery status.")
def system_stats():
    ram = psutil.virtual_memory()
    battery = psutil.sensors_battery()
    text = f"CPU {psutil.cpu_percent(interval=0.5)}%, RAM {ram.percent}% used"
    if battery:
        state = "charging" if battery.power_plugged else "on battery"
        text += f", battery {battery.percent:.0f}% ({state})"
    else:
        text += ", no battery detected"
    return text


@tool(
    "Turn volume up or down, or toggle mute. Each step is about 2 percent.",
    {"action": {"type": "string", "enum": ["up", "down", "toggle_mute"]},
     "steps": {"type": "integer", "minimum": 1, "maximum": 50}},
    ["action"],
)
def volume(action, steps=5):
    import pyautogui  # imported here so other skills work if it fails to load
    if action == "toggle_mute":
        pyautogui.press("volumemute")
        return "Mute toggled."
    steps = max(1, min(int(steps), 50))
    pyautogui.press(f"volume{action}", presses=steps)
    return f"Volume {action} by {steps} steps."


@tool(
    "Set screen brightness as a percentage.",
    {"percent": {"type": "integer", "minimum": 0, "maximum": 100}},
    ["percent"],
)
def set_brightness(percent):
    import screen_brightness_control as sbc
    percent = max(10, min(int(percent), 100))  # floor avoids a black screen
    sbc.set_brightness(percent)
    return f"Brightness set to {percent}%."


@tool("Take a screenshot and save it in the workspace folder.")
def screenshot():
    import pyautogui
    config.WORKSPACE.mkdir(exist_ok=True)
    path = config.WORKSPACE / f"screenshot_{datetime.now():%Y%m%d_%H%M%S}.png"
    pyautogui.screenshot(str(path))
    return f"Saved {path.name}."


@tool("Get the current local date and time.")
def current_time():
    return datetime.now().strftime("%A %d %B %Y, %I:%M %p")
