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


class Settings:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS profiles(game TEXT PRIMARY KEY, data TEXT)")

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
