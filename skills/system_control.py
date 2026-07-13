import os
import platform
import subprocess

def handle_system_command(command: str) -> str:
    """Execute simple system tasks"""
    command = command.lower()

    if "open notepad" in command:
        if platform.system() == "Windows":
            os.system("notepad")
        return "Opening Notepad"
    
    if "shutdown" in command:
        if platform.system() == "Windows":
            os.system("shutdown /s /t 1")
        return "Shutting down system"

    if "open browser" in command:
        if platform.system() == "Windows":
            os.system("start chrome")
        return "Opening browser"

    return None  # not handled here

