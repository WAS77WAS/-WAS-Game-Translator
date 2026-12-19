"""Run only our own loopback engine. Development retains the existing API."""
import atexit
import http.client
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import threading
import time


class Runtime:
    def __init__(self,base=None):
        self.base = Path(base or Path(sys.executable).parent)
        self.private = base is not None or getattr(sys,"frozen",False)
        self.exe = self.base/"engine"/"ollama.exe"
        self.models = Path(os.getenv("LOCALAPPDATA",Path.home()))/"WAS-Game-Translator"/"models"
        self.port = 11434 if not self.private else 0
        self.process = None
        self.lock = threading.RLock()
        self.starts = 0
        self.failures=[]

    def alive(self):
        return self.process is not None and self.process.poll() is None

    def start(self,log=None):
        if not self.private:
            return self.port
        with self.lock:
            if self.alive():
                return self.port
            now=time.monotonic()
            if self.process is not None:
                self.failures=[stamp for stamp in self.failures if now-stamp<30]
                if len(self.failures)>=3:
                    raise ConnectionError("Engine cooldown")
                self.failures.append(now)
            if not self.exe.is_file():
                raise FileNotFoundError("Missing packaged engine")
            self.models.mkdir(parents=True,exist_ok=True)
            with socket.socket() as s:
                s.bind(("127.0.0.1",0))
                self.port = s.getsockname()[1]
            env = {k:v for k,v in os.environ.items() if not k.startswith("OLLAMA_")}
            env.update(OLLAMA_HOST=f"127.0.0.1:{self.port}",OLLAMA_MODELS=str(self.models),
                       OLLAMA_NO_CLOUD="1",OLLAMA_KEEP_ALIVE="2m",OLLAMA_NUM_PARALLEL="1",
                       OLLAMA_MAX_LOADED_MODELS="1",OLLAMA_MAX_QUEUE="2",
                       OLLAMA_CONTEXT_LENGTH="2048",OLLAMA_NOPRUNE="1")
            self.process = subprocess.Popen([str(self.exe),"serve"],cwd=self.exe.parent,env=env,
                creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0),
                stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            self.starts += 1
            for _ in range(120):
                if not self.alive():
                    break
                conn=http.client.HTTPConnection("127.0.0.1",self.port,timeout=.4)
                try:
                    conn.request("GET","/api/version")
                    response=conn.getresponse()
                    if response.status==200 and json.load(response).get("version") and self.alive():
                        if log:
                            log.event("model","private_engine_started",starts=self.starts)
                        return self.port
                except (OSError,ValueError,http.client.HTTPException):
                    pass
                finally:
                    conn.close()
                time.sleep(.1)
            self.stop()
            raise RuntimeError("Engine startup failed")

    def stop(self):
        with self.lock:
            if self.alive():
                if os.name=="nt":
                    subprocess.run([str(Path(os.environ["SystemRoot"])/"System32/taskkill.exe"),
                                    "/T","/F","/PID",str(self.process.pid)],
                                   creationflags=subprocess.CREATE_NO_WINDOW,
                                   capture_output=True,check=False)
                if self.alive():
                    self.process.terminate()
                try:
                    self.process.wait(4)
                except subprocess.TimeoutExpired:
                    self.process.kill()
            self.process=None
            if self.private:
                self.port=0


runtime=Runtime()
atexit.register(runtime.stop)
