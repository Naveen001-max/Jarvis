# skills/sys_info.py
import psutil

def handle_sys_command(text: str):
    text = text.lower()
    if "battery" in text:
        battery = psutil.sensors_battery()
        if battery:
            return f"Battery is at {battery.percent}%."
        else:
            return "Battery info not available."

    if "cpu" in text or "processor" in text:
        cpu = psutil.cpu_percent(interval=1)
        return f"CPU usage is {cpu}%."

    if "memory" in text or "ram" in text:
        mem = psutil.virtual_memory()
        return f"Memory usage is at {mem.percent}%."

    return None

