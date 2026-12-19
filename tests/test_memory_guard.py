import unittest
from performance import MemoryGuard


class Allocation(unittest.TestCase):
    def test_pressure_and_recovery(self):
        guard=MemoryGuard(False)
        for _ in range(10):
            guard.observe(dict(system_vram_free_MiB=1400,model_vram_MiB=3000))
        self.assertFalse(guard.cpu)
        guard.observe(dict(system_vram_free_MiB=450))
        self.assertFalse(guard.cpu)
        guard.observe(dict(system_vram_free_MiB=500))
        self.assertTrue(guard.cpu)
        for _ in range(4):
            guard.observe(dict(system_vram_free_MiB=5500))
        self.assertTrue(guard.cpu)
        guard.observe(dict(system_vram_free_MiB=5700))
        self.assertFalse(guard.cpu)

    def test_user_override(self):
        guard=MemoryGuard(True,True)
        for _ in range(25):
            guard.observe(dict(system_vram_free_MiB=9800))
        self.assertTrue(guard.cpu)
