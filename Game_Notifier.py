from datetime import datetime, timedelta
import json
import os
import platform
import sys
import time
import tkinter as tk
from tkinter import filedialog, messagebox
import icalendar
import pytz

# Saving file to home folder
CONFIG_FILE = os.path.join(
    os.path.expanduser("~"), ".game_notifier_settings.json"
)
FINLAND_TZ = pytz.timezone("Europe/Helsinki")


def load_config():  # Checks if file is okay, if file is deleted load basic settings
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                # Backwards compatibility if old single 'ics_path' exists
                if "ics_paths" not in data:
                    old_path = data.get("ics_path", "")
                    data["ics_paths"] = [old_path] if old_path else []
                return data
        except Exception:
            pass
    return {
        "team": "My Teams",
        "ics_paths": [],
        "silent_no_game": False,
        "autostart": False,
    }


def save_config(team, ics_paths, silent_no_game, autostart):  # Saves user settings
    data = {
        "team": team.strip() or "Game Day Notifier",
        "ics_paths": ics_paths,
        "silent_no_game": silent_no_game,
        "autostart": autostart,
    }
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def set_autostart(enable):  # Autostart setup
    system = platform.system()

    if getattr(sys, "frozen", False):
        exec_cmd = f'"{sys.executable}" --autostart'
    else:
        script_path = os.path.abspath(__file__)
        exec_cmd = f'"{sys.executable}" "{script_path}" --autostart'

    if system == "Linux":
        autostart_dir = os.path.expanduser("~/.config/autostart")
        desktop_file = os.path.join(autostart_dir, "game_notifier.desktop")
        if enable:
            os.makedirs(autostart_dir, exist_ok=True)
            content = (
                "[Desktop Entry]\n"
                "Type=Application\n"
                "Name=Game Day Notifier\n"
                f"Exec={exec_cmd}\n"
                "X-GNOME-Autostart-enabled=true\n"
            )
            with open(desktop_file, "w", encoding="utf-8") as f:
                f.write(content)
        elif os.path.exists(desktop_file):
            os.remove(desktop_file)

    elif system == "Windows":
        startup_dir = os.path.join(
            os.getenv("APPDATA"),
            "Microsoft",
            "Windows",
            "Start Menu",
            "Programs",
            "Startup",
        )
        bat_file = os.path.join(startup_dir, "GameDayNotifier.bat")
        old_vbs = os.path.join(startup_dir, "GameDayNotifier.vbs")

        if os.path.exists(old_vbs):
            os.remove(old_vbs)

        if enable:
            if getattr(sys, "frozen", False):
                win_cmd = f'start "" "{sys.executable}" --autostart'
            else:
                script_path = os.path.abspath(__file__)
                pythonw_exe = sys.executable.replace("python.exe", "pythonw.exe")
                win_cmd = f'start "" "{pythonw_exe}" "{script_path}" --autostart'

            with open(bat_file, "w", encoding="utf-8") as f:
                f.write(f"@echo off\n{win_cmd}\n")
        elif os.path.exists(bat_file):
            os.remove(bat_file)


