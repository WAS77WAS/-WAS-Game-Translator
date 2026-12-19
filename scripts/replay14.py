"""Qt pipeline regression with fake game, camera and OCR. No desktop capture."""
import os, time, tempfile, json, zipfile
os.environ['QT_QPA_PLATFORM']='offscreen'
from pathlib import Path
from unittest.mock import patch
from PIL import Image
from main import Panel, QApplication, QMessageBox
from PySide6.QtCore import QSettings
from dashboard import STYLE
from profiles import GAMES

app=QApplication([])
app.setStyle("Fusion")
app.setStyleSheet(STYLE)
game=None
focus=True
menu=True
class Reader:
    def read(self,*args):
        labels=["OPTIONS","EXTRAS","QUIT TO DESKTOP"] if menu else ["I don't know."]
        return [dict(text=t,x=.06 if menu else .4,right=.25 if menu else .6,y=.2*i+.1,bottom=.2*i+.16) for i,t in enumerate(labels)]
    def close(self):pass
def wait(predicate):
    start=time.monotonic()
    while not predicate():
        app.processEvents()
        time.sleep(.01)
        if time.monotonic()-start>6:
            raise AssertionError((w.status.text(),w.layer and w.layer.rows))
with (tempfile.TemporaryDirectory() as d,
      patch.dict(os.environ,{"LOCALAPPDATA":d}),
      patch("main.Keys"),
      patch("main.monitors",return_value=[(0,0,800,800)]),
      patch("session.monitors",return_value=[(0,0,800,800)]),
      patch("main.detect",side_effect=lambda *_:game),
      patch("session.detect",side_effect=lambda *_:game),
      patch("session.foreground_matches",side_effect=lambda *_:focus),
      patch("telemetry.foreground_matches",side_effect=lambda *_:focus),
      patch("overlay.ctypes"),
      patch("pipeline.Capture") as capture,
      patch("pipeline.Reader",Reader),patch.object(QMessageBox,"question",return_value=QMessageBox.Yes)):

    capture.return_value.grab.return_value=Image.new("L",(450,225),120)
    settings=QSettings(str(Path(d)/"prefs.ini"),QSettings.IniFormat)
    with patch("main.QSettings",return_value=settings):
        w=Panel()
    w.show()
    w.model.setChecked(False)
    w.subtitles.setChecked(True)
    w.set_region(None)
    w.live.click()
    assert w.waiting
    game=(next(iter(GAMES)),0,(0,0,1,1))
    w.record.click()
    w.find_game()
    wait(lambda:w.layer and len(w.layer.rows)>=3)
    assert w.layer.rows[0][0]=="الخيارات"
    focus=False
    wait(lambda:not w.layer.rows)
    menu=False
    focus=True
    wait(lambda:w.layer.rows and w.layer.rows[0][0]=="لا أدري.")

    w.actions[5]()
    w.actions[6]()
    menu=True
    w.actions[1]()
    wait(lambda:len(w.layer.rows)>=3)
    wait(lambda:w.journal.await_paint is None)
    w.cancel()
    wait(lambda:not w.worker)
    assert w.journal
    with patch.object(w,"log_folder",return_value=d),patch.object(w,"saved") as saved:
        w.pack.click()
        wait(lambda:saved.called)
        with zipfile.ZipFile(next(Path(d).glob("WAS-*.zip"))) as z:
            summary=json.loads(z.read('session-summary.json'))
            print(summary['events'])
            assert summary["events"]["paint"] and summary["events"]["unfocused"]
            assert len(json.loads(z.read("marked-issues.json")))==2
    wait(lambda:not w.export_task.isRunning())
    w.close()
