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


def engine_gpu(pid):
    """Read compute activity for the owned process tree. Null means inconclusive."""
    if os.name!="nt" or not pid:
        return None
    import subprocess
    from pathlib import Path
    ps=Path(os.environ["SystemRoot"])/"System32/WindowsPowerShell/v1.0/powershell.exe"
    command = "$root="+str(int(pid))+"""
$ErrorActionPreference='Stop'
$children = @(Get-CimInstance Win32_Process -Filter "ParentProcessId=$root" | Select-Object -ExpandProperty ProcessId)
$ids = @($root) + $children
$busy = Get-CimInstance Win32_PerfFormattedData_GPUPerformanceCounters_GPUEngine |
 Where-Object { $_.Name -match '^pid_(\\d+)_.*engtype_(Compute|Cuda)' -and $ids -contains [int]$Matches[1] } |
 Measure-Object -Property UtilizationPercentage -Maximum
if ($busy.Count -gt 0) { [int]$busy.Maximum }
"""
    try:
        raw=subprocess.check_output([str(ps),"-NoProfile","-NonInteractive","-Command",command],
            creationflags=subprocess.CREATE_NO_WINDOW,timeout=6,stderr=subprocess.DEVNULL)
        return int(raw.strip())
    except (OSError,ValueError,subprocess.SubprocessError):
        return None
