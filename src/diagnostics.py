"""Bounded session statistics. No OCR text, frames, paths or window titles."""
from collections import defaultdict, deque
import ctypes as ct
import json
import http.client
from private_engine import runtime
import os
from pathlib import Path
import statistics
import subprocess
from threading import Event, Thread
import time
from version import VERSION
from model_manager import MODELS


def memory_mb():
    class Counters(ct.Structure):
        _fields_ = [("cb",ct.c_uint32),("faults",ct.c_uint32),
                    ("peak",ct.c_size_t),("current",ct.c_size_t),
                    ("rest",ct.c_size_t*6)]
    value = Counters()
    value.cb = ct.sizeof(value)
    if ct.windll.psapi.GetProcessMemoryInfo(ct.c_void_p(-1),ct.byref(value),value.cb):
        return round(value.current/1048576,1)


def video():
    exe = Path(os.getenv("SystemRoot","C:/Windows"))/"System32/nvidia-smi.exe"
    if not exe.is_file():
        return {}
    try:
        output = subprocess.check_output([str(exe),
            "--query-gpu=utilization.gpu,memory.used,memory.free,memory.total",
            "--format=csv,noheader,nounits"],creationflags=subprocess.CREATE_NO_WINDOW,
            text=True,timeout=3)
        values = [float(x) for x in output.splitlines()[0].split(",")]
        return dict(zip(["system_gpu_percent","system_vram_used_MiB",
                         "system_vram_free_MiB","system_vram_total_MiB"],values))
    except (OSError,subprocess.SubprocessError,ValueError,IndexError):
        return {}


def residency(name):
    """Sample only the selected model. Absence of evidence is not CPU use."""
    if runtime.private and not runtime.alive():
        return {}
    conn = http.client.HTTPConnection("127.0.0.1",runtime.port if runtime.private else 11434,timeout=.45)
    try:
        conn.request("GET","/api/ps")
        response = conn.getresponse()
        if response.status==200:
            for row in json.loads(response.read(262144)).get("models",[]):
                if row.get("name")==name or row.get("model")==name:
                    return {key+"_MiB":row[field]/1048576
                            for field,key in (("size","model_size"),("size_vram","model_vram"))
                            if type(row.get(field)) is int and row[field]>=0}
    except (OSError,http.client.HTTPException,ValueError,AttributeError,TypeError):
        pass
    finally:
        conn.close()
    return {}


def summarize(values):
    ordered = sorted(values)
    return {"samples":len(values),"median":round(statistics.median(values),2),
            "p95":round(ordered[int((len(ordered)-1)*.95)],2),
            "peak":round(ordered[-1],2)}


class Metrics:
    def __init__(self, game, config):
        l,t,r,b = config["screen"]
        self.header = dict(version=VERSION,profile=game,resolution=[r-l,b-t],
            mode="screen" if config["full"] else "subtitles",scan_limit_hz=config["hz"],
            requested_model=config.get("model_name",MODELS[config["cpu"]][0]) if config["model"] else None,
            device_request="cpu" if config["cpu"] else "auto",model_enabled=config["model"])
        self.series = defaultdict(lambda:deque(maxlen=1800))
        self.dropped = 0
        self.frames = 0
        self.ocr_calls = 0
        self.memory_guard=config.get("memory_guard")
        self.reading = config.get("reading")
        self.log = config.get('journal')
        self.started = time.monotonic()
        self.stop = Event()
        self.thread = Thread(target=self.sample,daemon=True)

    def observe(self,key,start):
        if key=="ocr":
            self.ocr_calls += 1
        if key=="capture":
            self.frames += 1
            if self.log:
                self.log.last_frame = time.monotonic()
        self.series[key+"_ms"].append((time.monotonic()-start)*1000)

    def timed_chat(self, chat):
        def measure(payload):
            started = time.monotonic()
            try:
                return chat(payload)
            finally:
                if not self.stop.is_set():
                    self.observe("model_request",started)
        return measure

    def sample(self):
        previous = time.monotonic()
        cpu = time.process_time()
        while not self.stop.is_set():
            now,used = time.monotonic(),time.process_time()
            if now-previous>=1:
                self.series["app_cpu_percent"].append(
                    100*(used-cpu)/(now-previous)/(os.cpu_count() or 1))
            previous,cpu = now,used
            sample={}
            if os.name=="nt":
                ram = memory_mb()
                if ram is not None:
                    self.series["app_ram_MiB"].append(ram)
                sample.update(video())
                for key,value in sample.items():
                    self.series[key].append(value)
            if self.header["requested_model"]:
                for key,value in residency(self.header["requested_model"]).items():
                    sample[key]=value
                    self.series[key].append(value)
                if self.memory_guard:
                    prior=self.memory_guard.cpu
                    self.memory_guard.observe(sample)
                    if self.log and self.memory_guard.cpu!=prior:
                        self.log.event("model","allocation_change",request="cpu" if self.memory_guard.cpu else "auto",**sample)
                if self.reading:
                    self.reading(self.header["requested_model"],sample)
            if self.log:
                values = {k:v[-1] for k,v in list(self.series.items()) if v}
                high = values.get("system_gpu_percent",0)>=98 or values.get("system_vram_free_MiB",9999)<512
                self.log.event("performance","high_load" if high else "sample",
                               "WARNING" if high else "INFO",captures=self.frames,**values)
                now = time.monotonic()
                for marker,label in [(self.log.await_paint,"no_paint"),(self.log.last_frame,"capture_or_ocr_stall")]:
                    if marker is not None and now-marker>5:
                        self.log.event("app",label,"WARNING",elapsed_s=round(now-marker,1))
            self.stop.wait(3)

    def finish(self):
        self.stop.set()
        elapsed = max(.001,time.monotonic()-self.started)
        if self.thread.is_alive():
            self.thread.join(4)
        return dict(self.header, duration_s=round(elapsed,2),captures=self.frames,
                    ocr_calls=self.ocr_calls,skipped_unchanged=max(0,self.frames-self.ocr_calls),
                    capture_hz=round(self.frames/elapsed,2),stale_results=self.dropped,
                    metrics={k:summarize(v) for k,v in self.series.items() if v})


def export(report,path,before,after):
    fps = None
    if before and after:
        fps = {"source":"manual","baseline":before,"active":after,
               "change_percent":round((after-before)*100/before,2)}
    Path(path).write_text(json.dumps(dict(report,game_fps=fps),indent=2),encoding="utf8")
