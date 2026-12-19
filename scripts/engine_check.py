"""One-time opt-in download integration test on an ephemeral Windows runner."""
from pathlib import Path
import os
import sys
import threading
import subprocess
import tempfile
from unittest.mock import patch
from bootstrap import fetch_installer, setup, tags, updates, pull
import urllib.request
from translation import Translator


if os.environ.get("GITHUB_ACTIONS") != "true":
    raise SystemExit("CI only")

sys.stdout.reconfigure(encoding="utf-8")
stop = threading.Event()
seen = set()


def report(label, percent):
    if percent % 10 == 0 and (label,percent) not in seen:
        print(label,percent,flush=True)
        seen.add((label,percent))


with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    def interrupt(label, percent):
        if percent >= 1:
            stop.set()
    try:
        fetch_installer(root,interrupt,stop)
        raise AssertionError("Expected interruption")
    except InterruptedError:
        stop.clear()
    saved = next(root.glob("*.part")).stat().st_size
    original = urllib.request.urlopen
    resumed = []
    def monitor(request,*args,**kwargs):
        response = original(request,*args,**kwargs)
        if request.get_header("Range") == f"bytes={saved}-":
            resumed.append(response.status)
        return response
    with patch("urllib.request.urlopen",side_effect=monitor):
        exe = fetch_installer(root,report,stop)
    assert resumed == [206], resumed
    print("Resumed official installer at",saved,flush=True)
    subprocess.run([str(exe),"/VERYSILENT","/SUPPRESSMSGBOXES","/NORESTART"],
                   timeout=420,check=True)
    setup(Path(folder),True,report,stop)
    assert "qwen3:1.7b" in tags()
    with patch("bootstrap.github",side_effect=AssertionError), patch("bootstrap.pull",side_effect=AssertionError):
        setup(Path(folder),True,report,stop)
        translator = Translator({},cpu=True)
        assert translator.translate("Where is the station?") == "أين المحطة؟"
        text = translator.translate("I am glad you are here.")
        assert text
        print("Local response",text)
    from bootstrap import prepare
    for action in ("activate","repair"):
        print(action,prepare(root,"qwen3:1.7b",report,stop,action),flush=True)
    print("Update query", updates())
