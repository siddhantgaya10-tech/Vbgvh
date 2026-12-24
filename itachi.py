"""ITACHI: a small local task and briefing assistant."""
import queue
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk

import chat
import core
import overlay
import phone
import voice
import wake
import videos


class App:
    def __init__(self, root):
        self.root, self.store = root, core.Store()
        videos.setup(self.store.db)
        root.title("ITACHI")
        root.geometry("760x420")

        form = ttk.Frame(root, padding=8)
        form.pack(fill="x")
        form.columnconfigure(1, weight=1)
        self.title, self.due = tk.StringVar(), tk.StringVar()
        self.priority = tk.StringVar(value="Normal")
        ttk.Label(form, text="Task").grid(row=0, column=0)
        entry = ttk.Entry(form, textvariable=self.title)
        entry.grid(row=0, column=1, sticky="ew", padx=4)
        ttk.Label(form, text="Due (YYYY-MM-DD)").grid(row=0, column=2)
        ttk.Entry(form, textvariable=self.due, width=11).grid(row=0, column=3, padx=4)
        ttk.Combobox(form, textvariable=self.priority, values=core.PRIORITIES,
                     width=7, state="readonly").grid(row=0, column=4)
        ttk.Button(form, text="Add", command=self.add).grid(row=0, column=5, padx=4)
        entry.bind("<Return>", lambda _: self.add())
        entry.focus()

        self.tree = ttk.Treeview(root, columns=("title", "due", "priority"), show="headings")
        for col, text, width in (("title", "Task", 380), ("due", "Due", 100), ("priority", "Priority", 80)):
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width)
        self.tree.pack(fill="both", expand=True, padx=8)

        bar = ttk.Frame(root, padding=8)
        bar.pack(fill="x")
        ttk.Button(bar, text="Done", command=lambda: self.act(self.store.complete)).pack(side="left")
        ttk.Button(bar, text="Delete", command=self.delete).pack(side="left", padx=4)
        ttk.Button(bar, text="Briefing", command=self.brief).pack(side="left")
        ttk.Button(bar, text="Ask AI", command=lambda: chat.open_chat(root, self.store)).pack(side="left", padx=4)
        ttk.Button(bar, text="Videos", command=lambda: videos.open_videos(root, self.store.db)).pack(side="left")
        self.time = tk.StringVar(value=self.store.get("reminder"))
        ttk.Button(bar, text="Save", command=self.save_time).pack(side="right")
        ttk.Entry(bar, textvariable=self.time, width=6).pack(side="right", padx=4)
        ttk.Label(bar, text="Daily reminder (HH:MM)").pack(side="right")

        extras = ttk.Frame(root, padding=(8, 0, 8, 8))
        extras.pack(fill="x", before=bar)
        self.events, self.listener, self.chat = queue.Queue(), None, None
        self.wake_on = tk.BooleanVar()
        if voice.AVAILABLE:
            ttk.Checkbutton(extras, text='Listen for "Hey Itachi"', variable=self.wake_on,
                            command=self.toggle_wake).pack(side="left")
        ttk.Button(extras, text="Phone view", command=self.phone_view).pack(side="right")
        self.server = self.url = None
        root.protocol("WM_DELETE_WINDOW", self.quit)

        self.refresh()
        self.poll_wake()
        self.tick()

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        for task_id, title, due, priority in self.store.open_tasks():
            self.tree.insert("", "end", iid=str(task_id), values=(title, due or "", priority))

    def add(self):
        try:
            self.store.add(self.title.get(), self.due.get(), self.priority.get())
        except ValueError as err:
            messagebox.showerror("ITACHI", str(err))
            return
        self.title.set("")
        self.due.set("")
        self.refresh()

    def act(self, action):
        for item in self.tree.selection():
            action(int(item))
        self.refresh()

    def delete(self):
        if self.tree.selection() and messagebox.askyesno("ITACHI", "Delete the selected tasks?"):
            self.act(self.store.delete)

    def brief(self):
        text = core.briefing(self.store.open_tasks())
        extra = videos.alerts(self.store.db)
        messagebox.showinfo("Your briefing", text + ("\n\n" + extra if extra else ""))

    def save_time(self):
        try:
            value = core.parse_time(self.time.get())
        except ValueError as err:
            messagebox.showerror("ITACHI", str(err))
            return
        self.time.set(value)
        self.store.set("reminder", value)
        self.store.set("last_reminded", "")

    def toggle_wake(self):
        if self.listener:
            self.listener.kill()
            self.listener = None
        if self.wake_on.get():
            self.events = queue.Queue()
            self.listener = wake.start(self.events)

    def poll_wake(self):
        while not self.events.empty():
            if self.events.get() == "STOPPED":
                self.wake_on.set(False)
                messagebox.showerror("ITACHI", "Wake word stopped. Check that English speech recognition is installed.")
            else:
                if not (self.chat and self.chat[0].winfo_exists()):
                    self.chat = chat.open_chat(self.root, self.store)
                overlay.show(self.root)
                self.chat[1]()
        self.root.after(300, self.poll_wake)

    def phone_view(self):
        if not self.server:
            try:
                self.server, self.url = phone.start()
            except OSError as err:
                messagebox.showerror("ITACHI", f"Could not start: {err}")
                return
        messagebox.showinfo("Phone view", f"Open on a phone on the same Wi-Fi (trusted networks only):\n\n{self.url}")

    def quit(self):
        if self.listener:
            self.listener.kill()
        self.root.destroy()

    def tick(self):
        # Fires once a day, also if the app is opened after the set time.
        now, at = datetime.now(), self.store.get("reminder")
        today = now.date().isoformat()
        if at and now.strftime("%H:%M") >= at and self.store.get("last_reminded") != today:
            self.store.set("last_reminded", today)
            self.root.deiconify()
            self.root.lift()
            self.brief()
        self.root.after(30_000, self.tick)


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
