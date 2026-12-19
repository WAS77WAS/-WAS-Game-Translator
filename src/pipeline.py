"""Freshness-aware caption and screen translation."""
from concurrent.futures import wait
from session import supervise, notify, Rescan
import re
import uuid
import time
from PIL import ImageChops, ImageStat
from capture import Capture
from game_window import project
from recognition import Reader
from translation import Translator, local_chat
from telemetry import guarded_grab, observed


class Output(list):
    def __init__(self, rows=(), source_rect=None, detected=None):
        super().__init__(rows)
        self.source_rect = source_rect
        self.detected = detected
        self.original = ""


def band(rows):
    lines = sorted((r for r in rows if re.search("[a-zA-Z]{2}", r["text"])),
                   key=lambda r: r["y"])
    lines = [r for r in lines if not re.fullmatch(
        r"\s*(?:(?:fps|gpu|cpu)\s*:?\s*\d+%?|\d+\s*fps)\s*",r["text"],re.I)]
    # Peripheral HUD elements should not pull focus away from centered captions.
    centered = [r for r in lines if "right" in r and "x" in r and
                abs((r["x"]+r["right"])/2-.5)<.21]
    if centered:
        # A short continuation may align with the first word of a long line.
        lines = [r for r in lines if r in centered or any(
            abs(r.get("x",-1)-c["x"])<.035 and
            abs(r["y"]-c["y"])<.16 for c in centered)]
    return [r for r in lines[-5:] if lines[-1]["y"] - r["y"] < .38]


def caption(rows):
    text = []
    for line in band(rows):
        value = line["text"].strip().replace("’","'")
        value = re.sub(r"(?i)\bI\s*'\s*(m|ve|ll|d)\b",r"I'\1",value)
        value = re.sub(r"\b([A-Z][a-z]{1,15})\s+:\s*",r"\1: ",value)
        value = re.sub(r"(?i)\b(can|do|does|did|is|was|are|were|could|would|should|wo)\s*n\s*'\s*t\b",r"\1n't",value)
        value = re.sub(r"(?i)\b(you|we|they|he|she|it|that|there)\s*'\s*(re|ll|ve|s|d)\b",r"\1'\2",value)
        if value and (not text or text[-1] != value):
            text.append(value)
    return " ".join(text)


def bounds(area, rows):
    lines = band(rows)
    if not lines or not area:
        return None
    left = min(r.get("x",.1) for r in lines)
    right = max(r.get("right",.9) for r in lines)
    return project(area,(max(0,left-.01),max(0,lines[0]["y"]-.015),
                         min(1,right+.01),min(1,lines[-1].get("bottom",lines[-1]["y"]+.08)+.02)))


def focus_region(base, rows):
    lines = band(rows)
    if not lines:
        return base
    return project(base,(0,max(0,lines[0]["y"]-.15),1,min(1,lines[-1]["y"]+.2)))


def split_turns(source):
    # Preserve separate speaker turns inside a single OCR frame.
    return re.split(r"\s+(?=(?:\[[^\]]{1,22}\]|[A-Z][a-z]{1,15}:)\s)",source)


def translate_caption(engine,source):
    values=[]
    engine.ids=[]
    for turn in split_turns(source):
        value=engine.translate(turn)
        if value:
            values.append(value)
            if getattr(engine,"journal",None) and getattr(engine,"trace",None):
                engine.ids.append(engine.trace)
    return "\n".join(values)


def display_blocks(rows):
    """Combine adjacent wrapped lines for documents, leave menu choices separate."""
    blocks = []
    for row in sorted(rows,key=lambda r:(r["y"],r["x"])):
        text = row["text"].strip()
        if not text:
            continue
        last = next((block for block in reversed(blocks)
                     if abs(row["x"]-block["x"])<.035),None)
        if last:
            gap = row["y"]-last["bottom"]
            if (abs(row["x"]-last["x"])<.035 and -.003<=gap<.023
                    and (last["line_length"]>=44 or
                         (last["line_length"]>=22 and text[0].islower()
                          and last["text"][-1] not in ".!?:" and " " in text))
                    and len(last["text"])+len(text)<360):
                last.update(text=last["text"]+" "+text,line_length=len(text),
                            bottom=row.get("bottom",row["y"]))
                continue
        blocks.append(dict(text=text,line_length=len(text),x=row["x"],y=row["y"],
                           bottom=row.get("bottom",row["y"])))
    return blocks


