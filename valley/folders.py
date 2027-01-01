"""Where things are: the game's save folder in Steam's Proton prefix, and the user's folders."""

import re
import subprocess
from pathlib import Path

APP_ID = "1401590"
IN_PREFIX = f"steamapps/compatdata/{APP_ID}/pfx/drive_c/users/steamuser/AppData/LocalLow/Gameloft/Disney Dreamlight Valley"
STEAM_ROOTS = (".local/share/Steam", ".steam/steam", ".var/app/com.valvesoftware.Steam/.local/share/Steam")


def libraries(home):
    """Every Steam library folder: the installs themselves, and the ones they list."""
    found = []
    for root in (home / name for name in STEAM_ROOTS):
        listing = root / "steamapps" / "libraryfolders.vdf"
        paths = [root]
        if listing.is_file():
            paths += [Path(p) for p in re.findall(r'"path"\s+"([^"]+)"', listing.read_text(errors="replace"))]
        for path in paths:
            if path.is_dir() and path.resolve() not in found:
                found.append(path.resolve())
    return found


def save_folder(chosen="", home=None):
    """The folder to back up: steam_<number>_r, the one used last. None if there is none."""
    home = home or Path.home()
    if chosen:
        path = Path(chosen).expanduser()
        return path if path.is_dir() else None
    found = [folder for library in libraries(home) for folder in (library / IN_PREFIX).glob("steam_*_r")
             if folder.is_dir()]
    return max(found, key=newest, default=None)


def newest(folder):
    return max((path.stat().st_mtime for path in folder.rglob("*") if path.is_file()), default=0)


def user_folder(kind, fallback):
    """The desktop's own Documents or Pictures folder, whatever it is called."""
    try:
        answer = subprocess.run(["xdg-user-dir", kind], capture_output=True, text=True, timeout=5).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        answer = ""
    return Path(answer) if answer and Path(answer) != Path.home() else Path.home() / fallback
