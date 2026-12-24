"""Storage and briefing logic (no GUI, standard library only)."""
import os
import sqlite3
from datetime import date, datetime
from pathlib import Path

PRIORITIES = ("High", "Normal", "Low")


def data_dir():
    base = os.environ.get("APPDATA") or os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share"
    path = Path(base) / "itachi"
    path.mkdir(parents=True, exist_ok=True)
    return path


class Store:
    def __init__(self, db_path=None):
        self.db = sqlite3.connect(str(db_path or data_dir() / "itachi.db"))
        with self.db:
            self.db.execute("CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, title TEXT NOT NULL,"
                            " due TEXT, priority TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0)")
            self.db.execute("CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT)")

    def add(self, title, due="", priority="Normal"):
        title, due = title.strip(), due.strip()
        if not title:
            raise ValueError("Enter a task name.")
        if due:
            try:
                due = datetime.strptime(due, "%Y-%m-%d").date().isoformat()
            except ValueError:
                raise ValueError("Date must be YYYY-MM-DD, for example 2027-01-31.") from None
        if priority not in PRIORITIES:
            raise ValueError("Unknown priority.")
        with self.db:
            return self.db.execute("INSERT INTO tasks(title, due, priority) VALUES(?,?,?)",
                                   (title, due or None, priority)).lastrowid

    def open_tasks(self):
        return self.db.execute(
            "SELECT id, title, due, priority FROM tasks WHERE done=0 ORDER BY due IS NULL, due,"
            " CASE priority WHEN 'High' THEN 0 WHEN 'Normal' THEN 1 ELSE 2 END, id").fetchall()

    def complete(self, task_id):
        with self.db:
            self.db.execute("UPDATE tasks SET done=1 WHERE id=?", (task_id,))

    def delete(self, task_id):
        with self.db:
            self.db.execute("DELETE FROM tasks WHERE id=?", (task_id,))

    def get(self, key, default=""):
        row = self.db.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return row[0] if row else default

    def set(self, key, value):
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO settings VALUES(?,?)", (key, value))


def parse_time(text):
    """Return HH:MM, or an empty string to turn the reminder off."""
    text = text.strip()
    if not text:
        return ""
    try:
        return datetime.strptime(text, "%H:%M").strftime("%H:%M")
    except ValueError:
        raise ValueError("Time must be HH:MM (24-hour), for example 09:00.") from None


def briefing(tasks, today=None):
    today = (today or date.today()).isoformat()
    groups = [("Overdue", [t for t in tasks if t[2] and t[2] < today]),
              ("Due today", [t for t in tasks if t[2] == today]),
              ("Coming up", [t for t in tasks if t[2] and t[2] > today][:5]),
              ("No date", [t for t in tasks if not t[2]][:5])]
    lines = []
    for name, items in groups:
        if items:
            lines.append(name)
            lines += [f"  - {t[1]} [{t[3]}]" + (f" {t[2]}" if t[2] else "") for t in items]
    return "\n".join(lines) or "Nothing pending. Add a task to get started."
