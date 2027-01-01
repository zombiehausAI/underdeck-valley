"""The checklist she ticks herself. A tick belongs to one game day, so nothing has to be cleared:
critters and chests start again at midnight, villagers at five in the morning."""

import json
from datetime import datetime, timedelta

RESET_HOUR = {"fed": 0, "chest": 0, "talk": 5, "gift": 5}
CHESTS = ["Blue chests", "Green chests"]


def period(kind, now):
    return (now - timedelta(hours=RESET_HOUR[kind])).date().isoformat()


def until(hour, now):
    then = now.replace(hour=hour, minute=0, second=0, microsecond=0)
    if then <= now:
        then += timedelta(days=1)
    minutes = int((then - now).total_seconds() // 60)
    return f"{minutes // 60} h {minutes % 60:02d} min" if minutes >= 60 else f"{minutes} min"


class Checklist:
    def __init__(self, path, clock=datetime.now):
        self.path, self.clock = path, clock
        try:
            kept = json.loads(path.read_text())
        except (OSError, ValueError):
            kept = {}
        self.villagers = list(kept.get("villagers", []))  # the ones in her valley
        self.ticks = dict(kept.get("ticks", {}))

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fresh = self.path.with_suffix(".new")
        fresh.write_text(json.dumps({"villagers": self.villagers, "ticks": self.ticks}))
        fresh.replace(self.path)

    def done(self, key):
        return self.ticks.get(key) == period(key.split(":")[0], self.clock())

    def tick(self, key):
        """key is kind:name. Ticking again takes it back."""
        if key.split(":")[0] not in RESET_HOUR:
            return
        if self.done(key):
            del self.ticks[key]
        else:
            self.ticks[key] = period(key.split(":")[0], self.clock())
        self.save()

    def villager(self, name):
        """Adds her to the list, or takes her off it."""
        self.villagers.remove(name) if name in self.villagers else self.villagers.append(name)
        self.villagers.sort()
        self.save()

    def shown(self):
        now = self.clock()
        return {"villagers": [{"name": name, "talk": self.done(f"talk:{name}"), "gift": self.done(f"gift:{name}")}
                              for name in self.villagers],
                "chests": [{"name": name, "done": self.done(f"chest:{name}")} for name in CHESTS],
                "midnight": until(0, now), "morning": until(5, now)}
