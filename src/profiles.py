import json
import sqlite3

COMMON = {"Joel":"جويل", "Ellie":"إيلي", "Tommy":"تومي", "Fireflies":"الفراشات",
          "Clicker":"النقّار", "infected":"المصابون"}
GAMES = {
    "The Last of Us Part I": ((.08,.56,.92,.97), dict(COMMON, Tess="تيس")),
    "The Last of Us Part II Remastered": ((.07,.54,.93,.98),
                                          dict(COMMON, Abby="آبي", Dina="دينا")),
}
MODES = {"Low": (2, 1100), "Balanced": (4, 1600), "Quality": (5, 2400)}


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
        data = dict(size=38, opacity=70, position=80, color="#ffffff",
                    mode="Balanced", model=False, cpu=False, region=None,
                    monitor=0, subtitles=True, terms=GAMES[game][1].copy())
        row = self.db.execute("SELECT data FROM profiles WHERE game=?", (game,)).fetchone()
        if row:
            data.update(json.loads(row[0]))
        return data

    def save(self, game, settings):
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO profiles VALUES(?,?)",
                            (game, json.dumps(settings)))
