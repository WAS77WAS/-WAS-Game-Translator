"""CI smoke: interrupt transfer, reuse it, cold inference, crash recovery and repair."""
import json
import os
from pathlib import Path
import sys
import threading
from private_engine import Runtime
import private_engine

root=Path(sys.argv[1]).resolve()
runtime=private_engine.runtime=Runtime(root)
runtime.models=root/"offline"
from weights import provision
from translation import Translator

stop=threading.Event()
name="qwen3:1.7b"


def interrupt(label,pct):
    if pct>=2:
        stop.set()


def report(label,pct):
    if pct in (10,50,100):
        print(label,pct)


try:
    provision(root,runtime.models,name,interrupt,stop)
    raise AssertionError("Interruption not observed")
except InterruptedError:
    assert next((runtime.models/"blobs").glob("*.part")).stat().st_size>0
    stop.clear()
provision(root,runtime.models,name,report,stop)
provision(root,runtime.models,name,report,stop,offline=True)
for i in range(2):
    result=Translator({},cpu=True).translate("I am glad you are here.")
    print("PRIVATE",runtime.starts,result)
    assert result
    assert "أن أنت هنا" not in result
    if not i:
        runtime.process.kill()
        runtime.process.wait()
assert runtime.starts==2
runtime.stop()
assert not runtime.alive()
