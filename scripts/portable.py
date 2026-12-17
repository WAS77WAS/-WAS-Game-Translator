"""Index independently compressed ZIP members for repair and incremental updates."""
import hashlib
import json
from pathlib import Path
import struct
import zipfile
from version import VERSION


def build(base,out):
    out.mkdir(parents=True,exist_ok=True)
    archive=out/"WAS-Game-Translator-Portable.zip"
    entries={}
    with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED,compresslevel=3) as target:
        for path in sorted(base.rglob("*")):
            if path.is_file():
                key=path.relative_to(base).as_posix()
                target.write(path,key)
                with path.open("rb") as f:
                    entries[key]=dict(sha=hashlib.file_digest(f,"sha256").hexdigest(),
                                      size=path.stat().st_size)
    with zipfile.ZipFile(archive) as z, archive.open("rb") as f:
        for info in z.infolist():
            f.seek(info.header_offset+26)
            name_len,extra_len=struct.unpack("<HH",f.read(4))
            entries[info.filename].update(offset=f.tell()+name_len+extra_len,packed=info.compress_size)
    (out/"WAS-Update.json").write_text(json.dumps(dict(version=VERSION,files=entries)),encoding="utf8")


if __name__=="__main__":
    build(Path("dist/WAS"),Path("packages"))