def parse_ics_files(file_paths):  # Reads all selected .ics files
    now = datetime.now(FINLAND_TZ)
    # Sports day changes at 6:00 AM Finland time so night games belong to the previous evening
    sports_today = (now - timedelta(hours=6)).date()
    games_today = []

    for file_path in file_paths:
        if not file_path or not os.path.exists(file_path):
            continue

        with open(file_path, "r", encoding="utf-8") as f:
            ics_content = f.read().replace("\r\n", "\n").replace("\r", "\n")

        cal = icalendar.Calendar.from_ical(ics_content)

        for component in cal.walk():
            if component.name == "VEVENT":
                dt_start = component.get("DTSTART").dt

                if isinstance(dt_start, datetime):
                    if dt_start.tzinfo is None:
                        dt_start = pytz.utc.localize(dt_start)
                    finland_dt = dt_start.astimezone(FINLAND_TZ)

                    # Skip games that have already ended (3 hours from start)
                    if finland_dt + timedelta(hours=3) < now:
                        continue

                    event_date = (finland_dt - timedelta(hours=6)).date()
                else:
                    finland_dt = None
                    event_date = dt_start

                if event_date == sports_today:
                    opponent = str(component.get("SUMMARY"))
                    if finland_dt:
                        tz_name = str(dt_start.tzinfo)
                        if "UTC" in tz_name:
                            na_dt = dt_start.astimezone(pytz.timezone("America/Toronto"))
                            orig_str = na_dt.strftime("%d.%m.%Y klo %H:%M (%Z)")
                        elif "Helsinki" not in tz_name and "EET" not in tz_name:
                            orig_str = dt_start.strftime("%d.%m.%Y klo %H:%M (%Z)")
                        else:
                            orig_str = ""
                        fin_str = finland_dt.strftime("%d.%m.%Y klo %H:%M")
                    else:
                        orig_str = ""
                        fin_str = "TBD"

                    games_today.append({
                        "opponent": opponent,
                        "original_time": orig_str,
                        "finland_time": fin_str,
                        "finland_dt": finland_dt,
                    })


    # Sort games chronologically by Finnish start time
    games_today.sort(
        key=lambda g: g["finland_dt"] or datetime.max.replace(tzinfo=FINLAND_TZ)
    )
    return games_today


def show_games_popup(team_name, games, title_prefix="Today is gameday!"):
    root = tk.Tk()
    root.title(f"{team_name} - {title_prefix}")
    root.attributes("-topmost", True)
    root.bell()

    tk.Label(
        root,
        text=title_prefix,
        font=("Helvetica", 15, "bold"),
    ).pack(pady=(12, 8), padx=25)

    for game in games:
        frame = tk.Frame(root, relief="groove", borderwidth=1, padx=12, pady=6)
        frame.pack(pady=4, padx=20, fill="x")

        tk.Label(
            frame,
            text=game["opponent"],
            font=("Helvetica", 12, "bold"),
        ).pack(anchor="w")
        tk.Label(
            frame,
            text=f"Finland time: {game['finland_time']}",
            font=("Helvetica", 10),
        ).pack(anchor="w")
        tk.Label(
            frame,
            text=f"Local time: {game['original_time']}",
            font=("Helvetica", 9),
        ).pack(anchor="w")

    tk.Button(root, text="OK / Close", command=root.destroy, width=15).pack(
        pady=15
    )
    root.mainloop()


def show_no_game_popup(team_name):
    root = tk.Tk()
    root.title(team_name)
    root.attributes("-topmost", True)
    tk.Label(root, text="No game today!", font=("Helvetica", 15, "bold")).pack(
        pady=20, padx=35
    )
    tk.Button(root, text="OK", command=root.destroy, width=12).pack(pady=10)
    root.mainloop()


