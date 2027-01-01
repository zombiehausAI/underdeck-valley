"""Backing up and putting back: nothing here may ever lose a save."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "valley"))

import backups


def contents(folder):
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in Path(folder).rglob("*") if p.is_file()}


class Backups(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.TemporaryDirectory()
        root = Path(self.work.name)
        self.save, self.store = root / "steam_1_r", root / "store"
        (self.save / "inner").mkdir(parents=True)
        (self.save / "profile.json").write_bytes(b"first")
        (self.save / "inner" / "bytes.bin").write_bytes(bytes(range(256)))
        self.first = contents(self.save)

    def tearDown(self):
        self.work.cleanup()

    def change(self, words=b"second"):
        (self.save / "profile.json").write_bytes(words)

    def test_a_backup_is_a_whole_copy(self):
        name = backups.create(self.save, self.store, "by hand")
        self.assertEqual(contents(self.store / name / "save"), self.first)
        self.assertEqual([e["why"] for e in backups.listing(self.store)], ["by hand"])

    def test_never_overwrites(self):
        one = backups.create(self.save, self.store, "by hand", now=1000)
        two = backups.create(self.save, self.store, "by hand", now=1000)
        self.assertNotEqual(one, two)
        self.assertEqual(len(backups.listing(self.store)), 2)

    def test_nothing_new_makes_nothing(self):
        backups.create(self.save, self.store, "by hand")
        self.assertIsNone(backups.create(self.save, self.store, "after playing", only_if_changed=True))

    def test_refuses_what_cannot_be_trusted(self):
        with self.assertRaises(backups.BackupError):
            backups.create(self.save, self.save / "store", "by hand")
        with self.assertRaises(backups.BackupError):
            backups.create(self.save / "absent", self.store, "by hand")
        os.symlink("/etc/hostname", self.save / "link")
        with self.assertRaises(backups.BackupError):
            backups.create(self.save, self.store, "by hand")
        self.assertEqual(backups.listing(self.store), [])

    def test_restore_brings_it_back_and_keeps_what_was_there(self):
        name = backups.create(self.save, self.store, "by hand", now=1000)
        self.change()
        (self.save / "extra").write_bytes(b"new")
        later = contents(self.save)
        backups.restore(self.save, self.store, name, now=2000)
        self.assertEqual(contents(self.save), self.first)
        newest = backups.listing(self.store)[0]
        self.assertEqual(newest["why"], "before restore")
        self.assertEqual(contents(self.store / newest["name"] / "save"), later)
        self.assertEqual(sorted(p.name for p in self.save.parent.iterdir()), ["steam_1_r", "store"])

    def test_a_damaged_backup_is_not_restored(self):
        name = backups.create(self.save, self.store, "by hand")
        (self.store / name / "save" / "profile.json").write_bytes(b"rotten")
        self.change()
        with self.assertRaises(backups.BackupError):
            backups.restore(self.save, self.store, name)
        self.assertEqual((self.save / "profile.json").read_bytes(), b"second")

    def test_a_failed_copy_leaves_the_save_alone(self):
        name = backups.create(self.save, self.store, "by hand", now=1000)
        self.change()
        real = backups.shutil.copytree

        def full_disk(source, target, *args, **kwargs):
            if str(target).endswith(".restoring"):
                raise OSError(28, "No space left on device")
            return real(source, target, *args, **kwargs)

        with mock.patch.object(backups.shutil, "copytree", full_disk), self.assertRaises(backups.BackupError):
            backups.restore(self.save, self.store, name, now=2000)
        self.assertEqual((self.save / "profile.json").read_bytes(), b"second")

    def test_no_restore_without_a_backup_of_now(self):
        name = backups.create(self.save, self.store, "by hand")
        self.change()
        with mock.patch.object(backups, "create", side_effect=backups.BackupError("no")):
            with self.assertRaises(backups.BackupError):
                backups.restore(self.save, self.store, name)
        self.assertEqual((self.save / "profile.json").read_bytes(), b"second")

    def test_clearing_away_spares_the_starred(self):
        names = []
        for number in range(5):
            self.change(str(number).encode())
            names.append(backups.create(self.save, self.store, "by hand", now=1000 + number))
        backups.keep(self.store, names[0], True)
        backups.prune(self.store, 2)
        self.assertEqual([e["name"] for e in backups.listing(self.store)], [names[4], names[3], names[0]])


if __name__ == "__main__":
    unittest.main()
