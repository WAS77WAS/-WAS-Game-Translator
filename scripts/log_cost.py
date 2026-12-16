"""Compare application CPU and wall time with and without logging at 5 Hz."""
from pathlib import Path
import statistics
import tempfile
import time
from live_log import Journal
from translation import Translator


def trial(folder,logging):
    t = Translator({},False)
    start = time.perf_counter()
    cpu = time.process_time()
    if logging:
        t.journal = Journal(folder,"Part I","Detailed",True)
    timings = []
    for i in range(50):
        before = time.perf_counter()
        text = ["We couldn't hear her.","I was scared for you."][i%2]
        if logging:
            t.journal.event("ocr","read",lines=[text],area=[0,.5,1,1])
        assert t.translate(text)
        if logging:
            t.journal.event("overlay","paint",rectangles=[[0,0,200,25]])
        timings.append(1000*(time.perf_counter()-before))
        time.sleep(max(0,start+(i+1)/5-time.perf_counter()))
    if logging:
        t.journal.finish()
        assert not t.journal.drops and not t.journal.failed
    print("COST",logging,"process_ms",round((time.process_time()-cpu)*1000,2),
          "median_ms",round(statistics.median(timings),3),"p95_ms",round(sorted(timings)[47],3),flush=True)


if __name__=="__main__":
    with tempfile.TemporaryDirectory() as folder:
        trial(Path(folder),False)
        trial(Path(folder),True)