def open_menu_window():
    config = load_config()
    root = tk.Tk()
    root.title("Game Day Notifier - Settings")
    root.geometry("480x410")

    tk.Label(
        root, text="Window title (e.g. team names):", font=("Helvetica", 10, "bold")
    ).pack(pady=(15, 2), padx=20, anchor="w")
    team_entry = tk.Entry(root, width=48, font=("Helvetica", 10))
    team_entry.insert(0, config.get("team", "My Teams"))
    team_entry.pack(padx=20, anchor="w")

    tk.Label(
        root, text="Selected calendar files (.ics):", font=("Helvetica", 10, "bold")
    ).pack(pady=(15, 2), padx=20, anchor="w")

    # Listbox for multiple .ics files
    list_frame = tk.Frame(root)
    list_frame.pack(padx=20, fill="x")

    ics_listbox = tk.Listbox(list_frame, height=5, width=52, font=("Helvetica", 9))
    ics_listbox.pack(side="left", fill="x", expand=True)

    scrollbar = tk.Scrollbar(list_frame, orient="vertical", command=ics_listbox.yview)
    scrollbar.pack(side="right", fill="y")
    ics_listbox.config(yscrollcommand=scrollbar.set)

    # Load existing paths into listbox
    ics_paths = list(config.get("ics_paths", []))
    for p in ics_paths:
        ics_listbox.insert(tk.END, p)

    # Add / Remove buttons
    file_btn_frame = tk.Frame(root)
    file_btn_frame.pack(padx=20, pady=5, fill="x")

    def add_files():
        filenames = filedialog.askopenfilenames(
            title="Choose calendar file(s) (.ics)",
            filetypes=[("iCalendar files", "*.ics"), ("All files", "*.*")],
        )
        for fn in filenames:
            if fn not in ics_paths:
                ics_paths.append(fn)
                ics_listbox.insert(tk.END, fn)

    def remove_selected():
        selected = ics_listbox.curselection()
        for index in reversed(selected):
            ics_listbox.delete(index)
            del ics_paths[index]

    tk.Button(
        file_btn_frame, text="+ Add .ics file(s)...", command=add_files, width=18
    ).pack(side="left", padx=(0, 8))
    tk.Button(
        file_btn_frame, text="Remove selected", command=remove_selected, width=16
    ).pack(side="left")

    autostart_var = tk.BooleanVar(value=config.get("autostart", False))
    tk.Checkbutton(
        root,
        text="Start automatically when computer boots up",
        variable=autostart_var,
        font=("Helvetica", 9),
    ).pack(pady=(10, 2), padx=20, anchor="w")

    silent_var = tk.BooleanVar(value=config.get("silent_no_game", False))
    tk.Checkbutton(
        root,
        text="Don't show 'No game today!' window if no game",
        variable=silent_var,
        font=("Helvetica", 9),
    ).pack(pady=(2, 5), padx=20, anchor="w")

    btn_frame = tk.Frame(root)
    btn_frame.pack(pady=15)

    def save_only():
        if not ics_paths:
            messagebox.showwarning("Missing file", "Add at least one .ics file first!")
            return
        save_config(
            team_entry.get(),
            ics_paths,
            silent_var.get(),
            autostart_var.get(),
        )
        set_autostart(autostart_var.get())
        messagebox.showinfo("Saved", "Settings saved!")

    def save_and_test():
        if not ics_paths:
            messagebox.showwarning("Missing file", "Add at least one .ics file first!")
            return
        save_config(
            team_entry.get(),
            ics_paths,
            silent_var.get(),
            autostart_var.get(),
        )
        set_autostart(autostart_var.get())
        root.destroy()
        run_reminder(is_autostart=False)

    tk.Button(
        btn_frame,
        text="Save",
        command=save_only,
        width=14,
        font=("Helvetica", 10),
    ).pack(side="left", padx=5)
    tk.Button(
        btn_frame,
        text="Save and test now",
        command=save_and_test,
        width=18,
        bg="#2e7d32",
        fg="white",
        font=("Helvetica", 10, "bold"),
    ).pack(side="left", padx=5)

    root.mainloop()


def run_reminder(is_autostart=True):
    if is_autostart:
        time.sleep(10)
    config = load_config()
    ics_paths = config.get("ics_paths", [])
    team_name = config.get("team", "Game Day Notifier")
    silent_no_game = config.get("silent_no_game", False)

    valid_paths = [p for p in ics_paths if p and os.path.exists(p)]
    if not valid_paths:
        open_menu_window()
        return

    games = parse_ics_files(valid_paths)

    if not games:
        if not silent_no_game or not is_autostart:
            show_no_game_popup(team_name)
        sys.exit(0)

    # 1. Show all games happening today in a single startup window
    show_games_popup(team_name, games, title_prefix="Today is gameday!")

    # 2. Wait and alert 10 minutes before each game
    for game in games:
        if game["finland_dt"]:
            reminder_time = game["finland_dt"] - timedelta(minutes=10)
            while datetime.now(FINLAND_TZ) < reminder_time:
                time.sleep(30)

            if datetime.now(FINLAND_TZ) < game["finland_dt"]:
                show_games_popup(
                    team_name, [game], title_prefix="Game is starting in 10 minutes!"
                )


if __name__ == "__main__":
    if "--autostart" in sys.argv:
        run_reminder(is_autostart=True)
    else:
        open_menu_window()
