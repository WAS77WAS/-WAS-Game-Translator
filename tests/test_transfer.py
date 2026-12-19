import hashlib
import io
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import Mock
from transfer import fetch


class Transfers(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)/"weights"
        self.data=b"a"*1048576
        self.digest=hashlib.sha256(self.data).hexdigest()
        self.stop=threading.Event()
        self.offsets=[]

    def serve(self,request,timeout):
        n=int(request.get_header("Range")[6:-1])
        self.offsets.append(n)
        r=io.BytesIO(self.data[n:])
        r.status=206
        r.getheader=lambda *a:f"bytes {n}-{len(self.data)-1}/{len(self.data)}"
        return r

    def download(self,notify):
        fetch("https://example.org/weights",self.path,len(self.data),self.digest,self.stop,notify,self.serve)

    def test_resume_reopen_verify_repair(self):
        def cancel(n,*rest):
            if n:
                self.stop.set()
        with self.assertRaises(InterruptedError):
            self.download(cancel)
        self.stop=threading.Event()
        self.download(Mock())
        self.download(Mock())
        self.assertEqual(self.offsets,[0,524288])
        self.path.write_bytes(b"x"*len(self.data))
        self.download(Mock())
        self.assertEqual(self.path.read_bytes(),self.data)
        self.assertEqual(len(self.offsets),3)

    def test_bad_bytes_never_published(self):
        self.digest="0"*64
        self.stop=Mock()
        self.stop.is_set.return_value=self.stop.wait.return_value=False
        with self.assertRaises(ConnectionError):
            self.download(Mock())
        self.assertFalse(self.path.exists())
        self.assertEqual(len(self.offsets),4)
