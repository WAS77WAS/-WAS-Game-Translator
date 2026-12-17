"""Consent-driven, same-user differential repair of application files only."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import zlib
from transfer import valid


def destination(base,key):
    parts=key.split("/")
    if (any(part in ("",".","..") or ":" in part or "\\" in part for part in parts)
            or parts[0] not in ("WAS.exe","Qwen-LICENSE.txt","engine","catalog","Notices","_internal")):
        raise ValueError("App file expected")
    path=base/key
    if path.resolve()!=base.resolve()/key:
        raise ValueError("Unexpected link")
    return path


def unpack(url,info,path,open_url=urllib.request.urlopen):
    first=info["offset"]
    last=first+info["packed"]-1
    req=urllib.request.Request(url,headers={"Range":f"bytes={first}-{last}","Accept-Encoding":"identity"})
    path.parent.mkdir(parents=True,exist_ok=True)
    with open_url(req,timeout=60) as stream:
        if stream.status!=206 or not stream.getheader("Content-Range","").startswith(f"bytes {first}-{last}/"):
            raise ValueError("Server does not support byte ranges")
        decoder=zlib.decompressobj(-15)
        with path.open("wb") as out:
            while block:=stream.read(512*1024):
                out.write(decoder.decompress(block,max(1,info["size"]-out.tell()+1)))
                if out.tell()>info["size"]:
                    raise ValueError("Oversized file")
            if not decoder.eof or decoder.unused_data:
                raise ValueError("Partial ZIP entry")
    if not valid(path,info["size"],info["sha"]):
        raise ValueError("Update checksum")


def stage(base,folder,tag,report,stop):
    from bootstrap import github,REPO
    if not re.fullmatch(r"v\d+\.\d+\.\d+(?:-beta\.\d+)?",tag):
        raise ValueError("Release version")
    release=github(REPO+"/releases/tags/"+tag)
    assets={a["name"]:a for a in release["assets"]}
    asset=assets["WAS-Update.json"]
    url=f"https://github.com/{REPO}/releases/download/{tag}/"
    with urllib.request.urlopen(url+"WAS-Update.json",timeout=30) as stream:
        raw=stream.read(4*1024*1024)
    if asset.get("digest")!="sha256:"+hashlib.sha256(raw).hexdigest():
        raise ValueError("Unverified update index")
    index=json.loads(raw)
    if "v"+index["version"]!=tag or "WAS.exe" not in index["files"]:
        raise ValueError("Invalid release")
    changes={}
    target=folder/"maintenance"/tag
    for key,info in index["files"].items():
        if stop.is_set():
            raise InterruptedError()
        if not valid(destination(base,key),info["size"],info["sha"]):
            changes[key]=info
    if not changes:
        return ""
    for i,(key,info) in enumerate(changes.items()):
        if stop.is_set():
            raise InterruptedError()
        path=destination(target/"new",key)
        if not valid(path,info["size"],info["sha"]):
            for attempt in range(3):
                try:
                    unpack(url+"WAS-Game-Translator-Portable.zip",info,path)
                    break
                except (OSError,ValueError):
                    if attempt==2 or stop.wait(2):
                        raise
        report("update",100*(i+1)//len(changes))
    (target/"changes.json").write_text(json.dumps(changes),encoding="utf8")
    return str(target)


def apply(base,target,check):
    changes=json.loads((target/"changes.json").read_text(encoding="utf8"))
    saved=[]
    backup=target/("backup-"+str(time.time_ns()))
    try:
        for key,info in changes.items():
            src=destination(target/"new",key)
            dest=destination(base,key)
            if not valid(src,info["size"],info["sha"]):
                raise ValueError("Staged file changed")
            old=None
            if dest.exists():
                old=destination(backup,key)
                old.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(dest,old)
            dest.parent.mkdir(parents=True,exist_ok=True)
            temp=dest.with_name(dest.name+".was-new")
            shutil.copy2(src,temp)
            temp.replace(dest)
            saved.append((dest,old))
        check()
    except Exception:
        for dest,old in reversed(saved):
            if old:
                shutil.copy2(old,dest)
            else:
                dest.unlink(missing_ok=True)
        raise


def launch(base,target):
    # Run a copy so the installed executable and loaded Qt DLLs are replaceable.
    helper=Path(tempfile.mkdtemp(prefix="was-update-",dir=target))
    shutil.copytree(base/"_internal",helper/"_internal")
    exe=shutil.copy2(base/"WAS.exe",helper/"WAS.exe")
    subprocess.Popen([str(exe),"--apply-was",str(base),str(os.getpid())],cwd=helper)


def complete():
    import ctypes
    base=Path(sys.argv[2]).resolve()
    target=Path(sys.executable).resolve().parent.parent
    if not (base/"WAS.exe").exists() or not (base/"catalog").is_dir():
        return 2
    kernel=ctypes.windll.kernel32
    kernel.OpenProcess.restype=ctypes.c_void_p
    handle=kernel.OpenProcess(0x100000,False,int(sys.argv[3]))
    if handle:
        if kernel.WaitForSingleObject(ctypes.c_void_p(handle),60000)!=0:
            return 3
        kernel.CloseHandle(ctypes.c_void_p(handle))
    def check():
        subprocess.run([str(base/"WAS.exe"),"--startup-check"],timeout=60,check=True,cwd=base)
    try:
        apply(base,target,check)
    except Exception:
        ctypes.windll.user32.MessageBoxW(None,"تعذّر تطبيق التحديث. تحقق من النسخة السابقة.","WAS",16)
    subprocess.Popen([str(base/"WAS.exe")],cwd=base)
    return 0
