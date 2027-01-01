"""Finding the game and its save, and closing it, all against pretend folders."""

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "valley"))

import folders
import game


class Game(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.TemporaryDirectory()
        self.root = Path(self.work.name)

    def tearDown(self):
        self.work.cleanup()

    def process(self, number, command):
        folder = self.root / "proc" / str(number)
        folder.mkdir(parents=True)
        (folder / "cmdline").write_bytes(command.encode() + b"\0")

    def test_finds_only_the_game(self):
        self.process(10, "Z:\\games\\DisneyDreamlightValley.exe")
        self.process(11, "/usr/bin/python3")
        self.process(12, "/games/Disney Dreamlight Valley.exe")
        self.assertEqual(sorted(game.processes(self.root / "proc")), [10, 12])

    def test_asks_before_insisting(self):
        running, sent = [7], []

        def kill(pid, sig):
            sent.append(sig)
            if sig == game.signal.SIGKILL:
                running.clear()

        self.assertTrue(game.close(lambda: list(running), kill, lambda _: None))
        self.assertEqual(sent, [game.signal.SIGTERM, game.signal.SIGKILL])

    def test_the_save_used_last_in_another_library(self):
        home, library = self.root / "home", self.root / "drive"
        listing = home / ".local/share/Steam/steamapps/libraryfolders.vdf"
        listing.parent.mkdir(parents=True)
        listing.write_text(f'"libraryfolders" {{ "1" {{ "path" "{library}" }} }}')
        for name, when in (("steam_1_r", 1000), ("steam_2_r", 2000)):
            folder = library / folders.IN_PREFIX / name
            folder.mkdir(parents=True)
            (folder / "profile.json").write_text("x")
            os.utime(folder / "profile.json", (when, when))
        self.assertEqual(folders.save_folder(home=home).name, "steam_2_r")

    def test_a_chosen_folder_must_exist(self):
        self.assertIsNone(folders.save_folder(str(self.root / "absent")))
        self.assertEqual(folders.save_folder(str(self.root)), self.root)


if __name__ == "__main__":
    unittest.main()
