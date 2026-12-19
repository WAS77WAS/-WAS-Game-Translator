import base64
import io
import json
from pathlib import Path
import subprocess
from PIL import ImageOps


class Reader:
    def __init__(self):
        self.proc = subprocess.Popen(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
             Path(__file__).with_name("ocr.ps1").read_text(encoding="utf-8")],
            creationflags=subprocess.CREATE_NO_WINDOW,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def read(self, frame, width=1600):
        gray = ImageOps.autocontrast(frame.convert("L"))
        # Enlarge small subtitle crops only. Never upscale a whole desktop.
        if gray.height<320 and gray.width<width:
            factor=min(2,width/gray.width)
            gray=gray.resize((round(gray.width*factor),round(gray.height*factor)))
        else:
            gray.thumbnail((width, 2000))
        buffer = io.BytesIO()
        gray.save(buffer, "PNG", compress_level=1)
        self.proc.stdin.write(base64.b64encode(buffer.getvalue()) + b"\n")
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        if not line:
            raise RuntimeError(self.proc.stderr.read().decode(errors="replace")[:400])
        return json.loads(base64.b64decode(line))

    def close(self):
        self.proc.terminate()
        self.proc.communicate()
