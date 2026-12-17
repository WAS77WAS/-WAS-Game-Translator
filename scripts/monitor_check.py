"""Synthetic end-to-end diagnostic stress. No capture or model calls."""
import json
from pathlib import Path
import statistics
import tempfile
import time
import tracemalloc
import zipfile
from live_log import Journal,collect
from quality import signals
from translation import Translator

CASES=[
    ("Don't move.","تحرك.",True),
    ("She waited outside.","هو انتظر في الخارج.",True),
    ("No one followed them.","تبعهم أحد.",True),
    ("I will stay.","بقيت.",True),
    ("Take 7 arrows.","خذ ٤ سهام.",True),
    ("The bridge collapsed.","انهار الجسر الآن بسبب القنبلة التي ألقاها أحدهم في وقت متأخر من الليل.",True),
    ("We made it.","أنا وصلت.",True),
    ("It was freezing.","كان الطقس حارًا.",True),
    ("Please hide.","اختبئ please.",True),
    ("The door is shut.","الباب مفتوح.",True),
    ("I never agreed.","لم أوافق قط.",False),
    ("We will wait.","سننتظر.",False),
    ("She'll be fine.","ستكون بخير.",False),
    ("She waited outside.","انتظرت في الخارج.",False),
    ("Bring 2 bottles.","أحضر زجاجتين.",False),
    ("Stay here.","ابق هنا.",False),
    ("No one knew.","لم يعلم أحد.",False),
    ("Hold F.","اضغط مطولاً على F.",False),
    ("I'm scared.","أنا خائف.",False),
    ("I will be there tomorrow.","غدًا أكون هناك.",False)]


def assess():
    counts=dict(tp=0,tn=0,fp=0,fn=0)
    for source,arabic,bad in CASES:
        result=bool(signals(source,arabic))
        counts[("t" if bad==result else "f")+("p" if result else "n")]+=1
    return counts


def run(root,mode,total=5000):
    log=Journal(root,"Part I",mode,True) if mode else None
    t=Translator({},False)
    t.journal=log
    elapsed=[]
    tracemalloc.start()
    for i in range(total):
        start=time.perf_counter_ns()
        assert t.translate(("Continue","Settings","Quit to desktop","New game")[i%4])
        elapsed.append((time.perf_counter_ns()-start)/1000)
        if log and i%50==49:
            while log.q.qsize()>150 and not log.failed:
                time.sleep(.002)
    if log:
        log.finish()
    peak=tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    print(mode, "median_us",statistics.median(elapsed),"p95_us",sorted(elapsed)[int(.95*total)-1],"peak_python_bytes",peak)
    if log:
        assert not log.failed and not log.drops
        with zipfile.ZipFile(collect(log.path)) as z:
            report=json.loads(z.read("session-summary.json"))
            assert report["quality"]["attempts"]==total
            assert z.testzip() is None
            print("attempts",total,"dropped",log.drops,"rotation",report["rotation"])


if __name__=="__main__":
    print(assess())
    with tempfile.TemporaryDirectory() as tmp:
        for mode in (None,"Basic","Detailed"):
            run(Path(tmp),mode)
