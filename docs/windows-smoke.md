# Windows synthetic caption run

Run scripts/soak.py with Windows English OCR. The harness supplies five generated 1500 × 330 images, including a blank, to the real OCR and caption scheduler. One minute per profile. No game, live capture, graphical panel, overlay or model inference. Capture rate is synthetic and is unrelated to game FPS.

| Profile | Frames | OCR calls | Median OCR | P95 OCR | Outputs | Peak process RAM |
|---|---:|---:|---:|---:|---:|---:|
| Part I | 231 | 58 | 16 ms | 32 ms | 46 | 40.8 MiB |
| Part II Remastered | 232 | 58 | 16 ms | 31 ms | 46 | 41.2 MiB |

The clock has coarse resolution on this machine. Startup peaks reached 671 and 546 ms. Four distinct translations appeared per profile. Main harness CPU medians were 0.09% and 0.08% of the host. RAM and CPU exclude the separate OCR process. NVIDIA values in the adjacent JSON cover the entire first adapter, including unrelated desktop activity. They cannot establish game impact.

The test machine reported an i5-12400F and NVIDIA GeForce RTX 5060, not the requested Ti. Full game FPS and long-session stability remain open. Run the Arabic guide for the actual game.

## Beta 9 and 10 checks on Windows

The same synthetic soak at 4bf871e recorded 234 and 231 frames, 59 and 58 OCR calls, and 47 and 46 outputs for Part I and Part II respectively. Both OCR medians were 16 ms and p95 was 32 ms. Cold peaks were 656 and 469 ms. No local model was loaded. System GPU activity included unrelated work.

At cec58bb, 24 clean image crops passed Windows OCR plus local reviewed translation. Four phrases × two profiles × three sizes. A peripheral 90 FPS counter was excluded in each case. Median time from passing the generated crop to OCR through receiving Arabic was 22.77 ms including the 831.86 ms first call in the sample. This excludes capture, AI and overlay paint. Artificial high-contrast text is easier than moving scenes. These figures are not game delay.

### Reproduction

From the project root with src on PYTHONPATH and the English Windows OCR component, run the following Python fixture.

```python
from PIL import Image,ImageDraw,ImageFont
from recognition import Reader
from pipeline import caption,translate_caption,display_blocks,content_kind
from profiles import PROFILES
from translation import Translator
from time import perf_counter
import json
r=Reader()
try:
 for width,height in ((1920,1080),(2560,1440),(3840,2160)):
  for game,p in PROFILES.items():
   t=Translator(p['dictionary'],False,hints=p['context'])
   for s in ["Ellie: I didn't mean to scare you!", "Joel: I should have listened to her.", "Return to the shelter before sunset.", "Restore default controls"]:
    frame=Image.new("RGB",(width,height//4),"black")
    draw=ImageDraw.Draw(frame)
    draw.text((width//2,height//8),s,fill="white",anchor="mm",font=ImageFont.truetype("arial.ttf",height//23))
    draw.text((width*.93,height*.20),"90 FPS",fill="white",anchor="mm",font=ImageFont.truetype("arial.ttf",height//38))
    start=perf_counter()
    rows=r.read(frame,1600)
    source=caption(rows)
    result=t.translate(source,dialogue=":" in s)
    assert s==source and result
    print(json.dumps([width,game,source,result,round((perf_counter()-start)*1000,2),s==source]))
finally:
 r.close()
```
