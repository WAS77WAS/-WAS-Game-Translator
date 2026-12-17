import threading
import webbrowser
from PySide6.QtCore import QThread, Signal, Qt
from PySide6.QtWidgets import (QDialog,QLabel,QProgressBar,QPushButton,
                               QVBoxLayout,QMessageBox)
import bootstrap


class Task(QThread):
    progress = Signal(str,int)
    failed = Signal(str)
    result = Signal(str)

    def __init__(self, parent, job):
        super().__init__(parent)
        self.job = job
        self.stop = threading.Event()

    def run(self):
        try:
            value = self.job(self.progress.emit,self.stop)
            self.result.emit(value or "")
        except Exception as error:
            parent = self.parent()
            panel = getattr(parent,"panel",parent)
            if getattr(panel,"journal",None):
                panel.journal.error("setup_or_network",error)
            self.failed.emit(type(error).__name__+" "+str(error)[:130])


class Wizard(QDialog):
    def __init__(self,panel,simple=False,repair=False):
        super().__init__(panel)
        from PySide6.QtWidgets import QComboBox,QGridLayout
        from model_manager import CATALOG,MODELS
        self.panel = panel
        self.simple = simple
        self.repair = repair
        self.task = None
        self.ar = panel.ar
        self.tr2 = panel.pick
        self.setWindowTitle(self.tr2("AI Model Manager","إدارة نماذج الذكاء الاصطناعي"))
        layout = QVBoxLayout(self)
        gpu,total,free = bootstrap.adapter()
        self.best = MODELS[bootstrap.prefer_cpu(total,free)][0]
        self.combo = QComboBox()
        for name,size in CATALOG.items():
            self.combo.addItem(f"{name} · {size}",name)
        self.combo.setCurrentIndex(self.combo.findData(panel.selected_model()))
        self.info = QLabel()
        self.info.setWordWrap(True)
        self.status = QLabel()
        self.status.setTextFormat(Qt.PlainText)
        self.status.setWordWrap(True)
        self.bar = QProgressBar()
        self.rate = QLabel()
        layout.addWidget(QLabel(self.tr2("Recommended · ","الموصى به · ")+self.best))
        layout.addWidget(QLabel(gpu+(f" · VRAM {free}/{total} MiB "+self.tr2("free","متاحة") if total else "")))
        for w in (self.combo,self.info,self.status,self.bar,self.rate):
            layout.addWidget(w)
        self.setMinimumWidth(470)
        grid = QGridLayout()
        layout.addLayout(grid)
        self.buttons = {}
        for i,(action,en,ar) in enumerate([
                ("best","Download recommended model","تنزيل النموذج الموصى به"),
                ("download","Download model","تنزيل النموذج"),
                ("activate","Activate model","تفعيل النموذج"),
                ("test","Test model","اختبار النموذج"),
                ("pause","Pause download","إيقاف التنزيل مؤقتًا"),
                ("resume","Resume download","استكمال التنزيل"),
                ("retry","Retry download","إعادة محاولة التنزيل"),
                ("repair","Repair model","إصلاح النموذج"),
                ("remove","Remove model","حذف النموذج"),
                ("close","Close","إغلاق")]):
            b = QPushButton(self.tr2(en,ar))
            b.clicked.connect(lambda checked=False,a=action:self.start(a))
            self.buttons[action] = b
            grid.addWidget(b,i//2,i%2)
        self.buttons["pause"].setEnabled(False)
        self.combo.currentIndexChanged.connect(self.refresh)
        if simple:
            import hardware
            from weights import location
            from private_engine import runtime
            present = {name for name in CATALOG if location(runtime.models,name).exists()}
            self.best = panel.selected_model() if repair else hardware.choose(hardware.inspect(),present)
            self.combo.setCurrentIndex(self.combo.findData(self.best))
            self.combo.hide()
            self.setWindowTitle(self.tr2("Prepare translation","تجهيز الترجمة"))
            for key,b in self.buttons.items():
                b.setVisible(key in ("download","close","pause"))
            self.buttons["download"].setText(self.tr2("Agree and prepare","أوافق وأبدأ التجهيز"))
        self.refresh()

    def refresh(self):
        from model_manager import CATALOG,DIRECT,MODELS
        name = self.combo.currentData()
        size = CATALOG[name]
        try:
            from private_engine import runtime
            from weights import location
            present = location(runtime.models,name).exists() if runtime.private else name in (bootstrap.tags() or set())
        except Exception:
            present = False
        active = name==self.panel.selected_model() and self.panel.model.isChecked() and present
        self.status.setText(self.tr2("Active","مفعّل") if active else
            self.tr2("Installed","مثبّت") if present else self.tr2("Not installed or engine offline","غير مثبّت أو المحرك غير متاح"))
        route = "CPU" if name==MODELS[True][0] else "GPU / CPU"
        self.info.setText(f"{route} · "+self.tr2(
            f"Download and estimated weight storage {size}. Allow extra disk and runtime memory for Ollama and context. Actual memory varies.",
            f"التنزيل ومساحة الأوزان التقديرية {size}. يلزم حيز إضافي للمحرك والسياق. تختلف الذاكرة الفعلية.")+
            (self.tr2(" Experimental. Single line only, no previous turns."," تجريبي. يترجم الجملة دون الحوار السابق.") if name==DIRECT else ""))

        if self.simple:
            import shutil
            free = shutil.disk_usage(self.panel.folder).free/1e9
            self.status.setText(self.tr2("Available space","المساحة المتاحة")+f" · {free:.1f} GB")
            self.info.setText(self.tr2(
                f"WAS will check existing files, download only missing or damaged translation data (up to about {size}) and test a local translation. No extra installer.",
                f"سيتحقق البرنامج من الملفات ويحمّل الناقص أو التالف فقط بحجم يصل إلى نحو {size}، ثم يختبر الترجمة على جهازك. لا تحتاج إلى تثبيت أي برنامج آخر."))

    def start(self,action):
        if action=="close":
            return self.reject()
        if action=="pause":
            if self.task:
                self.task.stop.set()
                self.status.setText(self.tr2("Stopping after current step","بانتظار انتهاء الخطوة الحالية"))
            return
        if action=="best":
            self.combo.setCurrentIndex(self.combo.findData(self.best))
            action="download"
        if action in ("retry","resume"):
            action="download"
        self.name = self.combo.currentData()
        if self.simple and self.repair:
            action="repair"
        if not self.simple and action in ("download","repair","remove"):
            ask = self.tr2("Remove these private weights?","حذف أوزان النموذج الخاصة بالبرنامج؟") if action=="remove" else self.tr2(
                "Allow downloading the selected model? Old models will be kept.",
                "هل توافق على تنزيل النموذج؟ ستبقى النماذج السابقة.")
            if QMessageBox.question(self,"WAS",self.combo.currentText()+"\n"+ask)!=QMessageBox.Yes:
                return
        self.action = action
        self.combo.setEnabled(False)
        for key,b in self.buttons.items():
            b.setEnabled(key=="pause" and action in ("download","repair"))
        self.rate.clear()
        self.update_status("preparing",-1)
        self.task = Task(self,lambda report,stop: bootstrap.remove_model(self.name)
            if action=="remove" else bootstrap.prepare(self.panel.folder,self.name,report,stop,action))
        self.task.progress.connect(self.update_status)
        self.task.result.connect(self.success)
        self.task.failed.connect(self.failure)
        self.task.finished.connect(self.done_task)
        self.task.start()

    def update_status(self,phase,value):
        if phase.startswith("compute:"):
            activity=phase.split(":")[1]
            self.panel.compute_note=(self.tr2("GPU compute observed","رُصد نشاط حسابي للبطاقة")
                if activity.isdigit() and int(activity)>0 else self.tr2("GPU unconfirmed","لم يُثبت استخدام البطاقة"))
            if value>=0:
                self.panel.compute_note+=f" · VRAM {value} MiB"
            return
        if phase.startswith("bytes:"):
            done,total,bps,eta,free=map(int,phase.split(":")[1:])
            self.rate.setText(f"{done/1e6:.1f} / {total/1e6:.1f} MB  ·  {bps/1e6:.1f} MB/s  ·  "+
                              (f"{eta//60}:{eta%60:02d}" if eta>=0 else "…")+
                              self.tr2(" remaining"," متبقٍ")+f"  ·  {free/1e9:.1f} GB "+self.tr2("free","متاحة"))
            phase="layer"
        if phase=="speed":
            self.rate.setText(f"{value/1024:.2f} MiB/s")
            return
        labels = {"preparing":("Preparing model","تجهيز النموذج"),
                  "download":("Downloading Ollama","تنزيل Ollama"),
                  "install":("Finish Ollama installation","أكمل تثبيت Ollama"),
                  "layer":("Preparing model files","تجهيز ملفات الترجمة"),
                  "testing":("Testing model","اختبار النموذج"),
                  "tested":("Test completed","اكتمل الاختبار")}
        self.bar.setRange(0,100 if value>=0 else 0)
        self.bar.setValue(max(0,value))
        self.status.setText(self.tr2(*labels[phase]))

    def failure(self,message):
        self.bar.setRange(0,100)
        self.status.setText(self.tr2("Setup interrupted. Check space and connection, then resume.",
                            "توقف التجهيز. تحقق من المساحة والاتصال ثم اضغط استكمال."))
        self.buttons["download"].setText(self.tr2("Resume","استكمال"))

    def success(self,value):
        from model_manager import MODELS,DIRECT
        self.bar.setRange(0,100)
        if self.action=="remove":
            if self.panel.selected_model()==self.name:
                self.panel.model.setChecked(False)
                self.panel.save()
            self.refresh()
        elif self.action=="test":
            self.status.setText(self.tr2("Sample · ","عينة · ")+value)
        elif not self.task.stop.is_set():
            self.panel.cpu.setChecked(self.name==MODELS[True][0])
            self.panel.direct = self.name==DIRECT
            self.panel.model.setChecked(True)
            self.panel.save()
            self.panel.labels()
            self.activated = True

    def done_task(self):
        if getattr(self,"activated",False):
            self.accept()
            return
        self.combo.setEnabled(True)
        for key,b in self.buttons.items():
            b.setEnabled(key!="pause")

    def reject(self):
        if self.task and self.task.isRunning():
            self.task.stop.set()
            return
        super().reject()


def check_updates(panel,automatic=False):
    if panel.worker or (panel.updater and panel.updater.isRunning()):
        return
    panel.updater=Task(panel,lambda report,stop:bootstrap.updates())
    def result(tag):
        if tag:
            panel.new_tag=tag
            panel.update_button.show()
            panel.update_button.setText(panel.pick("Install update ","تثبيت تحديث ")+tag)
        elif not automatic:
            panel.status.setText(panel.pick("Up to date","لديك أحدث إصدار"))
    panel.updater.result.connect(result)
    if not automatic:
        panel.updater.failed.connect(lambda error:panel.status.setText(panel.pick(
            "Could not check for updates","تعذّر التحقق من التحديثات")))
    panel.updater.start()


class Maintenance(QDialog):
    def __init__(self,panel,tag):
        super().__init__(panel)
        self.panel=panel
        self.setWindowTitle(panel.pick("Verify and repair","فحص الملفات وإصلاحها"))
        layout=QVBoxLayout(self)
        self.label=QLabel(panel.pick("Checking local files…","جارٍ فحص الملفات…"))
        self.bar=QProgressBar()
        self.bar.setRange(0,0)
        layout.addWidget(self.label)
        layout.addWidget(self.bar)
        self.target=None
        from maintenance import stage
        from private_engine import runtime
        self.task=Task(self,lambda report,stop:stage(runtime.base,panel.folder,tag,report,stop))
        self.task.progress.connect(self.progress)
        self.task.result.connect(self.ready)
        self.task.failed.connect(self.fail)
        self.task.finished.connect(self.complete)
        self.task.start()

    def ready(self,target):
        self.target=target

    def progress(self,phase,pct):
        self.bar.setRange(0,100)
        self.bar.setValue(pct)
        self.label.setText(self.panel.pick("Downloading changed files","تنزيل الملفات المتغيرة"))

    def fail(self,message):
        self.panel.status.setText(self.panel.pick("Repair unavailable. Check connection and free space.",
                                                "تعذّر إصلاح الملفات. تحقق من الاتصال والمساحة المتاحة."))

    def complete(self):
        if self.target is not None:
            self.accept()
        else:
            self.reject()

    def reject(self):
        if self.task.isRunning():
            self.task.stop.set()
            return
        super().reject()
