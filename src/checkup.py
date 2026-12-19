"""Local checks run without screen capture or network downloads."""
import hashlib
import json
import tempfile
import time
from pathlib import Path
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QMessageBox
from bootstrap import adapter,tags
from diagnostics import residency
from health import deliver
from live_log import Journal
from overlay import Overlay
from performance import prefer_cpu
from private_engine import runtime
from selfcheck import verify
from translation import Translator
from weights import provision
from wizard import Task


def integrity(root):
    files=json.loads((root/"Notices/installed.json").read_bytes())
    if not {"WAS.exe","engine/ollama.exe"}<=files.keys():
        raise ValueError("Inventory")
    for name,digest in files.items():
        path=(root/name).resolve()
        if not path.is_relative_to(root.resolve()):
            raise ValueError("Path")
        with path.open("rb") as f:
            if hashlib.file_digest(f,"sha256").hexdigest()!=digest:
                raise ValueError("File mismatch")
    return len(files)


def inspect_local(folder,game,name,cpu,progress,stop):
    rows=[]
    def test(label,check):
        progress(label,0)
        try:
            result=check()
            rows.append("✓ "+label+"  "+str(result or ""))
            return True
        except Exception as e:
            rows.append("✗ "+label+"  "+type(e).__name__)
            return False

    def storage():
        with tempfile.TemporaryDirectory(dir=folder) as d:
            log=Journal(Path(d)/"Logs",game,"Basic",False)
            log.event("session","waiting")
            log.finish()
            if log.failed:
                raise OSError()
            deliver(log.path,d)

    def probe():
        if name not in (tags() or set()):
            raise ConnectionError()
        return name

    def translate():
        engine=Translator({},cpu=cpu or prefer_cpu(total,free))
        engine.model_name=name
        start=time.monotonic()
        value=engine.translate("I am glad you are here.")
        if not value or engine.route!="AI":
            raise ValueError("Inference")
        return value+" · %d ms"%((time.monotonic()-start)*1000)

    gpu,total,free=adapter()
    rows.append(f"{gpu} · متاح {free} / {total} MiB" if total else "تعذّر قياس ذاكرة البطاقة")
    test("صلاحيات الكتابة وضغط السجلات",storage)
    test("قراءة الإنجليزية ورسم العربية",verify)
    if runtime.private and not test("سلامة ملفات البرنامج والمحرك",lambda:integrity(runtime.base)):
        return "\n".join(rows)
    try:
        if runtime.private and not test("سلامة النموذج",lambda:provision(
                runtime.base,runtime.models,name,lambda *a:None,stop,offline=True)):
            return "\n".join(rows)
        if test("الاتصال بالمحرك المحلي",probe):
            test("الترجمة التجريبية",translate)
            used=residency(name).get("model_vram_MiB")
            rows.append("تعذّر قياس ذاكرة النموذج" if used is None else f"VRAM · {used:.0f} MiB")
    finally:
        runtime.stop()
    return "\n".join(rows)


def begin(panel):
    if panel.worker or panel.waiting or panel.snapshot_open or panel.journal:
        panel.status.setText("أوقف الترجمة والتسجيل قبل الفحص")
        return
    args=panel.folder,panel.game,panel.selected_model(),panel.cpu.isChecked()
    def result(text):
        try:
            view=Overlay(panel.screen(),36,75,75,"#ffffff")
            panel.preview=view
            view.rows=[("اختبار عرض الترجمة العربية",None,None)]
            view.update()
            QTimer.singleShot(4000,view.close)
            text+="\nهل شاهدت النص التجريبي؟ إن لم يظهر جرّب نافذة بلا حدود."
        except Exception as e:
            text+="\n✗ عرض الترجمة  "+type(e).__name__
        if "✗" in text:
            if QMessageBox.question(panel,"WAS",text+"\nهل تريد فتح معالج الإصلاح؟")==QMessageBox.Yes:
                QTimer.singleShot(0,lambda:panel.maintain(True))
        else:
            QMessageBox.information(panel,"WAS",text)
    task=Task(panel,lambda *rest:inspect_local(*args,*rest))
    panel.check_task=task
    task.progress.connect(lambda s,_:panel.status.setText("فحص · "+s))
    task.failed.connect(lambda _:panel.status.setText("تعذّر الفحص. جرّب إصلاح البرنامج."))
    task.result.connect(result)
    panel.setEnabled(False)
    def finish():
        panel.setEnabled(True)
        panel.status.setText("انتهى الفحص")
    task.finished.connect(finish)
    task.start()
