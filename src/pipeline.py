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
                        result = translator.translate(source)
                        elapsed = round((time.monotonic()-start)*1000)
                        send([(result,None,None)] if result else [], f"{elapsed} ms")
            if config["once"]:
                return
            stop.wait(max(0, 1/config["hz"] - (time.monotonic()-start)))
    finally:
        if reader:
            reader.close()
        if camera:
            camera.close()
