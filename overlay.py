"""Small pulsing 'listening' indicator."""
import tkinter as tk


def show(root, seconds=6):
    win = tk.Toplevel(root)
    win.overrideredirect(True)
    win.attributes("-topmost", True)
    win.geometry(f"90x90+{win.winfo_screenwidth() - 120}+40")
    try:
        win.attributes("-transparentcolor", "black")
    except tk.TclError:
        pass
    canvas = tk.Canvas(win, width=90, height=90, bg="black", highlightthickness=0)
    canvas.pack()
    ring = canvas.create_oval(0, 0, 0, 0, outline="#e53935", width=5)

    def pulse(step=0):
        if step * 50 >= seconds * 1000:
            win.destroy()
            return
        r = 20 + abs(step % 20 - 10) * 2
        canvas.coords(ring, 45 - r, 45 - r, 45 + r, 45 + r)
        win.after(50, pulse, step + 1)

    pulse()
