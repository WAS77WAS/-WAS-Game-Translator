import json
import sqlite3

from pathlib import Path
from performance import MODES


def load_profiles(root):
    profiles = {}
    for path in sorted(root.glob("*/profile.json")):
        def read(stem):
            return json.loads((path.parent/(stem+".json")).read_text(encoding="utf-8"))
        profile = read("profile")
        for key in ("display","dictionary","context"):
            profile[key] = read(key)
        title = profile["title"]
        if title in profiles:
            raise ValueError("Duplicate game profile")
        profiles[title] = profile
    return profiles


PROFILES = load_profiles(Path(__file__).with_name("games"))
GAMES = {title:(tuple(p["display"]["region"]),p["dictionary"])
         for title,p in PROFILES.items()}
COMMON = {k:v for k,v in next(iter(GAMES.values()))[1].items()
          if all(data[1].get(k)==v for data in GAMES.values())}


def parse_terms(text):
    output = {}
    for line_no,line in enumerate(text.splitlines(),1):
        if not line.strip():
            continue
        key, sep, value = line.partition("=")
        key,value = key.strip(),value.strip()
        if not sep or not key or not value or key.casefold() in {s.casefold() for s in output}:
            raise ValueError(line_no)
        output[key] = value
    return output


class Settings:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS profiles(game TEXT PRIMARY KEY, data TEXT)")

        self.db.execute("CREATE TABLE IF NOT EXISTS log(id INTEGER PRIMARY KEY, game TEXT, caption TEXT)")

    def record(self,game,caption):
        with self.db:
            self.db.execute("INSERT INTO log(game,caption) VALUES (?,?)",(game,caption))
            self.db.execute("DELETE FROM log WHERE game=? AND id NOT IN "
                            "(SELECT id FROM log WHERE game=? ORDER BY id DESC LIMIT 100)",(game,game))

    def history(self,game):
        return [row[0] for row in self.db.execute(
            "SELECT caption FROM log WHERE game=? ORDER BY id DESC",(game,))]

    def clear(self,game):
        with self.db:
            self.db.execute("DELETE FROM log WHERE game=?",(game,))

    def exists(self, game):
        return self.db.execute("SELECT 1 FROM profiles WHERE game=?", (game,)).fetchone() is not None

    def load(self, game):
        data = dict(PROFILES[game]["display"], mode="Balanced", model=False, cpu=False,
                    region=None, monitor=0, subtitles=True, terms=GAMES[game][1].copy())
        row = self.db.execute("SELECT data FROM profiles WHERE game=?", (game,)).fetchone()
        if row:
            saved = json.loads(row[0])
            # Legacy profiles saved whole dictionaries. Merge new defaults once.
            if "terms" in saved:
                saved["terms"] = {**data["terms"], **saved["terms"]}
                for key in saved.get("removed",[]):
                    saved["terms"].pop(key,None)
            saved.pop("removed",None)
            data.update(saved)
        return data

    def save(self, game, settings):
        if "terms" in settings:
            settings = dict(settings,removed=sorted(GAMES[game][1].keys()-settings["terms"].keys()))
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO profiles VALUES(?,?)",
                            (game, json.dumps(settings)))
