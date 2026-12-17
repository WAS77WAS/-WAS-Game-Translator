"""Use measured capacity and conservative room for the foreground game."""
import os
import platform
import ctypes as ct
from model_manager import MODELS


def memory():
    if os.name!="nt":
        return None
    class Status(ct.Structure):
        _fields_=[("length",ct.c_uint32),("load",ct.c_uint32),("total",ct.c_uint64),
                  ("available",ct.c_uint64),("rest",ct.c_uint64*5)]
    status=Status()
    status.length=ct.sizeof(status)
    if ct.windll.kernel32.GlobalMemoryStatusEx(ct.byref(status)):
        return status.total//1048576,status.available//1048576


def inspect():
    from bootstrap import adapter
    gpu,total,free=adapter()
    ram,available=memory() or (None,None)
    return dict(cpu=platform.processor(),threads=os.cpu_count(),ram=ram,available=available,
                gpu=gpu,vram=total or None,free=free or None)


def choose(spec,installed):
    small,big=MODELS[True][0],MODELS[False][0]
    enough=(spec["vram"] or 0)>=6000 and (spec["free"] or 0)>=5000 and (
        spec["available"] or 0)>=6000
    if enough and (big in installed or small not in installed):
        return big
    if big in installed and small not in installed:
        return big
    return small
