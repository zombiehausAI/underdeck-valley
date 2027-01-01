"""Who eats what and who is about when, read from the wiki's two tables on critters."""

import re

from wiki import plain


def cells(row):
    """A table row's cells, without their styling."""
    row = re.sub(r"<!--.*?-->|<ref[^>]*/>|<ref[^>]*>.*?</ref>", "", row, flags=re.S)
    found = []
    for part in re.split(r"\n\s*\|(?![}\-])|\|\|", row)[1:]:
        style = re.match(r'\s*(?:[\w-]+\s*=\s*(?:"[^"]*"|\w+)\s*)+\|', part)
        found.append(part[style.end():].strip() if style else part.strip())
    return found


def words(cell):
    """A cell as one line."""
    text = plain(re.sub(r"<br\s*/?>", "\n", cell))
    return ", ".join(line.lstrip("• ").strip() for line in text.split("\n") if line.strip())


def rows(source, heading):
    section = re.search(rf"^==\s*{heading}\s*==(.*?)(?=^==[^=]|\Z)", source, re.M | re.S)
    if not section:
        return []
    return [cells("\n" + row) for row in section.group(1).split("\n|-")]


def hours(text):
    """(from, to) in hours, or None when not there that day."""
    if text.strip().lower() == "all day":
        return [0, 24]
    found = re.findall(r"(\d{1,2})(?::\d\d)?\s*([AP])\.?M", text, re.I)
    if len(found) < 2:
        return None
    start, end = (int(hour) % 12 + (12 if half.upper() == "P" else 0) for hour, half in found[:2])
    return [start, end if end > start else end + 24]


IRREGULAR = {"Foxes": "Fox", "Geese": "Goose", "Pegasi": "Pegasus"}


def windows(texts):
    """A week of cells as a week of lists of [from, to]."""
    return [[found] if (found := hours(text)) else [] for text in texts]


def read(source):
    species, own = [], {}  # own: the colours that eat something of their own
    for row in rows(source, "Critter Types"):
        if len(row) >= 6:
            name, favourite, liked, place, method = (words(row[i]) for i in range(1, 6))
            if name == "Emerald Sunbird":  # each colour of sunbird has its own favourite
                name, own["Emerald Sunbird"] = "Sunbirds", favourite
                favourite = "Depends on the colour"
            species.append({"name": name, "favourite": favourite, "liked": liked, "place": place,
                            "method": method, "colours": []})
        elif len(row) >= 2 and "Sunbird" in row[0]:
            own[words(row[0])] = words(row[1])
    last = None
    for row in rows(source, "Critter Schedules"):
        if len(row) == 7 and last:  # a second time of day for the colour above
            last["days"] = [one + two for one, two in zip(last["days"], windows(row))]
        if len(row) < 10:
            continue
        colour, last = words(row[1]), None
        owner = next((one for one in species
                      if colour.endswith(IRREGULAR.get(one["name"], one["name"].removesuffix("s")))), None)
        if owner:
            last = {"name": colour, "place": words(row[2]), "favourite": own.get(colour, ""),
                    "days": windows(row[3:10])}
            owner["colours"].append(last)
    return [one for one in species if one["colours"]]


def clock(hour):
    hour %= 24
    return f"{hour % 12 or 12} {'AM' if hour < 12 else 'PM'}"


def about(species, day, hour):
    """day counts from Sunday as 0. Each colour is here, coming later, or away today."""
    shown = []
    for one in species:
        colours = []
        for colour in one["colours"]:
            # Yesterday's window may run past midnight.
            now = [[start - 24, end - 24] for start, end in colour["days"][(day - 1) % 7] if end > 24]
            now += colour["days"][day]
            here = next((end for start, end in now if start <= hour < end), None)
            later = min((start for start, _ in now if start > hour), default=None)
            if here is not None:
                state, note = "here", "all day" if [0, 24] in now else f"until {clock(here)}"
            elif later is not None:
                state, note = "later", f"from {clock(later)}"
            else:
                state, note = "away", ""
            colours.append({"name": colour["name"], "state": state, "note": note,
                            "favourite": colour["favourite"]})
        shown.append(one | {"colours": colours, "here": sum(c["state"] == "here" for c in colours)})
    return shown
