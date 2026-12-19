import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from maintenance import apply,destination,unpack
from scripts.portable import build


class Update(unittest.TestCase):
    def test_real_zip_range_and_rollback(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            old=root/"installed"
            new=root/"release"
            old.mkdir()
            new.mkdir()
            (old/"WAS.exe").write_bytes(b"old")
            (old/"settings.sqlite").write_bytes(b"user")
            (new/"WAS.exe").write_bytes(b"new"*100)
            build(new,root)
            index=json.loads((root/"WAS-Update.json").read_text())["files"]
            (root/"changes.json").write_text(json.dumps(index))
            data=(root/"WAS-Game-Translator-Portable.zip").read_bytes()
            def get(req,timeout):
                i,j=map(int,req.get_header("Range")[6:].split("-"))
                stream=io.BytesIO(data[i:j+1])
                stream.status=206
                stream.getheader=lambda *args:f"bytes {i}-{j}/{len(data)}"
                return stream
            unpack("https://example.org/portable",index["WAS.exe"],root/"new/WAS.exe",get)
            with self.assertRaises(RuntimeError):
                apply(old,root,lambda:(_ for _ in ()).throw(RuntimeError()))
            self.assertEqual((old/"WAS.exe").read_bytes(),b"old")
            apply(old,root,lambda:None)
            self.assertEqual((old/"WAS.exe").read_bytes(),b"new"*100)
            self.assertEqual((old/"settings.sqlite").read_bytes(),b"user")

    def test_traversal(self):
        for name in ("../outside","engine/../x","models/user","_internal/C:/x"):
            with self.assertRaises(ValueError):
                destination(Path.cwd(),name)
