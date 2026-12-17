"""Local private-store provisioning, including reuse of verified Beta 11 files."""
import json
import os
from pathlib import Path
import re
import shutil
from transfer import fetch,valid


def manifest(base,name):
    family,tag=name.split(":")
    if family!="qwen3" or tag not in {"1.7b","4b-instruct"}:
        raise ValueError("Model")
    src=base/"catalog"/(tag+".json")
    data=json.loads(src.read_bytes())
    parts=[]
    for layer in [data["config"],*data["layers"]]:
        digest=layer["digest"].removeprefix("sha256:")
        if not re.fullmatch("[a-f0-9]{64}",digest) or not 0<layer["size"]<5_000_000_000:
            raise ValueError("Model metadata")
        parts.append((layer["size"],digest))
    return src,parts


def location(store,name):
    family,tag=name.split(":")
    return store/"manifests"/"registry.ollama.ai"/"library"/family/tag


def provision(base,store,name,report,stop,offline=False):
    src,parts=manifest(base,name)
    total=sum(size for size,_ in parts)
    blobs=store/"blobs"
    blobs.mkdir(parents=True,exist_ok=True)
    old=Path(os.getenv("OLLAMA_MODELS") or Path.home()/".ollama/models")
    done=0
    for size,digest in parts:
        if stop.is_set():
            raise InterruptedError()
        filename="sha256-"+digest
        path=blobs/filename
        def update(n,_,rate,eta):
            all_bytes=done+n
            free=shutil.disk_usage(blobs).free
            remaining=round((total-all_bytes)/rate) if rate else -1
            report(f"bytes:{all_bytes}:{total}:{int(rate)}:{remaining}:{free}",int(100*all_bytes/total))
        if not valid(path,size,digest):
            for source in (base/"offline"/"blobs"/filename,old/"blobs"/filename):
                if valid(source,size,digest):
                    copy=path.with_suffix(".copy")
                    shutil.copyfile(source,copy)
                    if not valid(copy,size,digest):
                        raise ValueError("Copy verification")
                    copy.replace(path)
                    break
            else:
                if offline:
                    raise FileNotFoundError("Offline weights")
                fetch("https://registry.ollama.ai/v2/library/qwen3/blobs/sha256:"+digest,
                      path,size,digest,stop,update)
        update(size,size,0,None)
        done+=size
    target=location(store,name)
    target.parent.mkdir(parents=True,exist_ok=True)
    temp=target.with_name(target.name+".tmp")
    temp.write_bytes(src.read_bytes())
    temp.replace(target)