def same_screen(before, after):
    return len(before)==len(after) and all(
        a["text"]==b["text"] and abs(a["x"]-b["x"])<.008 and abs(a["y"]-b["y"])<.008
        for a,b in zip(before,after))


def content_kind(source):
    if re.match(r"^(warning|danger|alert|low |caution|error)",source,re.I):
        return "alert"
    if re.match(r"^(find|reach|search|go to|objective|return to|head to)\b",source,re.I):
        return "objective"
    if re.match(r"^(hold|press|tap|use)\b",source,re.I):
        return "tutorial"
    return "note" if len(source)>75 else "label"


def menu_rows(rows):
    labels={"continue","new game","options","extras","quit to desktop","left behind",
            "the last of us","load game","settings","accessibility","chapters","resume"}
    return len({r["text"].strip().casefold() for r in rows if r.get("x",1)<.55}&labels)>=2


def scan_requested(config):
    event=config.get("scan")
    if event and event.is_set():
        event.clear()
        return True
    return False


def screen_scan(config, camera, reader, engine, stop, send, pool, stats):
    """Translate one block at a time while checking the original screen for changes."""
    area = config["guard"][1][2] if config.get("guard") else config["region"]
    active = None
    previous = None
    blocks = []
    output = []
    generation = index = 0
    misses=0
    opened=time.monotonic()
    last_scan = 0
    while not stop.is_set():
        start = time.monotonic()
        if (scan_requested(config) and not config["full"]) or (not config["full"] and not config.get("auto_menu") and start-opened>15):
            return
        image = guarded_grab(config,camera,area,stop)
        if stats:
            stats.observe("capture",start)
        signature = image.convert("L").resize((320,180))
        if (previous is None or start-last_scan>=1.5 or
                ImageStat.Stat(ImageChops.difference(previous,signature)).rms[0]>1.25):
            previous = signature
            last_scan = start
            before = time.monotonic()
            config["stage"]="ocr"
            raw_rows = reader.read(image,config["width"])
            observed(config,image,area,raw_rows,before)
            if config.get("auto_menu"):
                misses=0 if menu_rows(raw_rows) else misses+1
                if misses>=2:
                    return
            current = display_blocks([r for r in raw_rows if not re.search("building shaders",r["text"],re.I)])
            if config.get("guard"):
                current.sort(key=lambda row:row["text"].strip().casefold() not in engine.lookup)
            if stats:
                stats.observe("ocr",before)
            if config.get("journal"):
                config["journal"].event("ocr","layout",kinds=[content_kind(b["text"]) for b in current[:32]],
                                        blocks=len(current),mode="screen")
            if not same_screen(blocks,current):
                generation += 1
                kinds = {}
                blocks = current
                index = 0
                output = []
                links = []
                send([], "Scanning" if blocks else "Waiting")
        while not stop.is_set():
            if active is not None:
                if not active.done():
                    break
                if issued == generation:
                    translated = active.result()
                    if translated:
                        x,y,_,_ = project(area,(row["x"],row["y"],1,1))
                        output.append((translated,x,y))
                        links.append([engine.trace] if getattr(engine,"trace",None) and config.get("journal") else [])
                        kinds[(x,y)] = content_kind(row["text"])
                    if stats:
                        stats.observe("block",submitted)
                    visible = Output(output,detected=submitted)
                    visible.links = links.copy()
                    visible.kinds = kinds.copy()
                    visible.original = row["text"] if translated else ""
                    send(visible,"Scan complete" if index==len(blocks) else "Scanning")
                elif stats:
                    stats.dropped += 1
                    if config.get("journal"):
                        config["journal"].event("overlay","stale_result_discarded","WARNING",ids=[getattr(engine,"trace","")])
                active = None
            if index >= len(blocks):
                break
            issued = generation
            row = blocks[index]
            index += 1
            submitted = time.monotonic()
            engine.ocr = row["text"]
            engine.kind = content_kind(row["text"])
            engine.detected = time.time()-(time.monotonic()-last_scan)
            if config.get("guard") and row["text"].strip().casefold() in engine.lookup:
                from concurrent.futures import Future
                active=Future()
                active.set_result(engine.translate(row["text"],False))
            else:
                active = pool.submit(engine.translate,row["text"],False)
            if config["once"]:
                while not active.done() and not stop.is_set():
                    if config.get("guard"):
                        from game_window import foreground_matches
                        from session import Pause
                        if not foreground_matches(*config["guard"]):
                            active.cancel()
                            raise Pause()
                    stop.wait(.12)
            else:
                wait([active],timeout=.003)
        if config["once"]:
            return
        stop.wait(max(0,1/config["hz"]-(time.monotonic()-start)))


