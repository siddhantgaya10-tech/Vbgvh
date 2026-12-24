"""Video pipeline with sponsor and invoice tracking."""
from datetime import date, datetime

STAGES = ("Idea", "Research", "Script", "Recording", "Editing", "Thumbnail",
          "SEO", "Approval", "Scheduled", "Published", "Analysis")
INVOICE = ("None", "To send", "Sent", "Paid")
FIELDS = ("title", "stage", "publish", "sponsor", "amount", "invoice")
LABELS = ("Title", "Stage", "Publish date (YYYY-MM-DD)", "Sponsor", "Amount", "Invoice")


def setup(db):
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS videos(id INTEGER PRIMARY KEY, title TEXT, stage TEXT,"
                   " publish TEXT, sponsor TEXT, amount REAL, invoice TEXT)")


def save(db, values, video_id=None):
    v = {k: str(values.get(k, "")).strip() for k in FIELDS}
    if not v["title"]:
        raise ValueError("Enter a title.")
    if v["stage"] not in STAGES or v["invoice"] not in INVOICE:
        raise ValueError("Choose a stage and invoice status.")
    try:
        if v["publish"]:
            v["publish"] = datetime.strptime(v["publish"], "%Y-%m-%d").date().isoformat()
        v["amount"] = float(v["amount"] or 0)
    except ValueError:
        raise ValueError("Use YYYY-MM-DD for the date and a plain number for the amount.") from None
    row = [v[k] for k in FIELDS]
    with db:
        if video_id:
            db.execute(f"UPDATE videos SET {','.join(k + '=?' for k in FIELDS)} WHERE id=?", row + [video_id])
        else:
            db.execute(f"INSERT INTO videos({','.join(FIELDS)}) VALUES(?,?,?,?,?,?)", row)


def rows(db):
    return db.execute(f"SELECT id,{','.join(FIELDS)} FROM videos ORDER BY publish='', publish, id").fetchall()


def alerts(db, today=None):
    today = (today or date.today()).isoformat()
    lines = []
    for _, title, stage, publish, sponsor, amount, invoice in rows(db):
        if publish and publish < today and stage not in ("Published", "Analysis"):
            lines.append(f"Late video: {title} (still at {stage})")
        if invoice in ("To send", "Sent"):
            lines.append(f"Unpaid: {sponsor or title}, {amount:g} ({invoice.lower()})")
    return "\n".join(lines)


def open_videos(root, db):
    import tkinter as tk
    from tkinter import messagebox, ttk

    win = tk.Toplevel(root)
    win.title("Videos and sponsors")
    win.geometry("820x440")
    form = ttk.Frame(win, padding=6)
    form.pack(fill="x")
    form.columnconfigure((1, 3), weight=1)
    data = {k: tk.StringVar() for k in FIELDS}
    choices = {"stage": STAGES, "invoice": INVOICE}
    for i, (key, label) in enumerate(zip(FIELDS, LABELS)):
        r, c = divmod(i, 2)
        ttk.Label(form, text=label).grid(row=r, column=c * 2, sticky="w")
        if key in choices:
            box = ttk.Combobox(form, textvariable=data[key], values=choices[key], state="readonly")
        else:
            box = ttk.Entry(form, textvariable=data[key])
        box.grid(row=r, column=c * 2 + 1, sticky="ew", padx=4, pady=2)

    tree = ttk.Treeview(win, columns=FIELDS, show="headings", selectmode="browse")
    for key in FIELDS:
        tree.heading(key, text=key.title())
        tree.column(key, width=220 if key == "title" else 100)
    bar = ttk.Frame(win, padding=6)
    bar.pack(side="bottom", fill="x")
    tree.pack(fill="both", expand=True, padx=6)

    def selected():
        return int(tree.selection()[0]) if tree.selection() else None

    def clear():
        tree.selection_set(())
        for key in FIELDS:
            data[key].set({"stage": "Idea", "invoice": "None"}.get(key, ""))

    def refresh():
        tree.delete(*tree.get_children())
        for video_id, *values in rows(db):
            tree.insert("", "end", iid=str(video_id), values=values)
        clear()

    def load(_):
        if selected():
            row = next(r for r in rows(db) if r[0] == selected())
            for key, value in zip(FIELDS, row[1:]):
                data[key].set(value)

    def submit():
        try:
            save(db, {k: v.get() for k, v in data.items()}, selected())
        except ValueError as err:
            messagebox.showerror("ITACHI", str(err), parent=win)
            return
        refresh()

    def delete():
        if selected() and messagebox.askyesno("ITACHI", "Delete this video?", parent=win):
            with db:
                db.execute("DELETE FROM videos WHERE id=?", (selected(),))
            refresh()

    for text, command in (("Save", submit), ("New", clear), ("Delete", delete)):
        ttk.Button(bar, text=text, command=command).pack(side="left", padx=2)
    tree.bind("<<TreeviewSelect>>", load)
    refresh()
