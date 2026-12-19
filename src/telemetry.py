"""Instrumentation of game-only input, model and UI timings."""
from time import monotonic,time
from game_window import foreground_matches
from live_log import PRIVATE
from session import Pause,notify


def guarded_grab(config,camera,area,stop):
    if not config.get("guard"):
        return camera.grab(area)
    screens,expected = config["guard"]
    l,t,r,b = expected[2]
    x,y,u,v = area
    if not l<=x<u<=r or not t<=y<v<=b:
        raise ValueError("Outside game client")
    log = config.get("journal")
    if not foreground_matches(screens,expected):
        if log:
            log.event("overlay","game_window_changed_or_unfocused","WARNING")
        raise Pause("Game window not focused or moved")
    config["stage"]="capture"
    frame = camera.grab(area)
    if not foreground_matches(screens,expected):
        raise Pause("Window changed during capture")
    if frame is None:
        raise RuntimeError("Capture unavailable")
    if frame.convert("L").resize((32,18)).getextrema()[1]<4:
        notify(config,"blank")
    return frame


def observed(config,image,area,rows,start,source=None):
    if not rows and config.get("last_reason")!="blank":
        notify(config,"no_text")
    log = config.get("journal")
    if not log:
        return
    latency = round((monotonic()-start)*1000,2)
    lines = [r["text"] for r in rows]
    flags = []
    if latency>1200:
        flags.append("slow_ocr")
    if any("�" in line for line in lines):
        flags.append("possible_ocr_error")
    log.event("ocr","read" if rows else "no_text","WARNING" if flags else "INFO",
              line_count=len(lines),lines=lines,source=source or "",latency_ms=latency,area=area,confidence=None,
              flags=flags,boxes=[[r.get(k) for k in ("x","y","right","bottom")] for r in rows[:32]])
    log.picture = None
    if log.photos and source and not PRIVATE.search(" ".join(lines)) and not config["full"]:
        from pipeline import band
        group = band(rows)
        if group and all("right" in r and "bottom" in r for r in group):
            w,h = image.size
            box = (max(0,int(min(r["x"] for r in group)*w)),max(0,int(group[0]["y"]*h)),
                   min(w,int(max(r["right"] for r in group)*w)+1),min(h,int(group[-1]["bottom"]*h)+1))
            if 0<box[2]-box[0]<=w and 0<box[3]-box[1]<=h*.75:
                log.picture = image.crop(box)


def audit(log,source,result,raw,previous,speaker,route,name,start,repeat,**metadata):
    flags = []
    if not result:
        flags.append("empty_or_rejected")
    if raw and not result:
        flags.append("invalid_language_numbers_or_format")
    if len(source)>60 and len(result)<len(source)/6:
        flags.append("possible_omission")
    if repeat:
        flags.append("duplicate")
    if time()-start>1.5:
        flags.append("late")
    log.event("translation","translated" if result else "missing",
              "ERROR" if not result else "WARNING" if flags else "INFO",
              source=source,arabic=result,raw=raw,context=previous,speaker=speaker or "",
              route=route,model=name if route=="AI" else None,start=start,flags=flags,**metadata)
