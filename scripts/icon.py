"""Draw the WAS mark at build time for Windows shells and the installer."""
from PIL import Image,ImageDraw
from pathlib import Path


def build(path):
    tile=Image.new("RGBA",(256,256))
    draw=ImageDraw.Draw(tile)
    draw.rounded_rectangle((4,4,251,251),radius=49,fill="#0b0b0e",outline="#d01232",width=10)
    draw.polygon([(28,69),(64,69),(89,152),(117,91),(139,91),(167,152),
                  (192,69),(228,69),(185,196),(155,196),(128,141),
                  (101,196),(71,196)],fill="white")
    draw.polygon([(87,49),(169,49),(157,73),(99,73)],fill="#ef2442")
    tile.save(path,sizes=[(s,s) for s in (16,24,32,48,64,128,256)])


if __name__=="__main__":
    build(Path("WAS.ico"))
