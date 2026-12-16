"""Session-only dialogue hints. Never preload events or guess a listener."""
import re
from collections import deque


class Dialogue:
    def __init__(self, hints=None):
        hints = hints or {}
        count = hints.get("history",3)
        self.sources = deque(maxlen=count)
        self.targets = deque(maxlen=count)
        self.gender = {name.casefold():gender for gender in ("male","female")
                       for name in hints.get(gender,[])}

    def clear(self):
        self.sources.clear()
        self.targets.clear()

    def remember(self, source, output):
        self.sources.append(source[:250])
        self.targets.append(output[:250])

    def parse(self, text, terms):
        label = re.fullmatch(r"(?:\[([^\]]+)\]\s*:?|([^:]{1,30}):)\s*(.+)", text)
        name = (label[1] or label[2]).strip().casefold() if label else ""
        # Preserve legacy name-only dictionaries while excluding common nouns.
        if name not in terms or (self.gender and name not in self.gender):
            name = ""
        body = label[3] if name else text
        called = body.partition(",")[0].strip().casefold() if "," in body else ""
        return terms.get(name), body, self.gender.get(name), self.gender.get(called)


def inflect(phrase, gender):
    if not gender:
        return None
    variants = {
        "i'm sorry.": ("أنا آسف.", "أنا آسفة."),
        "i'm ready.": ("أنا مستعد.", "أنا مستعدة."),
        "i'm terrified.": ("أنا مذعور.", "أنا مذعورة."),
        "i'm so tired.": ("أنا منهك.", "أنا منهكة."),
        "i'm worried.": ("أنا قلق.", "أنا قلقة."),
        "i'm not sure.": ("لست متأكدًا.", "لست متأكدة."),
        "i'm scared.": ("أنا خائف.", "أنا خائفة."),
        "i was wrong.": ("كنت مخطئًا.", "كنت مخطئة."),
        "i'm not okay.": ("لست بخير.", "لست بخير."),
    }
    pair = variants.get(phrase)
    return pair[gender=="female"] if pair else None


IDIOMS = {
    "yeah, right.": "أجل، طبعًا!",
    "you've gotta be kidding me.": "لا أصدّق! أتمزح معي؟",
    "give me a break.": "دعني وشأني.",
    "i can't take this anymore.": "لم أعد أحتمل.",
    "leave me alone!": "اتركني وشأني!",
    "i miss you.": "أشتاق إليك.",
    "i'm gonna be okay.": "سأكون بخير.",
    "we've gotta go!": "علينا الرحيل الآن!",
    "what the hell?": "ما هذا بحق الجحيم؟",
    "no way!": "مستحيل!",
    "that was close!": "نجونا بأعجوبة!",
    "i've got your back.": "أنا أحمي ظهرك.",
    "we made it.": "نجحنا.",
}
