"""Offline "Hey Itachi" wake phrase using Windows speech recognition."""
import subprocess
import threading

SCRIPT = """
Add-Type -AssemblyName System.Speech
$r = New-Object System.Speech.Recognition.SpeechRecognitionEngine
$g = New-Object System.Speech.Recognition.GrammarBuilder 'hey itachi'
$g.Culture = $r.RecognizerInfo.Culture
$r.LoadGrammar((New-Object System.Speech.Recognition.Grammar $g))
$r.SetInputToDefaultAudioDevice()
while ($true) {
  $x = $r.Recognize()
  if ($x -and $x.Confidence -gt 0.7) { [Console]::WriteLine('WAKE'); [Console]::Out.Flush() }
}
"""


def start(events):
    """Put 'WAKE' on the queue for each detection, 'STOPPED' if the listener ends."""
    process = subprocess.Popen(["powershell", "-NoProfile", "-Command", SCRIPT], stdout=subprocess.PIPE,
                               text=True, creationflags=subprocess.CREATE_NO_WINDOW)

    def read():
        for line in process.stdout:
            if line.strip() == "WAKE":
                events.put("WAKE")
        events.put("STOPPED")

    threading.Thread(target=read, daemon=True).start()
    return process
