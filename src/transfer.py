"""Resumable local file delivery. Publish only complete SHA-256 verified bytes."""
import hashlib
import http.client
import re
import shutil
import time
import urllib.request


def valid(path,size,digest):
    if not path.is_file() or path.stat().st_size!=size:
        return False
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()==digest


def fetch(url,path,size,digest,stop,notify,open_url=urllib.request.urlopen):
    if not url.startswith("https://") or not re.fullmatch("[0-9a-f]{64}",digest) or size<=0:
        raise ValueError("Invalid transfer metadata")
    path.parent.mkdir(parents=True,exist_ok=True)
    if valid(path,size,digest):
        notify(size,size,0,None)
        return
    part = path.with_name(path.name+"."+digest[:16]+".part")
    for delay in (1,2,5,None):
        if stop.is_set():
            raise InterruptedError()
        offset = part.stat().st_size if part.exists() else 0
        if offset>size:
            part.unlink()
            offset=0
        if shutil.disk_usage(path.parent).free<size-offset:
            raise OSError("Disk space")
        try:
            if offset<size:
                req = urllib.request.Request(url,headers={"Range":f"bytes={offset}-","Accept-Encoding":"identity"})
                with open_url(req,timeout=35) as response:
                    if response.status==206:
                        header = response.getheader("Content-Range","")
                        if not re.fullmatch(fr"bytes {offset}-\d+/{size}",header):
                            raise ConnectionError("Resume offset mismatch")
                    elif response.status==200:
                        offset=0
                    else:
                        raise ConnectionError("HTTP "+str(response.status))
                    t = last = time.monotonic()
                    notify(offset,size,0,None)
                    with part.open("ab" if offset else "wb") as out:
                        while True:
                            if stop.is_set():
                                raise InterruptedError()
                            block=response.read(512*1024)
                            if not block:
                                break
                            if out.tell()+len(block)>size:
                                raise ConnectionError("Oversized download")
                            out.write(block)
                            now=time.monotonic()
                            if last==t or now-last>=.25 or out.tell()==size:
                                rate=(out.tell()-offset)/max(.001,now-t)
                                notify(out.tell(),size,rate,(size-out.tell())/rate if rate else None)
                                last=now
            if part.stat().st_size!=size:
                raise ConnectionError("Incomplete transfer")
            if not valid(part,size,digest):
                part.unlink()
                raise ConnectionError("SHA-256 mismatch")
            part.replace(path)
            return
        except InterruptedError:
            raise
        except (OSError,http.client.HTTPException):
            if delay is None:
                raise
            if stop.wait(delay):
                raise InterruptedError()
