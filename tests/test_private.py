from pathlib import Path
from unittest.mock import patch
import unittest
from private_engine import Runtime


class Private(unittest.TestCase):
    def test_development_never_owns_external_service(self):
        r=Runtime()
        self.assertEqual(r.start(),11434)
        r.stop()
        self.assertEqual(r.port,11434)

    @patch("private_engine.subprocess.Popen")
    def test_missing_runtime_fails_closed(self,popen):
        r=Runtime(Path("missing"))
        with self.assertRaises(FileNotFoundError):
            r.start()
        popen.assert_not_called()
        self.assertFalse(r.port)
