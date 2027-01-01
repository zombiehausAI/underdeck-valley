"""Valley Companion for Underdeck: an unofficial helper for Disney Dreamlight Valley. Not
endorsed by Disney or Gameloft.

It starts and closes the game, backs up its save folder without looking inside, takes pictures of
the game's window, and keeps a checklist. Critter and wiki pages come from the community wiki.
It sends the game nothing and changes nothing in it, except a save you ask it to put back."""

import json
import os
import queue
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

import underdeck

import backups
import capture
import folders
import game
from critters import about, read
from today import Checklist
from wiki import Wiki, card

plugin = underdeck.Plugin()
state = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "underdeck" / "valley"
checklist = Checklist(state / "today.json")
wiki = Wiki(state)
jobs, lookups = queue.Queue(), queue.Queue()
session = {"since": None, "reminded": 0, "note": "", "busy": False}
known = {"villagers": [], "critters": [], "critterState": "busy"}
found = {"state": "idle", "matches": []}
PICTURES = (".png", ".jpg", ".jpeg", ".webp")


def option(key, fallback):
    value = plugin.settings.get(key, fallback)
    return value if isinstance(value, type(fallback)) else fallback


def save_folder():
    return folders.save_folder(option("savefolder", ""))


def backup_folder():
    return Path(option("backupfolder", "") or folders.user_folder("DOCUMENTS", "Documents") / "ValleyBackups").expanduser()


def shot_folder():
    return Path(option("shotfolder", "") or folders.user_folder("PICTURES", "Pictures") / "Dreamlight Valley").expanduser()


def running():
    return bool(game.processes())


def tell(title, text="", level="info"):
    """Says it on the pages. Only trouble is worth a banner, which would cover the tabs."""
    session["note"] = f"{title}. {text}" if text else title
    if level != "info":
        plugin.alert("valley", title, text, level, seconds=8)


# ---- backups ----

def back_up(why, only_if_changed=False, quiet=False):
    save = save_folder()
    if not save:
        raise backups.BackupError("No save folder was found. Set it under the plugin's settings.")
    name = backups.create(save, backup_folder(), why, only_if_changed=only_if_changed)
    if name:
        backups.prune(backup_folder(), option("keepmost", 30))
    if not quiet:
        tell("Backed up" if name else "Nothing has changed since the last backup")


def closed_game():
    if running():
        raise backups.BackupError("Close the game first.")


def automatic(why):
    """A backup nobody asked for just now: silent unless it fails."""
    if option("autobackup", True) and save_folder() and not running():
        back_up(why, only_if_changed=True, quiet=True)


def do_backup(_):
    closed_game()
    back_up("by hand")


def do_restore(name):
    closed_game()
    save = save_folder()
    if not save:
        raise backups.BackupError("No save folder was found. Start the game once, then restore.")
    backups.restore(save, backup_folder(), str(name))
    tell("Save restored", "If the game offers a cloud save, choose the one on this computer.")


# ---- the game ----

def do_start(_):
    if running():
        return tell("The game is already running")
    try:
        automatic("before starting")
    except backups.BackupError as error:
        tell("Starting without a backup", str(error), "warning")
    game.start()
    tell("Starting the game")


def do_close(_):
    tell("Closed the game" if game.close() else "The game would not close")


def do_restart(_):
    if not game.close():
        return tell("The game would not close", level="warning")
    time.sleep(5)  # Steam needs a moment to notice
    game.start()
    tell("Restarting the game")


def do_shot(_):
    picture = capture.shot()
    folder = shot_folder()
    folder.mkdir(parents=True, exist_ok=True)
    base = datetime.now().strftime("Valley_%Y-%m-%d_%H-%M-%S")
    path, number = folder / f"{base}.png", 1
    while path.exists():
        path, number = folder / f"{base}_{number:02d}.png", number + 1
    path.write_bytes(picture)
    tell("Picture taken")


def work():
    while True:
        job, value = jobs.get()
        session["busy"] = True
        plugin.send(status=status())
        try:
            job(value)
        except (backups.BackupError, capture.CaptureError) as error:
            tell("That did not work", str(error), "warning")
        except OSError as error:
            tell("That did not work", str(error.strerror or error), "warning")
        session["busy"] = False
        plugin.send(status=status(), backups=backup_list(), photos=photos())


# ---- what the pages show ----

