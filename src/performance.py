MODES = {"Low": (2, 1100), "Speed": (6, 1280), "Balanced": (4, 1600), "Quality": (5, 2400)}


def prefer_cpu(total_mb, free_mb):
    return total_mb < 6000 or free_mb < 4200


class MemoryGuard:
    """Change the next request only. Leave in-flight inference alone."""
    def __init__(self,cpu,locked=False):
        self.cpu=cpu
        self.locked=locked
        self.high=self.low=0

    def observe(self,sample):
        free=sample.get("system_vram_free_MiB")
        if self.locked or free is None:
            return
        resident=sample.get("model_vram_MiB",0)
        self.low=self.low+1 if free<640 or free+resident<3500 else 0
        self.high=self.high+1 if free>5200 else 0
        if self.low>=2:
            self.cpu=True
        elif self.high>=5:
            self.cpu=False
