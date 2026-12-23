import os
import sys
import json
import time
import threading
import subprocess
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import psutil

APP_NAME = "Hasher"
DATA_DIR = Path(os.getenv("APPDATA", str(Path.home()))) / "Hasher"
PROFILES_FILE = DATA_DIR / "profiles.json"
DATA_DIR.mkdir(parents=True, exist_ok=True)

BG = "#f4f6fa"
CARD = "#ffffff"
TEXT = "#172033"
MUTED = "#687386"
ACCENT = "#6257d9"
GREEN = "#16845b"
BORDER = "#e2e7ef"

def load_profiles():
    try:
        return json.loads(PROFILES_FILE.read_text(encoding="utf-8"))
    except Exception:
        return []

def save_profiles(profiles):
    PROFILES_FILE.write_text(json.dumps(profiles, indent=2), encoding="utf-8")

class HasherApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Hasher — System Optimizer")
        self.geometry("1040x700")
        self.minsize(900, 620)
        self.configure(bg=BG)
        self.profiles = load_profiles()
        self.running_process = None
        self._build()
        self.refresh_stats()
        self.refresh_profiles()

    def _build(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Treeview", background=CARD, fieldbackground=CARD,
                        foreground=TEXT, rowheight=29, borderwidth=0)
        style.configure("Treeview.Heading", background="#edf0f6",
                        foreground=TEXT, font=("Segoe UI", 9, "bold"))
        style.map("Treeview", background=[("selected", "#e8e6ff")],
                  foreground=[("selected", TEXT)])
        style.configure("TProgressbar", troughcolor="#e8edf4",
                        background=ACCENT, thickness=9)

        header = tk.Frame(self, bg=CARD, height=74, highlightbackground=BORDER, highlightthickness=1)
        header.pack(fill="x")
        tk.Label(header, text="HASHER", bg=CARD, fg=TEXT,
                 font=("Segoe UI", 21, "bold")).pack(side="left", padx=(26, 8), pady=17)
        tk.Label(header, text="SYSTEM OPTIMIZATION", bg=CARD, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(side="left", pady=23)
        tk.Label(header, text="Windows 10 / 11  •  Preview 0.1", bg=CARD, fg=MUTED,
                 font=("Segoe UI", 9)).pack(side="right", padx=24)

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=22, pady=20)

        self.tabs = ttk.Notebook(body)
        self.tabs.pack(fill="both", expand=True)
        self.dashboard = tk.Frame(self.tabs, bg=BG)
        self.games = tk.Frame(self.tabs, bg=BG)
        self.cleaner = tk.Frame(self.tabs, bg=BG)
        self.about = tk.Frame(self.tabs, bg=BG)
        self.tabs.add(self.dashboard, text="  Overview  ")
        self.tabs.add(self.games, text="  Game Profiles  ")
        self.tabs.add(self.cleaner, text="  Safe Cleaner  ")
        self.tabs.add(self.about, text="  About  ")
        self._build_dashboard()
        self._build_games()
        self._build_cleaner()
        self._build_about()

    def card(self, parent, title, value="—", subtitle=""):
        frame = tk.Frame(parent, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        tk.Label(frame, text=title.upper(), bg=CARD, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=16, pady=(14, 3))
        val = tk.Label(frame, text=value, bg=CARD, fg=TEXT,
                       font=("Segoe UI", 23, "bold"))
        val.pack(anchor="w", padx=16)
        tk.Label(frame, text=subtitle, bg=CARD, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=16, pady=(2, 14))
        return frame, val

    def _build_dashboard(self):
        top = tk.Frame(self.dashboard, bg=BG)
        top.pack(fill="x", pady=(4, 14))
        for i in range(3):
            top.grid_columnconfigure(i, weight=1)
        self.cpu_card, self.cpu_value = self.card(top, "CPU usage", "—", "Current processor load")
        self.ram_card, self.ram_value = self.card(top, "Memory usage", "—", "Used / total RAM")
        self.disk_card, self.disk_value = self.card(top, "System drive", "—", "Used space")
        for i, c in enumerate((self.cpu_card, self.ram_card, self.disk_card)):
            c.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 7, 7 if i < 2 else 0))

        info = tk.Frame(self.dashboard, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        info.pack(fill="x", pady=(0, 14))
        tk.Label(info, text="Resource monitor", bg=CARD, fg=TEXT,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=16, pady=(14, 8))
        self.cpu_bar = ttk.Progressbar(info, maximum=100)
        self.cpu_bar.pack(fill="x", padx=16, pady=5)
        self.ram_bar = ttk.Progressbar(info, maximum=100)
        self.ram_bar.pack(fill="x", padx=16, pady=5)
        self.stats_note = tk.Label(info, text="Live monitoring. Hasher does not terminate Windows services.",
                                   bg=CARD, fg=MUTED, font=("Segoe UI", 9))
        self.stats_note.pack(anchor="w", padx=16, pady=(6, 14))

        actions = tk.Frame(self.dashboard, bg=BG)
        actions.pack(fill="x")
        self._button(actions, "Refresh metrics", self.refresh_stats).pack(side="left")
        tk.Label(actions, text="Hasher reports real measurements; it does not promise artificial FPS gains.",
                 bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(side="left", padx=14, pady=10)

    def _button(self, parent, label, command, primary=False):
        return tk.Button(parent, text=label, command=command,
                         bg=ACCENT if primary else CARD,
                         fg="white" if primary else TEXT,
                         activebackground="#5147c4" if primary else "#edf0f6",
                         activeforeground="white" if primary else TEXT,
                         relief="flat", bd=0, padx=15, pady=9,
                         font=("Segoe UI", 9, "bold"), cursor="hand2")

    def refresh_stats(self):
        try:
            cpu = psutil.cpu_percent(interval=0.15)
            mem = psutil.virtual_memory()
            disk_root = Path.home().anchor or "C:\\"
            disk = psutil.disk_usage(disk_root)
            self.cpu_value.config(text=f"{cpu:.0f}%")
            self.ram_value.config(text=f"{mem.percent:.0f}%")
            self.disk_value.config(text=f"{disk.percent:.0f}%")
            self.cpu_bar["value"] = cpu
            self.ram_bar["value"] = mem.percent
            self.stats_note.config(text=f"RAM: {mem.used / 1024**3:.1f} / {mem.total / 1024**3:.1f} GB   •   "
                                        f"Disk free: {disk.free / 1024**3:.1f} GB")
        except Exception as exc:
            self.stats_note.config(text=f"Could not read metrics: {exc}")
        self.after(2500, self.refresh_stats)

    def _build_games(self):
        panel = tk.Frame(self.games, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        panel.pack(fill="both", expand=True, pady=4)
        tk.Label(panel, text="Game profiles", bg=CARD, fg=TEXT,
                 font=("Segoe UI", 15, "bold")).pack(anchor="w", padx=18, pady=(16, 4))
        tk.Label(panel, text="Add a game executable and optional launch arguments. Hasher launches it and can temporarily set Above Normal priority.",
                 bg=CARD, fg=MUTED, font=("Segoe UI", 9), wraplength=850).pack(anchor="w", padx=18, pady=(0, 12))
        form = tk.Frame(panel, bg=CARD)
        form.pack(fill="x", padx=18)
        tk.Label(form, text="Profile name", bg=CARD, fg=TEXT).grid(row=0, column=0, sticky="w")
        self.game_name = tk.Entry(form, width=24, relief="solid", bd=1)
        self.game_name.grid(row=1, column=0, padx=(0, 10), pady=5, ipady=5)
        tk.Label(form, text="Executable (.exe)", bg=CARD, fg=TEXT).grid(row=0, column=1, sticky="w")
        self.game_path = tk.Entry(form, width=54, relief="solid", bd=1)
        self.game_path.grid(row=1, column=1, padx=(0, 8), pady=5, ipady=5)
        self._button(form, "Browse", self.browse_game).grid(row=1, column=2)
        tk.Label(form, text="Launch arguments (optional)", bg=CARD, fg=TEXT).grid(row=2, column=0, sticky="w", pady=(8, 0))
        self.game_args = tk.Entry(form, width=70, relief="solid", bd=1)
        self.game_args.grid(row=3, column=0, columnspan=2, sticky="w", pady=5, ipady=5)
        self._button(form, "Add profile", self.add_profile, True).grid(row=3, column=2, padx=8)

        self.profile_tree = ttk.Treeview(panel, columns=("path", "args"), show="headings", height=8)
        self.profile_tree.heading("path", text="Executable")
        self.profile_tree.heading("args", text="Arguments")
        self.profile_tree.column("path", width=520)
        self.profile_tree.column("args", width=250)
        self.profile_tree.pack(fill="both", expand=True, padx=18, pady=12)
        buttons = tk.Frame(panel, bg=CARD)
        buttons.pack(fill="x", padx=18, pady=(0, 16))
        self._button(buttons, "Launch selected", self.launch_selected, True).pack(side="left")
        self._button(buttons, "Remove selected", self.remove_selected).pack(side="left", padx=8)

    def browse_game(self):
        path = filedialog.askopenfilename(filetypes=[("Windows applications", "*.exe"), ("All files", "*.*")])
        if path:
            self.game_path.delete(0, "end")
            self.game_path.insert(0, path)
            if not self.game_name.get().strip():
                self.game_name.insert(0, Path(path).stem)

    def add_profile(self):
        name = self.game_name.get().strip()
        path = self.game_path.get().strip()
        args = self.game_args.get().strip()
        if not name or not path or not Path(path).is_file():
            messagebox.showerror("Hasher", "Enter a profile name and select an existing .exe file.")
            return
        self.profiles.append({"name": name, "path": path, "args": args})
        save_profiles(self.profiles)
        self.refresh_profiles()
        self.game_name.delete(0, "end")
        self.game_path.delete(0, "end")
        self.game_args.delete(0, "end")

    def refresh_profiles(self):
        if not hasattr(self, "profile_tree"):
            return
        for item in self.profile_tree.get_children():
            self.profile_tree.delete(item)
        for i, p in enumerate(self.profiles):
            self.profile_tree.insert("", "end", iid=str(i), values=(p["path"], p.get("args", "")), text=p["name"])

    def selected_profile(self):
        selection = self.profile_tree.selection()
        return int(selection[0]) if selection else None

    def launch_selected(self):
        idx = self.selected_profile()
        if idx is None:
            messagebox.showinfo("Hasher", "Select a game profile first.")
            return
        profile = self.profiles[idx]
        path = profile["path"]
        if not Path(path).is_file():
            messagebox.showerror("Hasher", "The executable no longer exists.")
            return
        try:
            import shlex
            args = shlex.split(profile.get("args", ""), posix=False) if profile.get("args") else []
            proc = subprocess.Popen([path] + args, cwd=str(Path(path).parent))
            self._watch_game(proc)
            messagebox.showinfo("Hasher", f"Started {profile['name']}.\nHasher will try to apply Above Normal priority.")
        except Exception as exc:
            messagebox.showerror("Hasher", f"Could not launch game:\n{exc}")

    def _watch_game(self, proc):
        def worker():
            try:
                p = psutil.Process(proc.pid)
                if os.name == "nt":
                    p.nice(psutil.ABOVE_NORMAL_PRIORITY_CLASS)
                else:
                    p.nice(-1)
            except Exception:
                pass
            proc.wait()
        threading.Thread(target=worker, daemon=True).start()

    def remove_selected(self):
        idx = self.selected_profile()
        if idx is None:
            return
        del self.profiles[idx]
        save_profiles(self.profiles)
        self.refresh_profiles()

    def _build_cleaner(self):
        panel = tk.Frame(self.cleaner, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        panel.pack(fill="both", expand=True, pady=4)
        tk.Label(panel, text="Safe temporary-file cleanup", bg=CARD, fg=TEXT,
                 font=("Segoe UI", 15, "bold")).pack(anchor="w", padx=18, pady=(18, 5))
        tk.Label(panel, text="Scans your current user's TEMP folder. Only files older than 7 days are eligible. Locked files and folders are skipped. Review the scan before deleting.",
                 bg=CARD, fg=MUTED, wraplength=850, justify="left").pack(anchor="w", padx=18, pady=(0, 14))
        self.clean_result = tk.Label(panel, text="No scan performed.", bg=CARD, fg=TEXT,
                                     font=("Segoe UI", 11))
        self.clean_result.pack(anchor="w", padx=18, pady=10)
        row = tk.Frame(panel, bg=CARD)
        row.pack(anchor="w", padx=18, pady=8)
        self._button(row, "Scan TEMP", self.scan_temp, True).pack(side="left")
        self._button(row, "Delete eligible files", self.clean_temp).pack(side="left", padx=8)
        tk.Label(panel, text="Hasher does not touch Windows system folders, browser profiles, game saves, or application caches.",
                 bg=CARD, fg=GREEN, font=("Segoe UI", 9)).pack(anchor="w", padx=18, pady=18)
        self.temp_candidates = []

    def scan_temp(self):
        temp = Path(os.getenv("TEMP", str(Path.home() / "AppData/Local/Temp")))
        cutoff = time.time() - 7 * 24 * 3600
        candidates = []
        total = 0
        for root, dirs, files in os.walk(temp):
            dirs[:] = [d for d in dirs if not (Path(root) / d).is_symlink()]
            for filename in files:
                p = Path(root) / filename
                try:
                    if p.is_file() and not p.is_symlink() and p.stat().st_mtime < cutoff:
                        size = p.stat().st_size
                        candidates.append(p)
                        total += size
                except (OSError, PermissionError):
                    continue
        self.temp_candidates = candidates
        self.clean_result.config(text=f"Found {len(candidates)} eligible files • {total / 1024**2:.1f} MB potentially reclaimable.")
        messagebox.showinfo("Scan complete", f"Found {len(candidates)} old temporary files.\nPotential space: {total / 1024**2:.1f} MB\nNothing has been deleted.")

    def clean_temp(self):
        if not self.temp_candidates:
            messagebox.showinfo("Hasher", "Run a scan first. No files will be deleted automatically.")
            return
        if not messagebox.askyesno("Confirm cleanup", f"Attempt to delete {len(self.temp_candidates)} scanned files older than 7 days? Locked files will be skipped."):
            return
        deleted = 0
        freed = 0
        for p in self.temp_candidates:
            try:
                size = p.stat().st_size
                p.unlink()
                deleted += 1
                freed += size
            except (OSError, PermissionError):
                continue
        self.temp_candidates = []
        self.clean_result.config(text=f"Deleted {deleted} files • freed {freed / 1024**2:.1f} MB. Locked files were skipped.")
        messagebox.showinfo("Cleanup finished", f"Deleted: {deleted}\nFreed: {freed / 1024**2:.1f} MB")

    def _build_about(self):
        panel = tk.Frame(self.about, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        panel.pack(fill="both", expand=True, pady=4)
        tk.Label(panel, text="Hasher", bg=CARD, fg=TEXT, font=("Segoe UI", 22, "bold")).pack(anchor="w", padx=22, pady=(22, 4))
        tk.Label(panel, text="A transparent Windows utility for resource monitoring, game launching profiles and conservative temporary-file cleanup.",
                 bg=CARD, fg=MUTED, wraplength=820, justify="left", font=("Segoe UI", 10)).pack(anchor="w", padx=22, pady=8)
        tk.Label(panel, text="Current build: 0.1.0 • Python • Tkinter • psutil", bg=CARD, fg=TEXT,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=22, pady=8)
        tk.Label(panel, text="Limitations: this version does not modify game rendering, remove 3D scenes, hide skyboxes, disable Windows services, or guarantee higher FPS. Those functions require game/engine-specific support and careful Windows testing.",
                 bg=CARD, fg=MUTED, wraplength=820, justify="left").pack(anchor="w", padx=22, pady=8)

if __name__ == "__main__":
    app = HasherApp()
    app.mainloop()
