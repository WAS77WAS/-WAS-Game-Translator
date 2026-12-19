"""Report raw model quality separately from application acceptance checks."""
import re
from time import perf_counter
from profiles import COMMON, PROFILES
from translation import Translator, local_chat

source = "The window is broken."
raw = local_chat({"model":"qwen3:1.7b","stream":False,"think":False,
                  "options":{"temperature":0,"num_gpu":0,"num_ctx":2048,"num_predict":48},
                  "messages":[{"role":"user","content":"Translate into Arabic only: "+source}]})
print("Raw model sample:", raw, flush=True)
if "كسر" not in raw and "مكسور" not in raw and "محطم" not in raw:
    print("::warning::Raw model may have missed the broken window. Reviewed translation enabled.")

model = Translator(COMMON, cpu=True)
for source, required in [
        (source, ("النافذة","مكسورة")),
        ("Can you open it?", ("فتحها",)),
        ("Ellie, I was worried about you!", ("إيلي","قلق"))]:
    start = perf_counter()
    result = model.translate(source)
    print(source, "=>", result, round(perf_counter()-start, 2), flush=True)
    normalized = re.sub("[ً-ْ]", "", result)
    assert all(term in normalized for term in required), result
    assert model.translate(source) == result


for profile in PROFILES.values():
    app = Translator(profile["dictionary"],cpu=True,hints=profile["context"])
    assert app.translate("Ellie, I was worried about you!") == "إيلي، ساورني القلق عليك!"
    assert app.translate("Joel, I wasn't worried about her.") == "جويل، لم يساورني القلق عليها."
