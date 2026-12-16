from concurrent.futures import ThreadPoolExecutor
import re
import time
from PIL import ImageChops, ImageStat
from capture import Capture
from game_window import project
from recognition import Reader
from translation import Translator


def caption(rows):
    # Pick the lowest coherent band of English lines within the search area.
    lines = sorted((r for r in rows if re.search("[a-zA-Z]{2}", r["text"])),
                   key=lambda r: r["y"])
    if not lines:
        return ""
    return " ".join(r["text"] for r in lines[-3:]
                    if lines[-1]["y"] - r["y"] < .25)


def focus_region(base, rows):
    candidates = [r["y"] for r in rows if re.search("[A-Za-z]{2}",r["text"])]
    if not candidates:
        return base
    center = max(candidates)
    return project(base,(0,max(0,center-.31),1,min(1,center+.18)))


def run(config, stop, send):
    reader = camera = None
    pool = ThreadPoolExecutor(max_workers=1)
    pending = None
    wanted = None
    generation = 0
    last_seen = 0
    try:
        camera = Capture(config["screen"])
        reader = Reader()
        translator = Translator(config["terms"], config["model"], cpu=config["cpu"], hints=config.get("hints"))
        previous = None
        area = config["region"]
        rescan = 0
        last_text = None
        while not stop.is_set():
            start = time.monotonic()
            if area != config["region"] and start >= rescan:
                area = config["region"]
                previous = None
            image = camera.grab(area)
            signature = image.convert("L").resize((240, 80))
            changed = previous is None or ImageStat.Stat(
                ImageChops.difference(previous, signature)).rms[0] > 1.5
            if changed:
                previous = signature
                rows = reader.read(image, config["width"])
                if config["full"]:
                    output = []
                    for row in rows[:24]:
                        if stop.is_set():
                            return
                        translated = translator.translate(row["text"], False)
                        if translated:
                            x,y,_,_ = project(area,(row["x"], row["y"],1,1))
                            output.append((translated,x,y))
                            send(output.copy(), "Scanning")
                    send(output, "Scan complete")
                else:
                    source = caption(rows)
                    if config.get("auto"):
                        if source and area == config["region"]:
                            area = focus_region(area,rows)
                            rescan = start + 2
                            previous = None
                        elif not source and area != config["region"]:
                            area = config["region"]
                            previous = None
                            continue
                    if source != last_text:
                        last_text = source
                        generation += 1
                        reset = start - last_seen > config.get("hints",{}).get("reset_seconds",20)
                        wanted = (source, reset) if source else None
                        send([], "Reading" if source else "Waiting")
                    if source:
                        last_seen = start
            # Keep one active inference and only the latest unsubmitted caption.
            if pending and pending.done():
                output = pending.result()
                if active == generation and not stop.is_set():
                    elapsed = round((time.monotonic()-submitted)*1000)
                    send([(output,None,None)] if output else [], f"{elapsed} ms")
                pending = None
            if wanted and pending is None:
                source, reset = wanted
                if reset:
                    translator.reset_scene()
                wanted = None
                submitted = time.monotonic()
                active = generation
                pending = pool.submit(translator.translate, source)
                if config["once"]:
                    output = pending.result()
                    send([(output,None,None)] if output else [], "Snapshot")
            if config["once"]:
                return
            stop.wait(max(0, 1/config["hz"] - (time.monotonic()-start)))
    finally:
        pool.shutdown(wait=False, cancel_futures=True)
        if reader:
            reader.close()
        if camera:
            camera.close()
