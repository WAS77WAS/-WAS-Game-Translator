"""Synthetic, spoiler-free challenge. Word matches are not a quality score."""
import json
import statistics
import sys
import time
from urllib.request import urlopen
from translation import Translator, local_chat

cases = [
    ("Ellie, please stay with me.", ["إيلي","معي"]),
    ("I was terrified, Joel.", ["جويل","خوف|مرعوب|خائف|رعب"]),
    ("Don't open gate 7.", ["لا","7|٧"]),
    ("The key is under the stairs.", ["مفتاح","تحت"]),
    ("We missed the last train.", ["قطار"]),
    ("Oh, great. Another delay.", ["تأخير|تأخر"]),
    ("I can't lose you again.", ["لا|لن","مجد|أخرى|ثانية"]),
    ("Find the red notebook upstairs.", ["دفتر|مفكر","أحمر|حمراء"])
]


def compare(model):
    def chat(payload):
        payload["model"] = model
        payload["keep_alive"] = "10m"
        if "messages" in payload and payload["messages"]:
            if model.endswith("-instruct"):
                payload.pop("think",None)
            payload["options"]["num_predict"] = 160
        return local_chat(payload)
    terms = {"Ellie":"إيلي","Joel":"جويل"}
    chat({"stream":False,"think":False,"messages":[],
          "options":{"num_gpu":0,"num_ctx":2048}})
    times,passed = [],0
    for source,words in cases:
        engine = Translator(terms,chat=chat,cpu=True)
        start = time.perf_counter()
        try:
            result = engine.translate(source)
        except Exception as error:
            result = ""
            print("FAILED", type(error).__name__)
        times.append(round(time.perf_counter()-start,2))
        ok = all(any(w in result for w in group.split("|")) for group in words)
        passed += ok
        print("SAMPLE",source,result,times[-1],ok)
    with urlopen("http://127.0.0.1:11434/api/ps") as response:
        state = json.load(response)["models"][0]
    print("MEASURE",model,passed,len(cases),statistics.median(times),max(times),
          state["size"],state["size_vram"])
    if not passed:
        print("::warning::No passing lexical probes for",model)


if __name__ == "__main__":
    compare(sys.argv[1])
