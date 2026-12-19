"""Local, opt-in, bounded event journal. No outbound connections."""
import csv
import html
import io
import json
import os
import platform
import queue
import re
import shutil
import threading
import time
import traceback
import uuid
import zipfile
from collections import Counter, deque
from datetime import datetime, timezone
from pathlib import Path
from version import VERSION
from quality import signals, analyze

PRIVATE = re.compile(r'@|https?://|[\\/]|(?:password|passwd|api.?key|bearer|token|secret|كلمة المرور|رمز التحقق)|(?:\d[\s-]*){7}|[a-z0-9_-]{24,}',re.I)
FIELDS = {"ocr","text","previous","speaker","arabic","raw","lines","source","context"}


def redact(value):
    if value is None:
        return None
    if isinstance(value,(list,tuple)):
        return [redact(x) for x in value[-16:]]
    text = str(value)
    return "[redacted]" if PRIVATE.search(text) else text[:600]


def write_json(path,data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf8")
    tmp.replace(path)


def sessions(root):
    return sorted((p for p in root.glob("session-*") if p.is_dir()
                   and not p.is_symlink() and (p/"header.json").is_file()),reverse=True)


class Journal:
    LIMIT = 2*1024*1024

    def __init__(self,root,profile,level="Basic",consent=False,images=False):
        self.path = root/("session-"+datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
        self.path.mkdir(parents=True)
        self.text = consent and level in ("Detailed","Developer")
        if self.text:
            self.LIMIT=8*1024*1024
        self.photos = bool(images and self.text and level=="Developer")
        self.header = dict(profile=profile,level=level,text=self.text,images=self.photos,
                           version=VERSION,started=datetime.now(timezone.utc).isoformat())
        write_json(self.path/"header.json",self.header)
        self.q = queue.Queue(512)
        self.first_frame = True
        self.drops = 0
        self.started=time.monotonic()
        self.counts=Counter()
        self.failed = False
        self.last_ocr = None
        self.await_paint = None
        self.last_frame = None
        self.closed = False
        self.picture = None
        self.worker = threading.Thread(target=self.consume,daemon=True)
        self.worker.start()
        self.event("app","started")

    def event(self,channel,event,severity="INFO",photo=None,**fields):
        if self.closed or self.failed:
            return False
        if channel=="overlay" and event=="submitted":
            self.await_paint = time.monotonic()
        if channel=="overlay" and event in ("paint","cleared"):
            if self.await_paint is not None:
                fields["wait_for_paint_ms"] = round((time.monotonic()-self.await_paint)*1000,2)
                if event=="cleared":
                    fields["not_painted"] = True
                    severity = "WARNING"
                self.await_paint = None
        if self.header["level"]=="Basic" and severity=="INFO" and channel=="ocr":
            fields = {k:v for k,v in fields.items() if k in ("latency_ms","line_count")}
        if not self.text:
            fields = {k:v for k,v in fields.items() if k not in FIELDS}
        try:
            self.q.put_nowait((time.time(),channel,event,severity,fields,
                               photo if self.photos and self.q.qsize()<8 else None))
            return True
        except queue.Full:
            self.drops += 1
            return False

    def error(self,stage,error,severity="ERROR"):
        stack = [f"{Path(x.filename).name}:{x.lineno}:{x.name}"
                 for x in traceback.extract_tb(error.__traceback__)[-10:]]
        self.event("app",stage,severity,exception=type(error).__name__,stack=stack)

    def mark(self,kind):
        return self.event("issue",kind,"WARNING",photo=self.picture)

    def finish(self):
        if self.closed:
            return
        self.closed = True
        self.picture = None
        self.worker.join()
        if not self.failed:
            try:
                write_json(self.path/"finished.json",dict(dropped_log_events=self.drops))
            except OSError:
                self.failed = True

    def consume(self):
        try:
            self.write_events()
        except Exception:
            self.failed = True

    def write_events(self):
        path = self.path/"events.jsonl"
        history = deque(maxlen=8)
        state = {}
        while not self.closed or not self.q.empty():
            try:
                stamp,channel,event,severity,fields,photo = self.q.get(timeout=.1)
            except queue.Empty:
                continue
            record = dict(ts=stamp,channel=channel,event=event,severity=severity)
            record.update({k:redact(v) if k in FIELDS else v for k,v in fields.items()})
            if channel=="translation":
                record.setdefault("id",uuid.uuid4().hex)
                if self.text:
                    record["signals"]=signals(record.get("source",""),record.get("arabic",""))
                record["reason"]="rejected_or_unavailable" if event=="missing" else record.get("route")
                if record.get("start"):
                    record["translation_ms"]=round((stamp-record["start"])*1000,2)
            if channel=="ocr" and event=="read":
                self.counts["text"]+=fields.get("line_count",len(fields.get("lines",[])))
            if channel=="translation":
                self.counts["failed" if event=="missing" else "success"]+=1
                self.counts["issues"]+=len(record.get("signals",[]))
            elif severity!="INFO":
                self.counts["issues"]+=1
            if channel=="issue":
                if event=="translation_error" and "display" not in state and "previous_display" in state:
                    record["previous_target"]=True
                record.update(snapshot=state.copy(),before=list(history),id=uuid.uuid4().hex)
                if photo is not None:
                    name = record["id"]+".png"
                    photo.thumbnail((960,230))
                    photo.save(self.path/name)
                    record["image"] = name
                    for old in sorted(self.path.glob("*.png"),key=lambda f:f.stat().st_mtime)[:-12]:
                        old.unlink()
            else:
                if channel=="overlay" and event=="submitted":
                    state["display"] = record
                if channel=="overlay" and event=="cleared":
                    if "display" in state:
                        state["previous_display"]=state.pop("display")
                    state.pop("translation",None)
                if channel=="performance" and event=="queue":
                    state["queue"] = record
                elif channel in ("ocr","translation","overlay","performance"):
                    state[channel] = record
                history.append(record)
            if path.exists() and path.stat().st_size>=self.LIMIT:
                path.replace(self.path/"older.jsonl")
            with path.open("a",encoding="utf8") as f:
                f.write(json.dumps(record,ensure_ascii=False)+"\n")


def read_events(folder):
    for name in ("older.jsonl","events.jsonl"):
        p = folder/name
        if p.is_file():
            with p.open(encoding="utf8",errors="replace") as file:
                for line in file:
                    try:
                        yield json.loads(line)
                    except ValueError:
                        continue


def collect(folder, fps=None):
    def read(name):
        p = folder/name
        return json.loads(p.read_text(encoding="utf8")) if p.exists() else {}
    header = read("header.json")
    if fps:
        write_json(folder/"fps.json",fps)
    fps = fps or read("fps.json") or None
    events = list(read_events(folder))
    interrupted = not (folder/"finished.json").exists()
    if interrupted:
        events.append(dict(channel="app",event="incomplete_session",severity="CRITICAL",
                           ts=events[-1]["ts"] if events else None))
    notes = read("reviews.json")
    marks = []
    for i,row in enumerate(events):
        if row["channel"]=="issue":
            marks.append(dict(row,after=[v for v in events[i+1:i+10] if v["channel"]!="issue"],
                              review=redact(notes.get(row["id"],""))))
    perf = [v for v in events if v["channel"]=="performance"]
    table = io.StringIO()
    writer = csv.DictWriter(table,fieldnames=sorted({k for row in perf for k in row} or {"ts"}))
    writer.writeheader()
    for item in perf:
        writer.writerow({k:v for k,v in item.items() if isinstance(v,(int,float)) or k in ("event","channel","severity")})
    errors = [v for v in events if v["severity"]!="INFO"]
    if fps and fps["during"]<fps["before"]*.9:
        errors.append(dict(channel="app",event="manual_fps_drop",severity="WARNING",
                           ts=events[-1]["ts"] if events else None))
    counts = Counter(v["event"] for v in events)
    routes = Counter(v["route"] for v in events if "route" in v)
    summary = dict(header,**read("finished.json"),interrupted=interrupted,events=counts,
                   retained_marks=len(marks),game_fps=fps,rotation=(folder/"older.jsonl").exists(),
                   cache_hit_rate=routes["Cache"]/sum(routes.values()) if routes else None,
                   metrics=read("metrics.json"))
    reviews=read("analysis.json") if header["text"] else {}
    history,suspected,stats=analyze(events,header,marks,reviews)
    stats["local_review_count"]=sum(r["id"] in reviews for r in history)
    by_id={}
    for issue in suspected:
        by_id.setdefault(issue["id"],[]).append(issue["category"])
    stats["retained_ocr_lines"]=sum(len(r.get("lines",[])) for r in events if r["channel"]=="ocr") if header["text"] else None
    from health import diagnosis
    summary["diagnosis"]=diagnosis(events)
    summary["quality"]=stats
    corrections=[dict(mark=m["id"],targets=notes.get(m["id"]+"-target",[]),note=m["review"]) for m in marks if m["review"]]
    confirmed=[dict(id=v["id"],category="missing",severity="Critical",status="confirmed",origin="empty_result")
               for v in history if v["event"]=="missing"]
    stats["confirmed_empty_results"]=len(confirmed)
    slug = "Part-II" if "Part II" in header["profile"] else "Part-I"
    out = folder/f"WAS-Diagnostics-TLOU-{slug}-{header['started'][:10]}.zip"
    def dump(obj):
        return json.dumps(obj,ensure_ascii=False)
    def lines(rows):
        return "".join(dump(r)+"\n" for r in rows)
    report = ('<!doctype html><meta charset="utf-8"><title>WAS Diagnostics</title>'
              '<style>body{font:16px system-ui;max-width:940px;margin:auto}pre{white-space:pre-wrap}</style>'
              '<h1>WAS Diagnostics</h1>Automated flags cannot establish linguistic accuracy.'
              '<h2>Session and performance</h2><pre>'+html.escape(json.dumps(summary,indent=2))+
              '</pre><h2>Issues · UTC</h2>'+''.join(
                  '<p>'+datetime.fromtimestamp(v["ts"] or 0,timezone.utc).isoformat()+' '+
                  html.escape(v["severity"]+' · '+v["event"])+'</p>' for v in errors)+
              '<h2>Review</h2>'+''.join('<pre dir="auto">'+html.escape(
                  dump([v.get("snapshot",{}).get("translation"),v["review"]]))+'</pre>' for v in marks))
    report += '<h2>Translation Quality Monitor</h2><p>Paint events cannot prove player visibility. Timing and language flags require review.</p>'
    report += ''.join('<details><summary>'+html.escape(str(r["id"])+" "+str(by_id.get(r["id"],[])))+
                      '</summary><pre dir="auto">'+html.escape(dump(r))+'</pre></details>' for r in history)
    tmp = out.with_suffix(".partial")
    with zipfile.ZipFile(tmp,"w",zipfile.ZIP_DEFLATED) as z:
        for channel in ("translation","ocr","overlay"):
            z.writestr(channel+"-log.jsonl",lines(v for v in events if v["channel"]==channel))
        z.writestr("translation-history.jsonl",lines(history))
        z.writestr("translation-errors.json",dump(confirmed))
        z.writestr("suspected-errors.json",dump(suspected))
        z.writestr("user-reported-errors.json",dump(marks))
        z.writestr("suggested-corrections.json",dump(corrections))
        z.writestr("developer-report.md","# Translation Quality Monitor\n\n"+dump(summary["diagnosis"])+"\n\n"+dump(stats)+
                   "\n\nPrioritize missing results and incorrect quantities or negation. Inspect translation.py and context_engine.py. "
                   "For stale or delayed rows compare pipeline.py and overlay.py timestamps. Verify OCR against consented crops in recognition.py. "
                   "Join by id. Retained events only. No human accuracy estimate.\n\n"+
                   "\n".join(dump(i) for i in suspected[:50]))
        z.writestr("performance.csv",table.getvalue())
        z.writestr("errors.log",lines(errors))
        z.writestr("application.jsonl",lines(v for v in events if v["channel"] in ("app","session")))
        z.writestr("report.html",report)
        z.writestr("session-summary.json",dump(summary))
        z.writestr("marked-issues.json",dump(marks))
        z.writestr("system-info.json",dump(dict(os=platform.system(),release=platform.release(),
                    cores=os.cpu_count(),version=VERSION)))
        z.writestr("settings-sanitized.json",dump([v for v in events if v["event"]=="settings"]))
        z.writestr("model-info.json",dump([v for v in events if v["channel"]=="model"]))
        if header["images"]:
            for issue in marks:
                name = issue.get("image","")
                if re.fullmatch("[a-f0-9]{32}.png",name) and (folder/name).is_file():
                    z.write(folder/name,"screenshots/"+name)
    tmp.replace(out)
    return out


class JournalPort:
    """A running worker can attach and detach without restarting the game session."""
    def __init__(self):
        self.target=None

    def __bool__(self):
        return self.target is not None

    def __getattr__(self,name):
        target=self.target
        if target is not None:
            return getattr(target,name)
        if name in ("event","error"):
            return lambda *a,**kw:False
        return None

    def __setattr__(self,name,value):
        if name=="target":
            object.__setattr__(self,name,value)
        elif self.target is not None:
            setattr(self.target,name,value)
