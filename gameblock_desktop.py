"""GameBlock desktop companion v0.1 - local-first voluntary commitment tracker.

This starter release tracks a user's own selected application process names.
It does not terminate applications, modify firewall settings, or prevent OS-level
launches. Those stronger controls require platform-specific, explicit opt-in work.
"""
import json, os, platform, sqlite3, subprocess, sys, threading, time
from datetime import datetime, timedelta
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox

APP_DIR = Path.home() / ".gameblock"
APP_DIR.mkdir(exist_ok=True)
DB_PATH = APP_DIR / "gameblock.sqlite3"
DEFAULT_APPS = ["steam.exe", "epicgameslauncher.exe", "robloxplayerbeta.exe",
                "minecraftlauncher.exe", "battle.net.exe", "steam", "epicgameslauncher",
                "roblox", "minecraft", "battle.net"]

def connect():
    db = sqlite3.connect(DB_PATH)
    db.execute("""CREATE TABLE IF NOT EXISTS settings
                  (key TEXT PRIMARY KEY, value TEXT NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS activity
                  (id INTEGER PRIMARY KEY, app TEXT, detected_at TEXT)""")
    db.commit()
    return db

def get_setting(key, default=None):
    with connect() as db:
        row = db.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    return json.loads(row[0]) if row else default

def set_setting(key, value):
    with connect() as db:
        db.execute("INSERT OR REPLACE INTO settings(key,value) VALUES(?,?)",
                   (key, json.dumps(value)))
        db.commit()

def process_names():
    system = platform.system()
    try:
        if system == "Windows":
            out = subprocess.check_output(["tasklist", "/FO", "CSV", "/NH"],
                                          text=True, stderr=subprocess.DEVNULL)
            return {line.split('","')[0].strip('"').lower() for line in out.splitlines() if line}
        if system == "Darwin":
            out = subprocess.check_output(["ps", "-A", "-o", "comm="],
                                          text=True, stderr=subprocess.DEVNULL)
            return {Path(line.strip()).name.lower() for line in out.splitlines() if line.strip()}
    except Exception:
        return set()
    return set()

