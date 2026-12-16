"""Use synthetic inputs only. No game or user data."""
from translation import Translator
from profiles import COMMON
from time import perf_counter

model = Translator(COMMON, cpu=True)
for source in ("The window is broken.", "Can you open it?", "Ellie, I was worried about you!"):
    start = perf_counter()
    result = model.translate(source)
    print(source, "=>", result, round(perf_counter()-start, 2), flush=True)
    assert result
    assert model.translate(source) == result
