import unittest
from hardware import choose


class Automatic(unittest.TestCase):
    def test_actual_memory_and_reuse(self):
        spec=dict(vram=8192,free=5500,available=15000)
        self.assertEqual(choose(spec,set()),"qwen3:4b-instruct")
        self.assertEqual(choose(spec,{"qwen3:1.7b"}),"qwen3:1.7b")
        spec.update(vram=16384,free=2100)
        self.assertEqual(choose(spec,set()),"qwen3:1.7b")
