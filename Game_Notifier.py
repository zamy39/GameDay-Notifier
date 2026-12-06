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


def load_config():  # Checks if file is okay, if file is deleted change basic settings
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "team": "Your team",
        "ics_path": "",
        "silent_no_game": False,
        "autostart": False,
    }


def save_config(team, ics_path, silent_no_game, autostart):  # Saves users settings
    data = {
        "team": team.strip() or "GameNotification",
        "ics_path": ics_path.strip(),
        "silent_no_game": silent_no_game,
        "autostart": autostart,
    }
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def set_autostart(enable):  # Autostart setup
    system = platform.system()

    # Check if running .exe / Linux-binary or .py script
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

        # Poistetaan vanha VBS-tiedosto, jos sellainen jäi aiemmasta versiosta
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

def parse_ics_file(file_path): # Reads .ics file
    if not file_path or not os.path.exists(file_path):
        return []

    with open(file_path, "r", encoding="utf-8") as f:
        ics_content = f.read().replace("\r\n", "\n").replace("\r", "\n")

    cal = icalendar.Calendar.from_ical(ics_content)
    today = datetime.now(FINLAND_TZ).date()
    games_today = []

    for component in cal.walk():
        if component.name == "VEVENT":  # checks ics file and picks games
            dt_start = component.get("DTSTART").dt

            if isinstance(
                dt_start, datetime
            ):  # checks if has starting time or is it just date
                if dt_start.tzinfo is None:
                    dt_start = pytz.utc.localize(dt_start)
                finland_dt = dt_start.astimezone(
                    FINLAND_TZ
                )  # change time and day to Finland
                event_date = finland_dt.date()
            else:
                finland_dt = None
                event_date = dt_start

            if event_date == today:
                opponent = str(component.get("SUMMARY"))
                if finland_dt:
                    orig_str = dt_start.strftime("%d.%m.%Y klo %H:%M (%Z)")
                    fin_str = finland_dt.strftime("%d.%m.%Y klo %H:%M")
                else:
                    orig_str = "TBD"
                    fin_str = "TBD"

                games_today.append({
                    "opponent": opponent,
                    "original_time": orig_str,
                    "finland_time": fin_str,
                    "finland_dt": finland_dt,
                })

    return games_today


def show_popup(team_name, game, title_prefix="Gameday!"): # Gameday popup window
    root = tk.Tk()
    root.title(f"{team_name} - {title_prefix}")
    root.attributes("-topmost", True)
    root.bell()

    tk.Label(
        root,
        text=f"{title_prefix}\n{game['opponent']}",
        font=("Helvetica", 15, "bold"),
    ).pack(pady=12, padx=25)
    tk.Label(
        root, text=f"Finland time: {game['finland_time']}", font=("Helvetica", 12)
    ).pack(pady=2)
    tk.Label(
        root,
        text=f"Local time: {game['original_time']}",
        font=("Helvetica", 10),
    ).pack(pady=2)

    tk.Button(root, text="OK / Close", command=root.destroy, width=15).pack(
        pady=15
    )
    root.mainloop()


def show_no_game_popup(team_name): # Not game popup
    root = tk.Tk()
    root.title(team_name)
    root.attributes("-topmost", True)
    tk.Label(root, text="No game today!", font=("Helvetica", 15, "bold")).pack(
        pady=20, padx=35
    )
    tk.Button(root, text="OK", command=root.destroy, width=12).pack(pady=10)
    root.mainloop()  # Waits user confirm message


def open_menu_window(): # Setup menu
    config = load_config()
    root = tk.Tk()
    root.title("Game notice - Settings")
    root.geometry("460x325")

    tk.Label(
        root, text="Team name (for title):", font=("Helvetica", 10, "bold")
    ).pack(pady=(15, 2), padx=20, anchor="w")
    team_entry = tk.Entry(root, width=45, font=("Helvetica", 10))
    team_entry.insert(0, config.get("team", "Your team"))
    team_entry.pack(padx=20, anchor="w")

    tk.Label(
        root, text="Chosen calendar file (.ics):", font=("Helvetica", 10, "bold")
    ).pack(pady=(15, 2), padx=20, anchor="w")

    file_frame = tk.Frame(root)
    file_frame.pack(padx=20, fill="x")

    path_var = tk.StringVar(value=config.get("ics_path", ""))
    path_entry = tk.Entry(
        file_frame, textvariable=path_var, width=33, font=("Helvetica", 9)
    )
    path_entry.pack(side="left", padx=(0, 8))

    def browse_file():
        filename = filedialog.askopenfilename(
            title="Choose calendar file (.ics)",
            filetypes=[("iCalendar files", "*.ics"), ("All files", "*.*")],
        )
        if filename:
            path_var.set(filename)

    tk.Button(file_frame, text="Browse...", command=browse_file, width=10).pack(
        side="left"
    )

    autostart_var = tk.BooleanVar(value=config.get("autostart", False))
    tk.Checkbutton(
        root,
        text="Start automatically when computer boots up",
        variable=autostart_var,
        font=("Helvetica", 9),
    ).pack(pady=(12, 2), padx=20, anchor="w")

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
        if not path_var.get():
            messagebox.showwarning("Missing file", "Choose first .ics file!")
            return
        save_config(
            team_entry.get(),
            path_var.get(),
            silent_var.get(),
            autostart_var.get(),
        )
        set_autostart(autostart_var.get())
        messagebox.showinfo("Saved", "Settings saved")

    def save_and_test():
        if not path_var.get():
            messagebox.showwarning("Missing file", "Choose first .ics file!")
            return
        save_config(
            team_entry.get(),
            path_var.get(),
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


def run_reminder(is_autostart=True): # Logic
    if is_autostart:
        time.sleep(10)
    config = load_config()
    ics_path = config.get("ics_path", "")
    team_name = config.get("team", "Game notice")
    silent_no_game = config.get("silent_no_game", False)

    if not ics_path or not os.path.exists(ics_path):
        open_menu_window()
        return

    games = parse_ics_file(ics_path)

    if not games:
        if not silent_no_game or not is_autostart:
            show_no_game_popup(team_name)
        sys.exit(0)

    game = games[0]
    show_popup(team_name, game, title_prefix="Today is gameday!")

    if game["finland_dt"]:
        reminder_time = game["finland_dt"] - timedelta(minutes=10)
        while datetime.now(FINLAND_TZ) < reminder_time:
            time.sleep(30)

        if datetime.now(FINLAND_TZ) < game["finland_dt"]:
            show_popup(
                team_name, game, title_prefix="Game is starting in 10 minutes!"
            )

if __name__ == "__main__":
    if "--autostart" in sys.argv:
        run_reminder(is_autostart=True)
    else:
        open_menu_window()
