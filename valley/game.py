"""Closing and starting the game. It is found by its program's name, as Underdeck finds it."""

import os
import signal
import subprocess
import time
from pathlib import Path

from folders import APP_ID

PROGRAMS = ("disneydreamlightvalley.exe", "disney dreamlight valley.exe")


def processes(proc="/proc"):
    found = []
    for folder in Path(proc).glob("[0-9]*"):
        try:
            first = (folder / "cmdline").read_bytes().split(b"\0")[0]
        except OSError:
            continue
        if first.decode(errors="replace").replace("\\", "/").rsplit("/", 1)[-1].lower() in PROGRAMS:
            found.append(int(folder.name))
    return found


def close(find=processes, kill=os.kill, wait=time.sleep):
    """Asks first, then insists. True when nothing is left."""
    for sig, tries in ((signal.SIGTERM, 20), (signal.SIGKILL, 10)):
        for pid in find():
            try:
                kill(pid, sig)
            except ProcessLookupError:
                pass
        for _ in range(tries):
            if not find():
                return True
            wait(0.5)
    return False


def start():
    subprocess.Popen(["xdg-open", f"steam://rungameid/{APP_ID}"], start_new_session=True,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
