MODES = {"Low": (2, 1100), "Speed": (6, 1280), "Balanced": (4, 1600), "Quality": (5, 2400)}


def prefer_cpu(total_mb, free_mb):
    return total_mb < 6000 or free_mb < 4200
