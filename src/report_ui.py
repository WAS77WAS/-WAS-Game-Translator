"""User-controlled diagnostics, review and local export."""
import json
import os
import shutil
from PySide6.QtCore import Qt,QTimer
from PySide6.QtWidgets import (QDialog,QVBoxLayout,QGridLayout,QComboBox,QCheckBox,
                               QLabel,QPushButton,QMessageBox,QInputDialog)
from live_log import Journal,sessions,read_events,write_json,collect,redact


class Reports(QDialog):
    def __init__(self,p):
        super().__init__(p)
        self.p = p
        tr = p.pick
        self.root = p.folder/"Logs"
        self.root.mkdir(exist_ok=True)
        self.setWindowTitle(tr("Diagnostics & Bug Reports","التشخيص وبلاغات الأخطاء"))
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(tr("Live Diagnostics Mode","وضع التشخيص المباشر")))
        self.level = QComboBox()
        self.level.addItems(["Basic","Detailed","Developer"])
        layout.addWidget(self.level)
        privacy = QLabel(tr("Local sessions. Review text and crops before sharing. Other apps may overlap the game.",
                            "تُحفظ الجلسات محليًا. راجع النصوص والصور قبل المشاركة فقد تظهر نوافذ فوق اللعبة."))
        privacy.setWordWrap(True)
        layout.addWidget(privacy)
        self.text = QCheckBox(tr("Allow local dialogue, OCR and Arabic text","أوافق على حفظ النصوص والحوار والترجمة محليًا"))
        self.photo = QCheckBox(tr("Allow marked subtitle crops only (Developer)","أوافق على صور منطقة الحوار عند وضع علامة فقط (Developer)"))
        for box in (self.text,self.photo):
            layout.addWidget(box)
        from PySide6.QtWidgets import QSpinBox,QFormLayout
        fps_form = QFormLayout()
        self.before,self.during = QSpinBox(),QSpinBox()
        for label,box in [(tr("Manual FPS before","FPS قبل التشغيل يدويًا"),self.before),
                          (tr("Manual FPS during","FPS أثناء التشغيل يدويًا"),self.during)]:
            box.setRange(0,999)
            box.setSpecialValueText("—")
            fps_form.addRow(label,box)
        layout.addLayout(fps_form)
        self.remember = QCheckBox(tr("Use these permissions on automatic game start",
                                     "تذكر هذه الموافقات عند تشغيل اللعبة تلقائيًا"))
        layout.addWidget(self.remember)
        self.files = QComboBox()
        self.files.currentIndexChanged.connect(lambda _: (self.before.setValue(0),self.during.setValue(0)))
        layout.addWidget(self.files)
        self.notice = QLabel()
        self.notice.setTextFormat(Qt.PlainText)
        self.notice.setWordWrap(True)
        layout.addWidget(self.notice)
        grid = QGridLayout()
        layout.addLayout(grid)
        for i,(en,ar,fn) in enumerate([
            ("Start logging","بدء التسجيل",self.begin),
            ("Stop logging","إيقاف التسجيل",self.stop),
            ("Mark translation error","تحديد خطأ ترجمة",lambda:p.mark("translation_error")),
            ("Mark general issue","تحديد مشكلة عامة",lambda:p.mark("general")),
            ("Review / correct","مراجعة وتصحيح",self.review),
            ("Analyze Session","تحليل جلسة اللعب",self.export),
            ("Optional local AI review","مراجعة محلية بالذكاء الاصطناعي",self.deep),
            ("Collect all logs","جمع كل السجلات",self.pack),
            ("Export diagnostic report","تصدير تقرير التشخيص",self.export),
            ("Open logs folder","فتح مجلد السجلات",lambda:os.startfile(self.root)),
            ("Clear logs","حذف السجلات",self.clear),
            ("Close","إغلاق",self.accept)]):
            btn = QPushButton(tr(en,ar))
            btn.clicked.connect(lambda checked=False,f=fn:self.safe(f))
            grid.addWidget(btn,i//2,i%2)
        self.refresh()
        self.restore()

    def restore(self):
        prefs=self.p.prefs
        if prefs.value("autoLog",False,type=bool):
            self.remember.setChecked(True)
            self.level.setCurrentText(prefs.value("logLevel","Basic"))
            self.text.setChecked(prefs.value("logText",False,type=bool))
            self.photo.setChecked(prefs.value("logPhoto",False,type=bool))

    def safe(self,fn):
        try:
            fn()
        except Exception as exc:
            if self.p.journal:
                self.p.journal.error("report",exc)
            self.notice.setText(self.p.pick("Error · ","خطأ · ")+type(exc).__name__)

    def refresh(self):
        self.files.clear()
        for folder in sessions(self.root):
            self.files.addItem(folder.name,str(folder))
        self.notice.setText(self.p.pick("Active" if self.p.journal else "Local only. Check before sharing.",
                                        "التسجيل نشط" if self.p.journal else "محلي فقط. راجع الملف قبل مشاركته."))

    def begin(self):
        p = self.p
        if p.worker or p.journal:
            return
        level = self.level.currentText()
        if level!="Basic" and not self.text.isChecked():
            self.notice.setText(p.pick("Consent required for text","يلزم الإذن بحفظ النصوص"))
            return
        if self.photo.isChecked() and level!="Developer":
            self.notice.setText(p.pick("Images require Developer","يتطلب حفظ الصور مستوى Developer"))
            return
        p.journal = Journal(self.root,p.game,level,self.text.isChecked(),self.photo.isChecked())
        p.prefs.setValue("autoLog",self.remember.isChecked())
        p.prefs.setValue("logLevel",level)
        p.prefs.setValue("logText",self.text.isChecked() and level!="Basic")
        p.prefs.setValue("logPhoto",self.photo.isChecked() and level=="Developer")
        p.labels()
        p.status.setText(p.pick("Diagnostics active · start translation","التشخيص نشط · ابدأ الترجمة"))
        p.games.setEnabled(False)
        self.accept()

    def stop(self):
        if self.p.worker and self.p.journal:
            self.p.end_log()
            self.accept()
        else:
            self.p.end_log()
            self.refresh()

    def selected(self):
        from pathlib import Path
        if self.p.journal or self.p.worker or not self.files.currentData():
            self.notice.setText(self.p.pick("Stop first or select a recorded session","أوقف التسجيل واختر جلسة مسجلة"))
            return None
        return Path(self.files.currentData())

    def review(self):
        folder = self.selected()
        if not folder:
            return
        issues = [v for v in read_events(folder) if v["channel"]=="issue"]
        if not issues:
            self.notice.setText(self.p.pick("No marks","لا توجد علامات"))
            return
        names = [str(i+1)+" · "+v["event"] for i,v in enumerate(issues)]
        title,ok = QInputDialog.getItem(self,"WAS",self.p.pick("Issue","المشكلة"),names,0,False)
        if not ok:
            return
        issue = issues[names.index(title)]
        row = issue["snapshot"].get("display") or issue["snapshot"].get("previous_display") or issue["snapshot"].get("translation",{})
        previous = issue["snapshot"].get("previous_display")
        if previous and previous is not row:
            labels=[self.p.pick("Current","الحالية"),self.p.pick("Previous","السابقة")]
            choice,ok=QInputDialog.getItem(self,"WAS",self.p.pick("Subtitle","الترجمة"),labels,0,False)
            if not ok:
                return
            if choice==labels[1]:
                row=previous
        arabic = row.get("arabic","")
        if isinstance(arabic,list):
            arabic = " / ".join(arabic)
        path = folder/"reviews.json"
        notes = json.loads(path.read_text(encoding="utf8")) if path.exists() else {}
        message = self.p.pick("Correction or description (saved locally)","التصحيح أو الوصف (يُحفظ محليًا)")
        value,ok = QInputDialog.getMultiLineText(self,"WAS",
            "\n".join([row.get("source",""),arabic,message]),notes.get(issue["id"],""))
        if ok:
            notes[issue["id"]] = redact(value)
            notes[issue["id"]+"-target"] = row.get("ids",[])
            write_json(path,notes)
            self.notice.setText(self.p.pick("Saved. Collect again.","تم الحفظ. اجمع السجلات مجددًا."))

    def manual(self):
        before,during = self.before.value(),self.during.value()
        if before and during:
            return dict(before=before,during=during,source="manual",
                        change_percent=round(100*(during-before)/before,1))

    def pack(self):
        folder = self.selected()
        if folder:
            path = collect(folder,self.manual())
            self.notice.setText(path.name)
            os.startfile(folder)

    def deep(self):
        folder=self.selected()
        if not folder:
            return
        tr=self.p.pick
        if QMessageBox.question(self,"WAS",tr(
            "Review retained texts on this PC? Close the game first. Results may be wrong.",
            "مراجعة النصوص المحفوظة محليًا؟ أغلق اللعبة أولًا. قد يخطئ النموذج في التقييم."))!=QMessageBox.Yes:
            return
        from session_review import review
        from wizard import Task
        from PySide6.QtWidgets import QProgressBar
        panel=self.p
        model=panel.selected_model()

        class Progress(QDialog):
            def reject(dialog):
                if dialog.task.isRunning():
                    dialog.task.stop.set()
                else:
                    super().reject()

        dlg=Progress(self)
        dlg.panel=panel
        layout=QVBoxLayout(dlg)
        bar=QProgressBar()
        layout.addWidget(bar)
        cancel=QPushButton(tr("Stop after this item","إيقاف بعد الجملة الحالية"))
        cancel.clicked.connect(dlg.reject)
        layout.addWidget(cancel)
        dlg.task=Task(dlg,lambda report,stop:review(folder,model,report,stop))
        dlg.task.progress.connect(lambda phase,n:bar.setValue(n))
        dlg.task.result.connect(lambda n:self.notice.setText(tr("Reviewed locally · ","تمت المراجعة محليًا · ")+n))
        dlg.task.failed.connect(lambda error:self.notice.setText(tr(
            "Review interrupted. Use Detailed with consent and a prepared local Qwen model.",
            "تعذرت المراجعة. تأكد من تفعيل التسجيل التفصيلي بموافقة وتجهيز نموذج Qwen محلي.")))
        dlg.task.finished.connect(dlg.accept)
        dlg.task.start()
        dlg.exec()

    def export(self):
        import zipfile
        folder = self.selected()
        if folder:
            with zipfile.ZipFile(collect(folder,self.manual())) as z:
                (folder/"report.html").write_bytes(z.read("report.html"))
            os.startfile(folder/"report.html")

    def clear(self):
        if self.p.journal or self.p.worker:
            return
        if QMessageBox.question(self,"WAS",self.p.pick("Delete all local sessions and ZIPs?",
                "حذف جميع الجلسات المحلية والملفات المضغوطة؟"))==QMessageBox.Yes:
            for folder in sessions(self.root):
                shutil.rmtree(folder)
            self.refresh()
