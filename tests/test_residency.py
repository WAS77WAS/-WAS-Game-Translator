import unittest
from unittest.mock import patch
from diagnostics import residency


class Residency(unittest.TestCase):
    @patch("diagnostics.http.client.HTTPConnection")
    def test_measure_selected_model_only(self, connection):
        response = connection.return_value.getresponse.return_value
        response.status = 200
        response.read.return_value = b'{"models":[{"model":"other","size_vram":42},{"name":"selected","size_vram":1048576}]}'
        self.assertEqual(residency("selected"),{"model_vram_MiB":1})
        self.assertEqual(residency("missing"),{})
        response.read.return_value = b'{"models":[{"name":"selected","size_vram":0}]}'
        self.assertEqual(residency("selected"),{"model_vram_MiB":0})
        response.read.side_effect = TimeoutError
        self.assertEqual(residency("selected"),{})
        connection.return_value.close.assert_called()
