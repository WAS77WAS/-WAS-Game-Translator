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
            self.failed.emit(type(error).__name__+" "+str(error)[:130])


class Wizard(QDialog):
    def __init__(self, panel):
        super().__init__(panel)
        self.panel = panel
        self.task = None
        self.cpu = panel.cpu.isChecked()
        self.ar = panel.ar
        self.setMinimumWidth(410)
        self.setWindowTitle(self.tr2("Local translation","الترجمة المحلية"))
        layout = QVBoxLayout(self)
        name,size = bootstrap.MODELS[self.cpu]
        info = self.tr2(
            f"Use {name} · about {size}. If missing, WAS also downloads and opens the official Ollama installer from GitHub. The wizard asks before installing. Internet is needed for setup only. No screen content is uploaded. You can skip and use the limited dictionary.",
            f"النموذج {name} بحجم تقريبي {size}. إذا لم يكن Ollama مثبتًا، سيُنزّل البرنامج مثبّته الرسمي من GitHub ويفتحه لتأكيد التثبيت. يحتاج الإعداد إلى الإنترنت مرة واحدة. لا تُرفع صور الشاشة. يمكنك الاكتفاء بالقاموس المحدود.")
        label = QLabel(info)
        label.setWordWrap(True)
        layout.addWidget(label)
        self.status = QLabel(panel.device)
        self.status.setWordWrap(True)
        self.status.setTextFormat(Qt.PlainText)
        layout.addWidget(self.status)
        self.bar = QProgressBar()
        self.bar.setValue(0)
        layout.addWidget(self.bar)
        self.go = QPushButton(self.tr2("Agree and set up","أوافق وابدأ الإعداد"))
        self.go.clicked.connect(self.start)
        layout.addWidget(self.go)
        self.skip = QPushButton(self.tr2("Later","لاحقًا"))
        self.skip.clicked.connect(self.reject)
        layout.addWidget(self.skip)

    def tr2(self,en,ar):
        return ar if self.ar else en

    def start(self):
        self.skip.setText(self.tr2("Pause","إيقاف مؤقت"))
        self.go.setEnabled(False)
        self.update_status("check",-1)
        self.task = Task(self,lambda report,stop:
                         bootstrap.setup(self.panel.folder,self.cpu,report,stop))
        self.task.progress.connect(self.update_status)
        self.task.failed.connect(self.error)
        self.task.finished.connect(self.finish_task)
        self.task.start()

    def update_status(self,phase,value):
        self.phase = phase
        states = {"check":("Checking…","جارٍ التحقق…"),
                  "install":("Finish the Ollama installer","أكمل خطوات مثبّت Ollama"),
                  "download":("Ollama download","تنزيل Ollama"),
                  "layer":("Current model layer","الجزء الحالي من النموذج"),
                  "ready":("Ready offline","جاهز دون إنترنت")}
        self.bar.setRange(0,100 if value >= 0 else 0)
        self.bar.setValue(max(0,value))
        self.status.setText(self.tr2(*states[phase]))

    def error(self,message):
        self.phase = "error"
        self.status.setText(self.tr2("Setup paused. ","توقف الإعداد. ")+message)

    def finish_task(self):
        if self.phase == "ready":
            self.panel.model.setChecked(True)
            self.panel.save()
            self.accept()
            return
        self.go.setEnabled(True)
        self.go.setText(self.tr2("Resume","استكمال"))
        self.skip.setEnabled(True)
        self.skip.setText(self.tr2("Close","إغلاق"))

    def reject(self):
        if self.task and self.task.isRunning():
            self.task.stop.set()
            self.skip.setEnabled(False)
            self.status.setText(self.tr2("Finishing current step…","بانتظار انتهاء الخطوة الحالية…"))
            return
        super().reject()


def check_updates(panel):
    panel.update_button.setEnabled(False)
    panel.updater = Task(panel,lambda report,stop: bootstrap.updates())
    def result(tag):
        if tag:
            if QMessageBox.question(panel,"WAS",tag+" · "+panel.pick(
                    "Open download page?","فتح صفحة التنزيل؟")) == QMessageBox.Yes:
                webbrowser.open("https://github.com/"+bootstrap.REPO+"/releases/tag/"+tag)
        else:
            panel.status.setText(panel.pick("Up to date","لديك أحدث إصدار"))
    panel.updater.result.connect(result)
    panel.updater.failed.connect(lambda error: panel.status.setText(
        panel.pick("Update check unavailable","تعذّر التحقق من التحديثات")))
    panel.updater.finished.connect(lambda: panel.update_button.setEnabled(True))
    panel.updater.start()
