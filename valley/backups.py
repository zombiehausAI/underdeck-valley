"""Backups of the save folder, as whole copies. The contents are never read as anything but bytes.

A backup is <folder>/<name>/save/ with the files and <name>/backup.json with their checksums.
Nothing counts as a backup until every file in it matches, and a restore puts the copy beside the
save folder, checks it, and only then swaps the two."""

import hashlib
import json
import shutil
import time
from pathlib import Path


class BackupError(Exception):
    """Something to tell the user. Nothing was changed."""


def checksums(folder):
    sums = {}
    for path in sorted(Path(folder).rglob("*")):
        if path.is_symlink():
            raise BackupError("The save folder holds a link, which cannot be backed up safely.")
        if path.is_file():
            digest = hashlib.sha256()
            with path.open("rb") as file:
                for block in iter(lambda: file.read(1 << 20), b""):
                    digest.update(block)
            sums[path.relative_to(folder).as_posix()] = digest.hexdigest()
    return sums


def listing(store):
    """Newest first."""
    found = []
    for info in Path(store).glob("*/backup.json"):
        try:
            entry = json.loads(info.read_text())
            entry = {"name": info.parent.name, "when": float(entry["when"]), "why": str(entry["why"]),
                     "keep": bool(entry.get("keep")), "files": dict(entry["files"]), "size": int(entry["size"])}
        except (OSError, ValueError, KeyError, TypeError):
            continue
        found.append(entry)
    return sorted(found, key=lambda entry: (entry["when"], entry["name"]), reverse=True)


def create(save, store, why, now=None, only_if_changed=False):
    """Returns the new backup's name, or None if nothing changed since the newest one."""
    save, store = Path(save), Path(store)
    if not save.is_dir():
        raise BackupError("No save folder was found. Has the game been played on this computer?")
    if store.resolve().is_relative_to(save.resolve()):
        raise BackupError("The backup folder cannot be inside the save folder.")
    sums = checksums(save)
    if not sums:
        raise BackupError("The save folder is empty, so there is nothing to back up.")
    if only_if_changed and any(entry["files"] == sums for entry in listing(store)[:1]):
        return None
    now = now or time.time()
    base = time.strftime("%Y-%m-%d_%H-%M-%S", time.localtime(now))
    name, number = base, 1
    while (store / name).exists():
        name, number = f"{base}_{number:02d}", number + 1
    partial = store / f".{name}.partial"
    shutil.rmtree(partial, ignore_errors=True)
    try:
        shutil.copytree(save, partial / "save")
        if checksums(partial / "save") != sums:
            raise BackupError("The save changed while it was being copied. Try again with the game closed.")
        size = sum(path.stat().st_size for path in (partial / "save").rglob("*") if path.is_file())
        (partial / "backup.json").write_text(json.dumps(
            {"when": now, "why": why, "keep": False, "size": size, "files": sums}))
        partial.rename(store / name)
    except OSError as error:
        raise BackupError(f"The backup could not be written: {error.strerror}.") from error
    finally:
        shutil.rmtree(partial, ignore_errors=True)
    return name


def restore(save, store, name, now=None):
    """Puts a backup back. The current save is backed up first, and that must work."""
    save, store = Path(save), Path(store)
    entry = next((entry for entry in listing(store) if entry["name"] == name), None)
    if not entry:
        raise BackupError("That backup is gone.")
    source = store / entry["name"] / "save"
    if checksums(source) != entry["files"]:
        raise BackupError("That backup is damaged, so it was not restored.")
    if save.is_dir() and any(path.is_file() for path in save.rglob("*")):
        create(save, store, "before restore", now)
    fresh = save.with_name(save.name + ".restoring")
    old = save.with_name(save.name + ".replaced")
    shutil.rmtree(fresh, ignore_errors=True)
    shutil.rmtree(old, ignore_errors=True)
    try:
        shutil.copytree(source, fresh)
        if checksums(fresh) != entry["files"]:
            raise BackupError("The copy did not match the backup, so the save was left as it was.")
        if save.exists():
            save.rename(old)
        try:
            fresh.rename(save)
        except OSError:
            if old.exists():
                old.rename(save)
            raise
    except OSError as error:
        raise BackupError(f"The restore failed and the save was left as it was: {error.strerror}.") from error
    finally:
        shutil.rmtree(fresh, ignore_errors=True)
    shutil.rmtree(old, ignore_errors=True)


def keep(store, name, kept):
    if any(entry["name"] == name for entry in listing(store)):
        info = Path(store) / name / "backup.json"
        entry = json.loads(info.read_text())
        entry["keep"] = bool(kept)
        info.write_text(json.dumps(entry))


def prune(store, most):
    """Deletes the oldest beyond this many. Kept ones are neither counted nor deleted."""
    for entry in [entry for entry in listing(store) if not entry["keep"]][max(1, most):]:
        shutil.rmtree(Path(store) / entry["name"])
