"""Meaning review. Log whole translations with case IDs, never score by words."""
import json
import statistics
import sys
import time
from profiles import PROFILES
from translation import Translator, local_chat
from prompt_style import subtitle_messages

CASES = [
    ("Ellie: I thought I'd lost you.",),
    ("Joel: I wasn't mad at you.",),
    ("Dina: I'm more tired than angry.",),
    ("Abby: I'm glad you're safe.",),
    ("Ellie, don't let go!",),
    ("Joel, you don't have to pretend.",),
    ("Right, because that worked so well last time.",),
    ("Just my luck. It's raining again.",),
    ("I wish I'd said goodbye.",),
    ("I can't believe you came back for me.",),
    ("If I stop talking, I'll start crying.",),
    ("Don't tell me to calm down!",),
    ("I'm not leaving without her.",),
    ("You nearly gave me a heart attack!",),
    ("We can't go back yet.",),
    ("You were supposed to wait outside.",),
    ("I left it by the stairs.", "Where's the bag?", "أين الحقيبة؟"),
    ("I left it by the stairs.", "Where's the key?", "أين المفتاح؟"),
    ("Neither did I.", "I didn't hear anything.", "لم أسمع شيئًا."),
    ("Not anymore.", "Are you afraid of the dark?", "هل تخاف الظلام؟"),
    ("Keep the lights off until I get back.",),
    ("Take the second door on your left.",),
    ("Only 3 batteries remain.",),
    ("The spare blankets are upstairs, next to the blue box.",),
]


HOLDOUT = [
    ("Joel: I should've listened to her.",),
    ("Ellie: I didn't mean to scare you.",),
    ("Dina: I'm fine. Really.",),
    ("Abby: I hate being alone.",),
    ("Oh, great. Another locked door.",),
    ("You can stop pretending now.",),
    ("She didn't leave because she was angry. She was scared.",),
    ("I've been holding my breath this whole time.",),
    ("It won't fit.", "Try this coat.", "جرّب هذا المعطف."),
    ("It won't fit.", "Try this jacket.", "جرّب هذه السترة."),
    ("I did.", "Did you tell them the truth?", "هل أخبرتهم بالحقيقة؟"),
    ("Don't you dare.", "Maybe I should go alone.", "ربما عليّ أن أذهب وحدي."),
    ("Hold for 2 seconds to confirm.",),
    ("Restore default controls",),
    ("Return to the shelter before sunset.",),
    ("I saved you a seat by the window. Don't be late.",),
]


def review(model, style, suite="original"):
    holdout = suite=="holdout"
    calls = 0
    def chat(payload):
        nonlocal calls
        calls += 1
        payload["model"] = model
        payload["options"]["num_gpu"] = 0
        if style == "subtitle":
            payload["messages"] = subtitle_messages(json.loads(payload["messages"][-1]["content"]))
        return local_chat(payload)

    timings = []
    for i,(source,*history) in enumerate(HOLDOUT if holdout else CASES,1):
        profile = list(PROFILES.values())[int(i in (3,4) or i>(8 if holdout else 12))]
        t = Translator(profile["dictionary"],chat=chat,cpu=model.endswith("1.7b"),
                       hints=profile["context"])
        if history:
            t.dialogue.remember(*history)
        start = time.perf_counter()
        try:
            result = t.translate(source,dialogue=i<=(12 if holdout else 20))
        except Exception as error:
            result = "ERR "+type(error).__name__
        timings.append(round(time.perf_counter()-start,3))
        print("REVIEW",i,timings[-1],result.replace("\n"," / "),flush=True)
    print("REQUESTS",calls)
    print("MEDIAN",statistics.median(timings))


if __name__ == "__main__":
    review(*sys.argv[1:])
