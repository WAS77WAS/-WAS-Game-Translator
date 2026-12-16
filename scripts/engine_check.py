"""One-time opt-in download integration test on an ephemeral Windows runner."""
from pathlib import Path
import os
import sys
import threading
import subprocess
import tempfile
from unittest.mock import patch
from bootstrap import fetch_installer, setup, tags, updates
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
    exe = fetch_installer(Path(folder),report,stop)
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
    print("Update query", updates())
