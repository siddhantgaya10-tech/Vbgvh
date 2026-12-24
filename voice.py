"""Push-to-talk recording and speech output (Windows only, no extra packages)."""
import base64
import ctypes
import os
import subprocess
import tempfile
from pathlib import Path

AVAILABLE = os.name == "nt"
WAV = Path(tempfile.gettempdir()) / "itachi_mic.wav"


def _mci(command):
    if ctypes.windll.winmm.mciSendStringW(command, None, 0, None):
        raise RuntimeError("Microphone error. Check Windows microphone permission.")


def start():
    _mci("open new type waveaudio alias mic")
    try:
        _mci("set mic bitspersample 16 channels 1 samplespersec 16000 bytespersec 32000 alignment 2")
        _mci("record mic")
    except RuntimeError:
        _mci("close mic")
        raise


def stop():
    """Return the recording as base64 WAV and delete the temporary file."""
    try:
        _mci("stop mic")
        _mci(f'save mic "{WAV}"')
        return base64.b64encode(WAV.read_bytes()).decode()
    finally:
        _mci("close mic")
        WAV.unlink(missing_ok=True)


def speak(text):
    script = ("[Console]::InputEncoding=[Text.Encoding]::UTF8;"
              "Add-Type -AssemblyName System.Speech;"
              "(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak([Console]::In.ReadToEnd())")
    process = subprocess.Popen(["powershell", "-NoProfile", "-Command", script], stdin=subprocess.PIPE,
                               creationflags=subprocess.CREATE_NO_WINDOW)
    process.stdin.write(text.encode("utf-8"))
    process.stdin.close()
    return process
