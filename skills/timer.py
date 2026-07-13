# skills/timer.py
import time
import threading

def set_timer(seconds):
    time.sleep(seconds)
    print(f"\n⏰ Timer finished after {seconds} seconds!\n")

def handle_timer_command(text: str):
    text = text.lower()

    if "timer" in text or "reminder" in text:
        words = text.split()
        for i, w in enumerate(words):
            if w.isdigit():
                seconds = int(w)
                threading.Thread(target=set_timer, args=(seconds,), daemon=True).start()
                return f"Timer set for {seconds} seconds"
        return "Please specify how many seconds."
    return None

