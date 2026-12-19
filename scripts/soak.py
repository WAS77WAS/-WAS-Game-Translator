"""Soak the real OCR and scheduler with synthetic frames only. No desktop reads."""
import json
import threading
from unittest.mock import patch
from PIL import Image, ImageDraw, ImageFont
from diagnostics import Metrics
from profiles import PROFILES
from pipeline import run

frames = []
for text in ("Ellie: I'm ready.", "Joel: I'm scared.", "", "Continue", "Where is the station?"):
    image = Image.new("RGB",(1500,330),"black")
    ImageDraw.Draw(image).text((150,70),text,fill="white",font=ImageFont.truetype("arial.ttf",46))
    frames.append(image)

for game,profile in PROFILES.items():
    config = dict(screen=(0,0,2560,1440),region=(0,0,1,1),cpu=True,
                  terms=profile["dictionary"],hints=profile["context"],
                  hz=4,full=False,once=False,model=False,width=1600)
    metrics = config["metrics"] = Metrics(game,config)
    stop = threading.Event()
    timer = threading.Timer(60,stop.set)
    observed = []
    with patch("pipeline.Capture") as camera:
        camera.return_value.grab.side_effect = lambda _: frames[(metrics.frames//4)%len(frames)]
        metrics.thread.start()
        timer.start()
        try:
            run(config,stop,lambda rows,status: observed.extend(x[0] for x in rows))
        finally:
            timer.cancel()
            result = metrics.finish()
    result["outputs"] = len(observed)
    result["distinct"] = len(set(observed))
    print(json.dumps(result),flush=True)
    assert metrics.frames >= 120 and len(set(observed))>=3
