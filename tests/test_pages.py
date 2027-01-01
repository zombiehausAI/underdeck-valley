"""The checklist's days, and reading the wiki's pages. The pages here are made up."""

import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "valley"))

import critters
import wiki
from today import Checklist

DAYS = "".join(f"\n|{cell}" for cell in ["All day", "N/A", "10 PM - 2 AM", "6 AM - 12 PM", "N/A", "N/A", "N/A"])
CRITTERS = f"""==Critter Types==
{{| class="wikitable"
|-
! Picture !! Name
|-
|[[File:a.png]]
|Foxes
|Salmon
|{{{{InlineIcon|Seafood|iconOnly}}}} [[:Category:Seafood|Any Seafood]]
|Meadow
|Wait for it.
|}}
==Critter Schedules==
{{| class="wikitable"
|-
|[[File:a.png]]
|{{{{name|Red Fox}}}}
|Meadow{DAYS}
|}}
"""


class Pages(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.TemporaryDirectory()
        self.folder = Path(self.work.name)

    def tearDown(self):
        self.work.cleanup()

    def test_ticks_end_with_their_own_day(self):
        now = [datetime(2027, 1, 1, 23, 0)]
        checklist = Checklist(self.folder / "today.json", lambda: now[0])
        checklist.tick("gift:Someone")
        checklist.tick("chest:Blue chests")
        now[0] = datetime(2027, 1, 2, 4, 0)  # past midnight, before five
        self.assertTrue(checklist.done("gift:Someone"))
        self.assertFalse(checklist.done("chest:Blue chests"))
        now[0] = datetime(2027, 1, 2, 5, 0)
        self.assertFalse(Checklist(self.folder / "today.json", lambda: now[0]).done("gift:Someone"))

    def test_who_is_about(self):
        species = critters.read(CRITTERS)
        self.assertEqual((species[0]["name"], species[0]["liked"]), ("Foxes", "Any Seafood"))

        def colour(day, hour):
            one = critters.about(species, day, hour)[0]["colours"][0]
            return one["state"], one["note"]

        self.assertEqual(colour(0, 12), ("here", "all day"))
        self.assertEqual(colour(1, 12), ("away", ""))
        self.assertEqual(colour(2, 12), ("later", "from 10 PM"))
        self.assertEqual(colour(3, 1), ("here", "until 2 AM"))  # Tuesday night's window

    def test_a_card_is_plain_words(self):
        page = {"title": "A Dish", "text": "{{Infobox\n|type = Meal\n|ingredients = {{IngredientList|Rice|1}}\n}}\n"
                "'''A Dish''' is a [[Meal|meal]].<ref>x</ref>\n== Quests ==\n{|\n|-\n|a\n|}\n== Trivia ==\nno"}
        card = wiki.card(page)
        self.assertEqual(card["text"], "A Dish is a meal.")
        self.assertIn(["Type", "Meal"], card["facts"])
        self.assertIn(["Ingredients", "Rice"], card["facts"])

    def test_a_kept_page_answers_when_the_wiki_does_not(self):
        now = [0]
        answers = [{"parse": {"title": "Page", "wikitext": {"*": "words"}}}]

        def fetch(_):
            if not answers:
                raise OSError("refused")
            return answers.pop()

        kept = wiki.Wiki(self.folder, fetch, lambda: now[0])
        kept.wikitext("Page")
        now[0] = wiki.WEEK * 2
        self.assertEqual(kept.wikitext("Page")["text"], "words")
        with self.assertRaises(OSError):
            kept.wikitext("Other")


if __name__ == "__main__":
    unittest.main()
