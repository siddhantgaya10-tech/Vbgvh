"""Checks what works on this PC and writes check_report.txt (no personal data)."""
import platform
import subprocess
import time
from pathlib import Path


def windows():
    import core  # noqa: F401
    import voice
    if not voice.AVAILABLE:
        raise RuntimeError("Voice features need Windows.")


def window():
    import tkinter as tk
    import chat, itachi, overlay, videos  # noqa: E401,F401
    tk.Tk().destroy()


def microphone():
    import voice
    voice.start()
    time.sleep(1)
    voice.stop()


def speaker():
    import voice
    if voice.speak("Itachi sound check").wait(timeout=30):
        raise RuntimeError("Speech failed.")


def wake_word():
    script = ("Add-Type -AssemblyName System.Speech;"
              "[System.Speech.Recognition.SpeechRecognitionEngine]::InstalledRecognizers().Culture.Name")
    out = subprocess.run(["powershell", "-NoProfile", "-Command", script],
                         capture_output=True, text=True, timeout=30).stdout
    if "en-" not in out:
        raise RuntimeError("No English speech recognizer installed.")


if __name__ == "__main__":
    lines = [f"{platform.system()} {platform.release()}, Python {platform.python_version()}"]
    for test in (windows, window, microphone, speaker, wake_word):
        try:
            test()
            lines.append(f"OK    {test.__name__}")
        except Exception as err:
            lines.append(f"FAIL  {test.__name__}: {type(err).__name__}: {err}")
    report = "\n".join(lines)
    print(report)
    Path(__file__).with_name("check_report.txt").write_text(report, encoding="utf-8")