@plugin.value("status", every=5)
def status():
    up = running()
    session["since"] = (session["since"] or time.time()) if up else None
    minutes = int((time.time() - session["since"]) // 60) if up else 0
    every = option("breakminutes", 0)
    if up and every and minutes // every > session["reminded"]:
        session["reminded"] = minutes // every
        plugin.alert("break", "Time for a stretch?", f"You have been playing for {minutes} minutes.", seconds=30)
    if not up:
        session["reminded"] = 0
    newest = next(iter(backups.listing(backup_folder())), None)
    return {"running": up, "minutes": minutes, "busy": session["busy"], "note": session["note"],
            "found": save_folder() is not None, "auto": option("autobackup", True), "keepmost": option("keepmost", 30),
            "breakminutes": every,
            "last": time.strftime("%a %-d %b, %H:%M", time.localtime(newest["when"])) if newest else ""}


@plugin.value("backups", every=10)
def backup_list():
    return [{"name": entry["name"], "when": time.strftime("%a %-d %b %Y, %H:%M", time.localtime(entry["when"])),
             "why": entry["why"], "size": f"{entry['size'] / 1e6:.1f} MB", "keep": entry["keep"]}
            for entry in backups.listing(backup_folder())[:100]]


@plugin.value("photos", every=10)
def photos():
    folder = shot_folder()
    files = [path for path in folder.glob("*") if path.suffix.lower() in PICTURES] if folder.is_dir() else []
    files.sort(key=lambda path: path.stat().st_mtime, reverse=True)
    return {"folder": str(folder), "files": [path.resolve().as_uri() for path in files[:500]]}


@plugin.value("today", every=20)
def today_values():
    return checklist.shown() | {"everyone": known["villagers"]}


@plugin.value("critters", every=30)
def critter_values():
    now = datetime.now()
    shown = about(known["critters"], (now.weekday() + 1) % 7, now.hour)
    for one in shown:
        for colour in one["colours"]:
            colour["fed"] = checklist.done(f"fed:{colour['name']}")
    shown.sort(key=lambda one: (not one["here"], one["name"]))
    return {"state": known["critterState"], "species": shown, "midnight": checklist.shown()["midnight"]}


def load_lists():
    """The villagers and critters, tried again every few minutes until the wiki answers."""
    while not (known["villagers"] and known["critters"]):
        try:
            known["villagers"] = known["villagers"] or sorted(wiki.villagers())
            known["critters"] = read(wiki.wikitext("Critters")["text"])
            known["critterState"] = "ok" if known["critters"] else "failed"
        except (OSError, ValueError, KeyError) as error:
            print("valley wiki:", repr(error), file=sys.stderr)
            known["critterState"] = "failed"
        plugin.send(today=today_values(), critters=critter_values())
        time.sleep(600)


def look_up():
    while True:
        kind, words = lookups.get()
        words = str(words).strip()[:80]
        if not words:
            continue
        matches = found["matches"]
        plugin.send(wiki={"state": "busy", "matches": matches})
        try:
            if kind == "search":
                matches = wiki.titles(words)
                words = matches[0] if matches else ""
            answer = card(wiki.wikitext(words)) | {"state": "ok"} if words else {"state": "none"}
        except (OSError, ValueError, KeyError) as error:
            print("valley wiki:", repr(error), file=sys.stderr)
            answer = {"state": "failed"}
        found.clear()
        found.update(answer, matches=matches)
        plugin.send(wiki=found)


for name, job in (("backup", do_backup), ("restore", do_restore), ("start", do_start), ("close", do_close),
                  ("restart", do_restart), ("shot", do_shot)):
    plugin.action(name)(lambda value=None, job=job: jobs.put((job, value)))


@plugin.action("keep")
def keep_backup(value):
    backups.keep(backup_folder(), value["name"], value["keep"])
    plugin.send(backups=backup_list())


@plugin.action("tick")
def tick(key):
    checklist.tick(str(key))
    plugin.send(today=today_values(), critters=critter_values())


@plugin.action("villager")
def villager(name):
    checklist.villager(str(name))
    plugin.send(today=today_values())


plugin.action("search")(lambda words: lookups.put(("search", words)))
plugin.action("open")(lambda title: lookups.put(("open", title)))


@plugin.on_detected
def came_or_went(there):
    # The game writes as it closes, so the backup waits a little.
    if not there:
        later = threading.Timer(20, lambda: jobs.put((lambda _: automatic("after playing"), None)))
        later.daemon = True
        later.start()


@plugin.on_settings
def changed(_):
    plugin.send(status=status(), backups=backup_list(), photos=photos())


for task in (work, load_lists, look_up):
    threading.Thread(target=task, daemon=True).start()
plugin.run()
