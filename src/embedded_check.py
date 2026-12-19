"""Headless acceptance using the actual installed private runtime and model."""
import sys
import threading
from private_engine import runtime
from weights import provision
from translation import Translator


def verify_engine():
    def restrict(event,args):
        if event=="socket.connect" and args[1][0]!="127.0.0.1":
            raise PermissionError("Nonlocal connection in offline check")
    sys.addaudithook(restrict)
    provision(runtime.base,runtime.models,"qwen3:1.7b",lambda *a:None,threading.Event(),offline=True)
    try:
        for i in range(2):
            result=Translator({},cpu=True).translate("I am glad you are here.")
            if not result:
                raise ValueError("Missing Arabic")
            if not i:
                runtime.process.kill()
                runtime.process.wait()
        if runtime.starts!=2:
            raise RuntimeError("Recovery")
    finally:
        runtime.stop()
