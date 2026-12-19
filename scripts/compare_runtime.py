"""Run the same local GGUF with two uninstalled Windows engines on an isolated CI runner."""
import hashlib
import json
import os
import pathlib
import shutil
import statistics
import subprocess
import sys
import time
import urllib.request
import zipfile

import psutil

root = pathlib.Path("runtime-comparison").resolve()
root.mkdir(exist_ok=True)
env = {**os.environ,"OLLAMA_MODELS":str(root/"models"),"OLLAMA_HOST":"127.0.0.1:11438",
       "OLLAMA_NO_CLOUD":"1","OLLAMA_NUM_PARALLEL":"1","CUDA_VISIBLE_DEVICES":"-1"}
lines = ["Nobody said it would be easy.","I was afraid you'd change your mind.",
         "Don't let them see us.","I should have stayed with you.",
         "So much for our brilliant plan.","I haven't seen him since yesterday.",
         "We need to find another way in.","I'm sorry I put you through that."]


def release(repo,pattern,folder):
    data = json.loads(subprocess.check_output(["gh","api","repos/"+repo+"/releases/latest"]))
    print("Release",repo,data["tag_name"],[x["name"] for x in data["assets"]][:20])
    if not any(pattern in x["name"] for x in data["assets"]):
        data=json.loads(subprocess.check_output(["gh","api","repos/"+repo+"/releases/tags/b13404"]))
        print("Pinned",data["tag_name"])
    for item in data["assets"]:
        name = item["name"]
        if "windows-amd64" in name or ("win-" in name and ("cuda" in name or "cpu-x64" in name)):
            print("Asset",name,item["size"],item.get("digest"))
    item = next(x for x in data["assets"] if pattern in x["name"] and x["name"].endswith(".zip"))
    dest = root/item["name"]
    subprocess.run(["curl.exe","-fsSL","--retry","4",item["browser_download_url"],"-o",str(dest)],check=True)
    with dest.open("rb") as f:
        assert "sha256:"+hashlib.file_digest(f,"sha256").hexdigest()==item["digest"]
    with zipfile.ZipFile(dest) as z:
        for info in z.infolist():
            if info.file_size>10000000 or "license" in info.filename.lower():
                print("FILE",info.filename,info.file_size,info.compress_size)
        z.extractall(folder)


def call(url,data=None):
    with urllib.request.urlopen(url,None if data is None else json.dumps(data).encode(),timeout=180) as f:
        return json.load(f)


def bench(command,port,health,ollama):
    base = "http://127.0.0.1:"+str(port)
    with (root/str(port)).open("w") as logs:
        p = subprocess.Popen(command,env=env,stdout=logs,stderr=logs)
        try:
            for _ in range(160):
                if p.poll() is not None:
                    print((root/str(port)).read_text(errors="replace")[-1500:])
                    raise RuntimeError("Startup")
                try:
                    call(base+health)
                    break
                except OSError:
                    time.sleep(.5)
            if ollama:
                print(call(base+"/api/pull",dict(model="qwen3:1.7b",stream=False)))
                manifest = next((root/"models"/"manifests").rglob("1.7b"))
                print("MANIFEST",manifest.read_text())
            times = []
            peaks = []
            for line in lines:
                prompt = "<|im_start|>system\nTranslate English to natural Arabic only. Preserve emotion.<|im_end|>\n<|im_start|>user\n"+line+"<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"
                start = time.perf_counter()
                if ollama:
                    r = call(base+"/api/generate",dict(model="qwen3:1.7b",raw=True,stream=False,
                        prompt=prompt,options=dict(num_thread=4,num_gpu=0,num_ctx=2048,num_predict=80,temperature=0)))["response"]
                else:
                    r = call(base+"/completion",dict(prompt=prompt,temperature=0,n_predict=80,stream=False))["content"]
                times.append(round(time.perf_counter()-start,3))
                proc = psutil.Process(p.pid)
                peaks.append(sum(x.memory_info().rss for x in [proc]+proc.children(recursive=True))//1048576)
                print("RESULT",port,times[-1],peaks[-1],r.replace("\n"," ")[:200])
            print("TOTAL",port,statistics.median(times[1:]),max(peaks))
        finally:
            subprocess.run(["taskkill","/T","/F","/PID",str(p.pid)],check=False)


if __name__=="__main__":
    assert os.environ.get("GITHUB_ACTIONS")=="true"
    release("ollama/ollama","ollama-windows-amd64.zip",root/"ollama")
    bench([str(next((root/"ollama").rglob("ollama.exe"))),"serve"],11438,"/api/tags",True)
    release("ggml-org/llama.cpp","win-cpu-x64",root/"llama")
    blob = max((root/"models"/"blobs").glob("*"),key=lambda x:x.stat().st_size)
    bench([str(next((root/"llama").rglob("llama-server.exe"))),"-m",str(blob),
           "--port","11439","-ngl","0","-t","4","-c","2048","-np","1"],11439,"/health",False)
