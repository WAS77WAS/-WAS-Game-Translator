from concurrent.futures import ThreadPoolExecutor
import re
import time
from PIL import ImageChops, ImageStat
from capture import Capture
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
        translator = Translator(config["terms"], config["model"], cpu=config["cpu"])
        previous = None
        last_text = None
        while not stop.is_set():
            start = time.monotonic()
            image = camera.grab(config["region"])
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
                            output.append((translated, row["x"], row["y"]))
                            send(output.copy(), "Scanning")
                    send(output, "Scan complete")
                else:
                    source = caption(rows)
                    if source != last_text:
                        last_text = source
                        generation += 1
                        reset = start - last_seen > 20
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