def immediate(engine, source, reset):
    # A blocked model must never delay a reviewed line or a cache hit.
    if not callable(getattr(type(engine),"fork",None)):
        return None
    quick = engine.fork(offline=True)
    quick.journal = None
    quick.ids=[]
    if reset:
        quick.reset_scene()
    results = []
    for turn in split_turns(source):
        value = quick.translate(turn)
        if not value:
            return None
        results.append(value)
    quick.model = engine.model
    quick.journal = engine.journal
    if engine.journal:
        uid=uuid.uuid4().hex
        engine.journal.event("translation","fast_path",source=source,arabic="\n".join(results),id=uid,kind="dialogue",detected=getattr(engine,"detected",None),
                             route=quick.route,context=list(engine.previous))
        quick.ids=[uid]
    return quick, "\n".join(results)


def run(config, stop, send):
    supervise(config,stop,send,cycle)


def cycle(config,stop,send,pool):
    reader = camera = None
    config["stage"]="capture"
    pending = None
    wanted = None
    generation = 0
    last_seen = 0
    stats = config.get("metrics")
    try:
        camera = Capture(config["screen"],accelerated=False) if config.get("guard") else Capture(config["screen"])
        config["stage"]="ocr"
        reader = Reader()
        translator = Translator(config["terms"], config["model"], cpu=config["cpu"],
                                hints=config.get("hints"))
        log = config.get("journal")
        if log is not None:
            translator.journal = log
            if translator.chat is local_chat:
                translator.chat = lambda payload:local_chat(payload,log)
        if config.get("model_name"):
            translator.model_name = config["model_name"]
        if config["model"] and config.get("guard"):
            chat=translator.chat
            def resilient(payload):
                try:
                    if stop.is_set():
                        return ""
                    guard=config.get("memory_guard")
                    if guard:
                        if guard.cpu:
                            payload["options"]["num_gpu"]=0
                        else:
                            payload["options"].pop("num_gpu",None)
                    return chat(payload)
                except (OSError,ValueError,RuntimeError,MemoryError) as exc:
                    if isinstance(exc,MemoryError) and guard:
                        guard.cpu=True
                        guard.high=0
                    code=("memory" if isinstance(exc,MemoryError) else "timeout" if isinstance(exc,TimeoutError)
                          else "connection" if isinstance(exc,OSError) else "model")
                    if log:
                        log.error(code,exc)
                    notify(config,code)
                    return ""
            translator.chat=resilient
        if stats and config["model"]:
            translator.chat = stats.timed_chat(translator.chat)
        if config["full"]:
            return screen_scan(config,camera,reader,translator,stop,send,pool,stats)
        probe_at=0
        emit = send
        def send(rows,status):
            if rows:
                notify(config,"ready")
            if rows and log:
                rows.original = last_text
                rows.links = [getattr(translator,"ids",[])]
            emit(rows,status)
        previous = None
        area = config["region"]
        rescan = 0
        last_text = None
        latest_rect = None
        last_scan = 0
        while not stop.is_set():
            start = time.monotonic()
            forced=scan_requested(config)
            if config.get("guard") and (forced or (start>=probe_at and config.get("auto") and not last_text)):
                probe_at=start+4
                menu=forced
                if not forced:
                    viewport=config["guard"][1][2]
                    strip=project(viewport,(0,.08,.48,.9))
                    check=guarded_grab(config,camera,strip,stop)
                    config["stage"]="ocr"
                    probe=reader.read(check,min(config["width"],1100))
                    menu=menu_rows(probe)
                    if log:
                        log.event("ocr","menu_probe",count=len(probe),matched=menu)
                if menu:
                    notify(config,"menu")
                    screen_scan(dict(config,auto_menu=not forced),camera,reader,translator.fork(),stop,emit,pool,stats)
                    if stop.is_set():
                        return
                    raise Rescan()
            if area != config["region"] and start >= rescan:
                area = config["region"]
                previous = None
            image = guarded_grab(config,camera,area,stop)
            if stats:
                stats.observe("capture",start)
            signature = image.convert("L").resize((320, 96))
            changed = previous is None or start-last_scan>=1.5 or ImageStat.Stat(
                ImageChops.difference(previous, signature)).rms[0] > 1.25
            if changed:
                previous = signature
                last_scan = start
                before = time.monotonic()
                config["stage"]="ocr"
                rows = reader.read(image, config["width"])
                if stats:
                    stats.observe("ocr",before)
                source = caption([r for r in rows if not re.search(r"building shaders|main story\s+\d+\s*%",r["text"],re.I)])
                observed(config,image,area,rows,before,source)
                latest_rect = bounds(area,rows)
                if config.get("auto"):
                    if source and area == config["region"]:
                        area = focus_region(area,rows)
                        rescan = start + 2
                        previous = None
                    elif not source and area != config["region"]:
                        area = config["region"]
                        previous = None
                if source != last_text:
                    last_text = source
                    generation += 1
                    reset = start-last_seen > config.get("hints",{}).get("reset_seconds",20)
                    wanted = (source,reset,start) if source else None
                    send([], "Reading" if source else "Waiting")
                if source:
                    last_seen = start
            if pending and pending.done():
                if active == generation and not stop.is_set():
                    result = pending.result()
                    translator = candidate
                    if not result:
                        if config.get("last_reason") not in ("timeout","model","connection","memory"):
                            notify(config,"rejected")
                        last_text=None
                        previous=None
                        stop.wait(.35)
                    elapsed = round((time.monotonic()-submitted)*1000)
                    if stats:
                        stats.observe("end_to_end",submitted)
                    send(Output([(result,None,None)],latest_rect,submitted) if result else [], f"{elapsed} ms")
                elif stats:
                    stats.dropped += 1
                    if config.get("journal"):
                        config["journal"].event("overlay","stale_result_discarded","WARNING",ids=getattr(candidate,"ids",[]))
                pending = None
            if pending and time.monotonic()-submitted>2:
                notify(config,"late")
            if log and changed:
                log.event("performance","queue",pending=int(pending is not None),waiting=int(wanted is not None))
            if wanted and pending is not None:
                text,reset,seen = wanted
                translator.detected = time.time()-(time.monotonic()-seen)
                quick = immediate(translator,text,reset)
                if quick:
                    translator,result = quick
                    wanted = None
                    if stats:
                        stats.observe("end_to_end",seen)
                    send(Output([(result,None,None)],latest_rect,seen),
                         f"{round((time.monotonic()-seen)*1000)} ms")
            if wanted and pending is None:
                source,reset,submitted = wanted
                if reset:
                    translator.reset_scene()
                wanted = None
                active = generation
                candidate = (translator.fork() if callable(getattr(type(translator),"fork",None))
                             else translator)
                candidate.ocr = "\n".join(line["text"] for line in band(rows)) if log and log.text else None
                candidate.detected = time.time()-(time.monotonic()-submitted)
                pending = pool.submit(translate_caption,candidate,source)
                if config["once"]:
                    result = pending.result()
                    translator = candidate
                    send(Output([(result,None,None)],latest_rect,submitted) if result else [],"Snapshot")
                else:
                    # Immediate dictionary/cache hits avoid a full capture interval.
                    if wait([pending],timeout=.008).done:
                        translator = candidate
                        result = pending.result()
                        if not result:
                            last_text=None
                            previous=None
                            stop.wait(.35)
                        if stats:
                            stats.observe("end_to_end",submitted)
                        if not stop.is_set():
                            send(Output([(result,None,None)],latest_rect,submitted) if result else [],
                                 f"{round((time.monotonic()-submitted)*1000)} ms")
                        pending = None
            if config["once"]:
                return
            # Wake at completion to recheck the newest pixels instead of waiting
            # for the next scheduled interval. No busy polling while idle.
            remaining = max(0, 1/config["hz"] - (time.monotonic()-start))
            if pending and remaining:
                wait([pending],timeout=remaining)
            else:
                stop.wait(remaining)
    finally:
        if pending:
            pending.cancel()
        if reader:
            reader.close()
        if camera:
            camera.close()
