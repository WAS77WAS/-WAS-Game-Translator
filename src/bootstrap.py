"""Opt-in setup. Runtime translation requires only loopback HTTP."""
import hashlib
import time
import http.client
from private_engine import runtime
import json
import os
from pathlib import Path
import re
import subprocess
import urllib.request
from update_manager import check
from model_manager import MODELS, CATALOG
from performance import prefer_cpu

REPO = "WAS77WAS/WAS-Game-Translator"


def github(path):
    request = urllib.request.Request("https://api.github.com/repos/"+path,
                                     headers={"User-Agent":"WAS-Game-Translator"})
    with urllib.request.urlopen(request, timeout=25) as response:
        return json.load(response)


def updates():
    return check(github, REPO)


def adapter():
    exe = Path(os.environ.get("SystemRoot", "C:/Windows"))/"System32/nvidia-smi.exe"
    try:
        output = subprocess.check_output([str(exe),"--query-gpu=name,memory.total,memory.free",
                                          "--format=csv,noheader,nounits"],
                                         timeout=4, text=True, creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        name,total,free = output.splitlines()[0].split(", ")
        return name,int(total),int(free)
    except (OSError, ValueError, IndexError, subprocess.SubprocessError):
        return "CPU",0,0


def gpu():
    name,total,free = adapter()
    return name,prefer_cpu(total,free)


def tags():
    if runtime.private:
        runtime.start()
    conn = http.client.HTTPConnection("127.0.0.1",runtime.port if runtime.private else 11434,timeout=3)
    try:
        conn.request("GET","/api/tags")
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError("Ollama HTTP "+str(response.status))
        return {item["name"] for item in json.load(response)["models"]}
    except (ConnectionError, TimeoutError):
        return None
    finally:
        conn.close()


def fetch_installer(folder, report, stop):
    release = github("ollama/ollama/releases/latest")
    asset = next(a for a in release["assets"] if a["name"] == "OllamaSetup.exe")
    url = asset["browser_download_url"]
    if not url.startswith("https://github.com/ollama/ollama/releases/download/"):
        raise ValueError("Unexpected installer URL")
    digest = (asset.get("digest") or "").removeprefix("sha256:")
    if not re.fullmatch("[0-9a-f]{64}", digest):
        raise ValueError("Missing installer checksum")
    part = folder/(digest+".part")
    size = asset["size"]
    start = part.stat().st_size if part.exists() else 0
    if start != size:
        req = urllib.request.Request(url, headers={"Range":f"bytes={start}-"})
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status == 200:
                start = 0
            elif not response.headers.get("Content-Range","").startswith(f"bytes {start}-"):
                raise ValueError("Invalid resume offset")
            with part.open("ab" if start else "wb") as out:
                while block := response.read(1024*1024):
                    if stop.is_set():
                        raise InterruptedError()
                    out.write(block)
                    report("download",min(99,out.tell()*100//size))
    if part.stat().st_size != size:
        raise ConnectionError("Interrupted")
    with part.open("rb") as stream:
        actual = hashlib.file_digest(stream,"sha256").hexdigest()
    if actual != digest:
        part.unlink()
        raise ValueError("Invalid Ollama checksum")
    exe = folder/"OllamaSetup.exe"
    part.replace(exe)
    return exe


def pull(name, report, stop):
    conn = http.client.HTTPConnection("127.0.0.1",runtime.port if runtime.private else 11434,timeout=120)
    try:
        conn.request("POST","/api/pull",json.dumps({"model":name,"stream":True}),
                     {"Content-Type":"application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError("Ollama HTTP "+str(response.status))
        previous = None
        start = prev_bytes = digest = None
        for line in response:
            if stop.is_set():
                raise InterruptedError()
            info = json.loads(line)
            if "error" in info:
                raise RuntimeError(info["error"])
            if info.get("status") == "success":
                return
            total = info.get("total",0)
            if total:
                done = info.get("completed",0)
                if start is None or digest!=info.get("digest") or done<prev_bytes:
                    start,prev_bytes,digest = time.monotonic(),done,info.get("digest")
                elapsed = time.monotonic()-start
                if elapsed>=1 and done>prev_bytes:
                    report("speed",int((done-prev_bytes)/elapsed/1024))
                    start,prev_bytes = time.monotonic(),done
                percent = min(100,100*done//total)
                if previous != percent:
                    report("layer",percent)
                    previous = percent
        raise ConnectionError("Incomplete download")
    finally:
        conn.close()


def wait_for_model(name,stop):
    """The Windows tray app may restart the server after a successful pull."""
    for delay in (0,1,1,2,3,5,8,10):
        if stop.wait(delay):
            raise InterruptedError()
        try:
            if name in (tags() or set()):
                return
        except (OSError,RuntimeError,http.client.HTTPException):
            continue
    raise RuntimeError("Model unavailable")


def setup(folder, cpu, report, stop, name=None, repair=False):
    name = name or MODELS[cpu][0]
    if name not in CATALOG:
        raise ValueError("Unknown model")
    if runtime.private and name.startswith("qwen3:"):
        from weights import provision
        runtime.stop()
        provision(runtime.base,runtime.models,name,report,stop)
        wait_for_model(name,stop)
        report("ready",100)
        return
    installed = tags()
    if installed is None and runtime.private:
        raise RuntimeError("Private engine unavailable")
    if installed is None:
        path = Path(os.environ["LOCALAPPDATA"])/"Programs/Ollama/ollama.exe"
        if not path.is_file():
            exe = fetch_installer(folder,report,stop)
            if stop.is_set():
                raise InterruptedError()
            report("install",-1)
            # Keep the publisher's wizard visible to the user.
            subprocess.run([str(exe)],check=True)
        # Give the official desktop process time to bind its loopback port.
        for _ in range(5):
            if tags() is not None:
                break
            if stop.wait(1):
                raise InterruptedError()
        if tags() is None and path.is_file():
            subprocess.Popen([str(path),"serve"],creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        for _ in range(30):
            if stop.wait(1):
                raise InterruptedError()
            installed = tags()
            if installed is not None:
                break
        if installed is None:
            raise RuntimeError("Ollama")
    if repair or name not in installed:
        for delay in (1,3,8,None):
            try:
                pull(name,report,stop)
                break
            except (OSError,http.client.HTTPException,RuntimeError):
                if delay is None or stop.wait(delay):
                    raise
    wait_for_model(name,stop)
    report("ready",100)


def remove_model(name):
    if name not in CATALOG:
        raise ValueError("Unknown model")
    conn = http.client.HTTPConnection("127.0.0.1",runtime.port if runtime.private else 11434,timeout=30)
    try:
        conn.request("DELETE","/api/delete",json.dumps({"model":name}),
                     {"Content-Type":"application/json"})
        if conn.getresponse().status!=200:
            raise RuntimeError("Remove failed")
    finally:
        conn.close()


def prepare(folder,name,report,stop,action="download"):
    from translation import Translator
    if name not in CATALOG:
        raise ValueError("Unknown model")
    cpu = name==MODELS[True][0]
    if action in ("download","repair"):
        setup(folder,cpu,lambda phase,n: report(phase,n) if phase!="ready" else None,
              stop,name,action=="repair")
    elif name not in (tags() or set()):
        raise RuntimeError("Model not installed")
    if stop.is_set():
        raise InterruptedError()
    report("testing",-1)
    translator = Translator({},cpu=cpu)
    translator.model_name = name
    result = translator.translate("I am glad you are here.")
    if stop.is_set():
        raise InterruptedError()
    if not result:
        raise RuntimeError("No valid Arabic response")
    if runtime.private and runtime.alive():
        from hardware import engine_gpu
        from diagnostics import residency
        vram=residency(name).get("model_vram_MiB")
        activity=engine_gpu(runtime.process.pid) if not cpu else None
        report("compute:"+str(activity),int(vram) if vram is not None else -1)
    report("tested",100)
    return result