class GameBlockApp:
    def __init__(self, root):
        self.root = root
        self.root.title("GameBlock")
        self.root.geometry("620x620")
        self.root.minsize(560, 560)
        self.root.configure(bg="#f4f6fa")
        self.running = True
        self.last_seen = set()
        self._style()
        self._build()
        self.refresh()
        threading.Thread(target=self.monitor, daemon=True).start()
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def _style(self):
        s = ttk.Style()
        try: s.theme_use("clam")
        except tk.TclError: pass
        s.configure("TFrame", background="#f4f6fa")
        s.configure("Card.TFrame", background="white")
        s.configure("TLabel", background="#f4f6fa", foreground="#172033", font=("Segoe UI", 10))
        s.configure("Title.TLabel", font=("Segoe UI", 22, "bold"))
        s.configure("Muted.TLabel", foreground="#748096", font=("Segoe UI", 9))
        s.configure("Card.TLabel", background="white", foreground="#172033")
        s.configure("CardMuted.TLabel", background="white", foreground="#748096")
        s.configure("TButton", padding=8)
        s.configure("Primary.TButton", background="#172941", foreground="white")

    def _build(self):
        outer = ttk.Frame(self.root, padding=24); outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="GameBlock", style="Title.TLabel").pack(anchor="w")
        ttk.Label(outer, text="Take control. Keep your commitment.", style="Muted.TLabel").pack(anchor="w", pady=(2,18))
        card = ttk.Frame(outer, style="Card.TFrame", padding=18); card.pack(fill="x")
        ttk.Label(card, text="COMMITMENT", style="CardMuted.TLabel").pack(anchor="w")
        self.status = ttk.Label(card, text="No active commitment", style="Card.TLabel",
                                font=("Segoe UI", 16, "bold"))
        self.status.pack(anchor="w", pady=(8,4))
        self.details = ttk.Label(card, text="Choose a period when you're ready.", style="CardMuted.TLabel")
        self.details.pack(anchor="w")
        controls = ttk.Frame(card, style="Card.TFrame"); controls.pack(fill="x", pady=(14,0))
        self.period = tk.StringVar(value="30")
        ttk.Label(controls, text="Length:", style="CardMuted.TLabel").pack(side="left")
        ttk.Combobox(controls, textvariable=self.period, values=["1","7","30","60","90"],
                     state="readonly", width=7).pack(side="left", padx=8)
        ttk.Button(controls, text="Start commitment", command=self.start).pack(side="left")
        ttk.Button(controls, text="Request cancellation", command=self.request_cancel).pack(side="left", padx=8)

        apps = ttk.Frame(outer, style="Card.TFrame", padding=18); apps.pack(fill="both", expand=True, pady=14)
        ttk.Label(apps, text="APP ACTIVITY OBSERVER", style="CardMuted.TLabel").pack(anchor="w")
        ttk.Label(apps, text="Track selected game launchers on this device.", style="Card.TLabel").pack(anchor="w", pady=(5,10))
        self.app_entry = ttk.Entry(apps)
        self.app_entry.pack(fill="x")
        self.app_entry.insert(0, ", ".join(get_setting("watched_apps", DEFAULT_APPS)))
        ttk.Button(apps, text="Save app list", command=self.save_apps).pack(anchor="e", pady=8)
        self.activity = tk.Listbox(apps, height=7, borderwidth=0, highlightthickness=0,
                                   bg="#f7f9fc", fg="#26354a", font=("Segoe UI", 9))
        self.activity.pack(fill="both", expand=True)
        ttk.Label(outer, text="Local-only starter build · Does not terminate apps or lock the device.",
                  style="Muted.TLabel").pack(anchor="w")

    def start(self):
        try: days = int(self.period.get())
        except ValueError: return
        now = datetime.now()
        set_setting("commitment", {"active": True, "started_at": now.isoformat(),
                                   "ends_at": (now+timedelta(days=days)).isoformat(),
                                   "cancel_requested_at": None})
        self.refresh()

    def request_cancel(self):
        c = get_setting("commitment")
        if not c or not c.get("active"):
            messagebox.showinfo("GameBlock", "There is no active commitment."); return
        if not messagebox.askyesno("Request cancellation",
            "Start a 24-hour reflection period? Your commitment remains active during this period."):
            return
        c["cancel_requested_at"] = datetime.now().isoformat()
        set_setting("commitment", c)
        self.refresh()

    def save_apps(self):
        apps = [x.strip().lower() for x in self.app_entry.get().split(",") if x.strip()]
        set_setting("watched_apps", apps)
        messagebox.showinfo("GameBlock", "Your app list has been saved.")

    def refresh(self):
        c = get_setting("commitment")
        if c and c.get("active"):
            end = datetime.fromisoformat(c["ends_at"])
            now = datetime.now()
            if now >= end:
                c["active"] = False; set_setting("commitment", c)
            elif c.get("cancel_requested_at"):
                cancel_at = datetime.fromisoformat(c["cancel_requested_at"])
                if now >= cancel_at + timedelta(hours=24):
                    c["active"] = False; set_setting("commitment", c)
                else:
                    self.status.config(text="Protection commitment active")
                    self.details.config(text=f"Cancellation review available { (cancel_at+timedelta(hours=24)).strftime('%b %d, %I:%M %p') }")
                    self.root.after(10000, self.refresh); return
            else:
                self.status.config(text="Commitment is active")
                self.details.config(text=f"Ends {end.strftime('%b %d, %Y')} · {max(0,(end-now).days)} days remaining")
                self.root.after(10000, self.refresh); return
        self.status.config(text="No active commitment")
        self.details.config(text="Choose a period when you're ready.")
        self.root.after(10000, self.refresh)

    def monitor(self):
        while self.running:
            watched = set(get_setting("watched_apps", DEFAULT_APPS))
            current = process_names()
            matches = current.intersection(watched)
            new = matches - self.last_seen
            for app in new:
                with connect() as db:
                    db.execute("INSERT INTO activity(app,detected_at) VALUES(?,?)",
                               (app, datetime.now().isoformat()))
                    db.commit()
                self.root.after(0, lambda a=app: self.activity.insert(0,
                    f"{datetime.now().strftime('%H:%M:%S')}  Detected: {a}"))
            self.last_seen = matches
            time.sleep(5)

    def close(self):
        self.running = False
        self.root.destroy()

if __name__ == "__main__":
    if platform.system() not in ("Windows", "Darwin"):
        print("GameBlock desktop companion currently supports Windows and macOS.")
        sys.exit(1)
    app_root = tk.Tk()
    GameBlockApp(app_root)
    app_root.mainloop()