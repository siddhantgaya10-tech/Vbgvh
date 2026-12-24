"""Chat window. Only what you type here is sent to the AI, not your task list."""
import threading
import tkinter as tk
from tkinter import ttk

import ai
import voice


def open_chat(root, store):
    win = tk.Toplevel(root)
    win.title("ITACHI chat")
    win.geometry("520x440")
    key = tk.StringVar(value=store.get("api_key"))
    model = tk.StringVar(value=store.get("model") or ai.DEFAULT_MODEL)
    message, history = tk.StringVar(), []

    top = ttk.Frame(win, padding=6)
    top.pack(fill="x")
    ttk.Label(top, text="API key").pack(side="left")
    ttk.Entry(top, textvariable=key, show="*", width=20).pack(side="left", padx=4)
    ttk.Label(top, text="Model").pack(side="left")
    ttk.Entry(top, textvariable=model).pack(side="left", fill="x", expand=True, padx=4)

    log = tk.Text(win, wrap="word", state="disabled", height=10)
    bottom = ttk.Frame(win, padding=6)
    bottom.pack(side="bottom", fill="x")
    log.pack(fill="both", expand=True, padx=6)
    entry = ttk.Entry(bottom, textvariable=message)
    entry.pack(side="left", fill="x", expand=True)

    def write(line):
        log.config(state="normal")
        log.insert("end", line + "\n\n")
        log.config(state="disabled")
        log.see("end")

    def send(_=None, audio=None):
        text = "Listen to this recording and reply to it." if audio else message.get().strip()
        if not text or str(button["state"]) == "disabled":
            return
        if not key.get().strip():
            write("Paste your Gemini API key above first (from Google AI Studio).")
            return
        store.set("api_key", key.get().strip())
        store.set("model", model.get().strip())
        if audio:
            write("You: (voice message)")
        else:
            message.set("")
            write("You: " + text)
        button.config(state="disabled")
        request = history[-10:] + [("user", text)]
        result = []

        def work(k, m):
            try:
                result.append((True, ai.ask(k, request, m, audio=audio)))
            except Exception as err:
                result.append((False, str(err)))

        def poll():
            if not win.winfo_exists():
                return
            if not result:
                win.after(200, poll)
                return
            ok, reply = result[0]
            write(("ITACHI: " if ok else "Error: ") + reply)
            if ok:
                if audio and voice.AVAILABLE:
                    voice.speak(reply)
                history.extend([("user", text), ("model", reply)])
            button.config(state="normal")

        threading.Thread(target=work, args=(key.get().strip(), model.get().strip()), daemon=True).start()
        poll()

    button = ttk.Button(bottom, text="Send", command=send)
    button.pack(side="left", padx=4)
    entry.bind("<Return>", send)
    recording = []

    def talk():
        try:
            if not recording:
                if str(button["state"]) == "disabled":
                    return
                voice.start()
                recording.append(True)
                mic.config(text="Stop")
            else:
                recording.clear()
                mic.config(text="Talk")
                send(audio=voice.stop())
        except (RuntimeError, OSError) as err:
            write(f"Error: {err}")

    def close():
        if recording:
            try:
                voice.stop()
            except (RuntimeError, OSError):
                pass
        win.destroy()

    if voice.AVAILABLE:
        mic = ttk.Button(bottom, text="Talk", command=talk)
        mic.pack(side="left")
        win.protocol("WM_DELETE_WINDOW", close)

    def listen(seconds=6):
        if voice.AVAILABLE and not recording:
            talk()
            win.after(seconds * 1000, lambda: win.winfo_exists() and recording and talk())

    return win, listen
    entry.focus()
