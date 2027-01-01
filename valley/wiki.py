"""The community wiki at dreamlightvalleywiki.com, CC BY-NC-SA. Only two kinds of question are
asked, search and one page's text, each kept on disk so that it is rarely asked twice. The site
sometimes refuses programs with a browser check; that is reported, never worked around."""

import json
import re
import time
import urllib.parse
import urllib.request

ROOT = "https://dreamlightvalleywiki.com/"
WEEK = 7 * 24 * 3600


def get(query):
    url = ROOT + "api.php?" + urllib.parse.urlencode(query | {"format": "json"})
    request = urllib.request.Request(url, headers={"User-Agent": "underdeck-valley"})
    with urllib.request.urlopen(request, timeout=20) as reply:
        return json.loads(reply.read(4 * 1024 * 1024))


class Wiki:
    def __init__(self, folder, fetch=get, clock=time.time):
        self.folder, self.fetch, self.clock = folder / "wiki", fetch, clock

    def wikitext(self, title):
        """A page's source, from the disk if it is recent, or if the wiki does not answer."""
        kept = self.folder / (urllib.parse.quote(title, safe="") + ".json")
        saved = json.loads(kept.read_text()) if kept.is_file() else None
        if saved and self.clock() - saved["when"] < WEEK:
            return saved
        try:
            answer = self.fetch({"action": "parse", "page": title, "prop": "wikitext", "redirects": 1})
            saved = {"when": self.clock(), "title": answer["parse"]["title"],
                     "text": answer["parse"]["wikitext"]["*"]}
        except (OSError, ValueError, KeyError):
            if saved:
                return saved
            raise
        self.folder.mkdir(parents=True, exist_ok=True)
        kept.write_text(json.dumps(saved))
        return saved

    def titles(self, words):
        found = self.fetch({"action": "opensearch", "search": words, "limit": 20, "namespace": 0})[1]
        return [title for title in found if "/" not in title][:8]

    def villagers(self):
        return list(dict.fromkeys(re.findall(r"File:[^|\n]+\|\[\[([^\]|]+)\]\]\|link=",
                                             self.wikitext("Characters")["text"])))


def address(title):
    return ROOT + urllib.parse.quote(title.replace(" ", "_"))


def plain(source):
    """Wiki source as words a person can read."""
    text = re.sub(r"<!--.*?-->|<ref[^>]*/>|<ref[^>]*>.*?</ref>|<gallery.*?</gallery>", "", source, flags=re.S)
    text = re.sub(r"\{\|.*?\n\|\}", "", text, flags=re.S)  # tables
    text = re.sub(r"\{\{[^{}]*\|\s*iconOnly\s*\}\}", "", text)  # a picture with no words
    # Templates, innermost first: those that name something keep the name.
    named = re.compile(r"\{\{\s*(?:name|inlineIcon|quest|Collection)\s*\|([^{}|]*)[^{}]*\}\}", re.I)
    for _ in range(6):
        text = named.sub(r"\1", text)
        text = re.sub(r"\{\{[^{}]*\}\}", "", text)
    text = re.sub(r"\[\[(?:File|Category|Image):(?:[^\[\]]|\[\[[^\]]*\]\])*\]\]", "", text)
    text = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]|]*)\]\]", r"\1", text)
    text = re.sub(r"\[https?://\S+ ([^\]]*)\]", r"\1", text)
    text = re.sub(r"<br\s*/?>", "\n", text)
    text = re.sub(r"<[^>]+>|'{2,}", "", text)
    text = re.sub(r"^=+\s*(.*?)\s*=+\s*$", r"\n\1", text, flags=re.M)
    text = re.sub(r"^[#*:]+\s*", "• ", text, flags=re.M)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def facts(source):
    """The few things worth showing from the box at the top of a page."""
    wanted = {"type": "Type", "category": "Kind", "energy": "Energy", "sellprice": "Sells for",
              "ingredients": "Ingredients", "universe": "From", "stars": "Stars"}
    found = []
    for key, label in wanted.items():
        match = re.search(rf"^\|\s*{key}\s*=\s*(.+)$", source, re.M)
        if not match:
            continue
        value = match.group(1)
        listed = re.search(r"\{\{IngredientList\s*\|([^|}]+)", value)
        value = listed.group(1) if listed else plain(value)
        if value.strip():
            found.append([label, value.strip()[:200]])
    return found


def card(page):
    text = re.sub(r"\{\{infobox.*?\n\}\}", "", page["text"], flags=re.S | re.I)
    text = re.split(r"^==\s*(?:History|Trivia|Gallery)\s*==", text, flags=re.M)[0]
    # A section that was only tables or pictures would leave its heading alone.
    sections = re.split(r"(?m)^(?==)", text)
    text = "".join(part for part in sections
                   if not part.startswith("=") or plain(part.partition("\n")[2]))
    return {"title": page["title"], "facts": facts(page["text"]), "text": plain(text)[:5000],
            "url": address(page["title"])}
