"""Session lifetime is independent of focus, display and inference lifetimes."""
import time
from capture import monitors
from game_window import detect, foreground_matches, project


class Pause(RuntimeError):
    pass


class Rescan(RuntimeError):
    pass


def notify(config,code,**fields):
    if code==config.get("last_reason"):
        return
    config["last_reason"]=code
    if config.get("journal"):
        config["journal"].event("session",code,"INFO" if code in ("resumed","menu","ready") else "WARNING",**fields)
    if config.get("notice"):
        config["notice"](code)


def resume(config,stop):
    screens,expected=config["guard"]
    while not stop.is_set():
        current=monitors()
        hit=detect(current)
        if not hit or hit[0]!=expected[0]:
            notify(config,"waiting")
        elif not foreground_matches(current,hit):
            notify(config,"unfocused")
        else:
            viewport=hit[2]
            config.update(screen=current[hit[1]],guard=(current,hit),focused_once=True)
            region=config.get("manual")
            l,t,r,b=viewport
            if not region or not (l<=region[0]<region[2]<=r and t<=region[1]<region[3]<=b):
                region=project(viewport,config["band"])
            config["region"]=viewport if config["full"] else region
            if config.get("geometry"):
                config["geometry"](current,hit)
            notify(config,"resumed")
            return True
        stop.wait(.35)
    return False


def supervise(config,stop,send,cycle):
    from concurrent.futures import ThreadPoolExecutor
    failures=0
    with ThreadPoolExecutor(max_workers=1) as pool:
        while not stop.is_set():
            try:
                cycle(config,stop,send,pool)
                return
            except (Pause,Rescan) as exc:
                send([],"Paused")
                if isinstance(exc,Pause):
                    notify(config,"unfocused")
                    if not resume(config,stop):
                        return
                failures=0
            except (OSError,RuntimeError,ValueError,TimeoutError) as exc:
                if not config.get("guard"):
                    raise
                stage=config.get("stage","pipeline")
                if config.get("journal"):
                    config["journal"].error(stage,exc)
                send([],"Paused")
                notify(config,stage)
                failures=min(failures+1,4)
                stop.wait(.5*2**failures)
