import hashlib
import io
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch, Mock
import bootstrap as b


class Setup(unittest.TestCase):
    @patch("bootstrap.github")
    def test_numeric_versions(self, gh):
        gh.return_value = [dict(tag_name=v, draft=False,
                          assets=[{"name":"WAS-Game-Translator-Setup.exe"}])
                           for v in ("v0.3.0-beta.2","v0.3.0-beta.12","invalid")]
        self.assertEqual(b.updates(),"v0.3.0-beta.12")

    @patch("bootstrap.tags",return_value={"qwen3:4b-instruct"})
    @patch("bootstrap.github",side_effect=AssertionError)
    def test_offline(self, gh, tags):
        report = Mock()
        b.setup(None,False,report,threading.Event())
        report.assert_called_once_with("ready",100)

    @patch("bootstrap.urllib.request.urlopen")
    @patch("bootstrap.github")
    def test_resume_and_integrity(self, gh, urlopen):
        data = b"test payload"
        digest = hashlib.sha256(data).hexdigest()
        gh.return_value = dict(assets=[dict(name="OllamaSetup.exe",size=len(data),
            digest="sha256:"+digest,browser_download_url="https://github.com/ollama/ollama/releases/download/v1/OllamaSetup.exe")])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            (path/(digest+".part")).write_bytes(data[:4])
            response = io.BytesIO(data[4:])
            response.status = 206
            response.headers = {"Content-Range":"bytes 4-11/12"}
            urlopen.return_value = response
            exe = b.fetch_installer(path,Mock(),threading.Event())
            self.assertEqual(exe.read_bytes(),data)
            self.assertEqual(urlopen.call_args.args[0].get_header("Range"),"bytes=4-")
            (path/(digest+".part")).write_bytes(b"x"*len(data))
            with self.assertRaises(ValueError):
                b.fetch_installer(path,Mock(),threading.Event())

    @patch("bootstrap.subprocess.check_output",return_value="RTX 5060 Ti, 8192, 6300")
    def test_gpu(self, video):
        self.assertEqual(b.gpu(),("RTX 5060 Ti", False))
        video.return_value = "RTX 5060 Ti, 8192, 1500"
        self.assertTrue(b.gpu()[1])

    @patch("bootstrap.tags",side_effect=[None,set(),ConnectionError(),{"qwen3:1.7b"}])
    def test_delayed_registration_after_restart(self,tags):
        stop = Mock()
        stop.wait.return_value = False
        b.wait_for_model("qwen3:1.7b",stop)
        self.assertEqual(tags.call_count,4)
        stop.wait.return_value = True
        with self.assertRaises(InterruptedError):
            b.wait_for_model("other",stop)
