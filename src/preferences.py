"""Profile editor. All changes stay local."""
from PySide6.QtWidgets import (QDialog, QDialogButtonBox, QFormLayout, QLineEdit,
    QCheckBox, QComboBox, QPushButton, QPlainTextEdit, QTabWidget, QVBoxLayout,
    QMessageBox, QWidget)
from controls import Keys
from profiles import parse_terms


def edit(panel):
    pick = panel.pick
    dialog = QDialog(panel)
    dialog.resize(480,410)
    dialog.setWindowTitle(panel.game)
    layout = QVBoxLayout(dialog)
    tabs = QTabWidget()
    layout.addWidget(tabs)
    terms = QPlainTextEdit()
    terms.setPlainText("\n".join(f"{k} = {v}" for k,v in panel.terms.items()))
    tabs.addTab(terms,pick("Glossary · English = Arabic","القاموس · الإنجليزية = العربية"))
    shortcuts = QWidget()
    form = QFormLayout(shortcuts)
    choices = []
    for i,label in enumerate([pick("Start / stop","تشغيل وإيقاف"),pick("Scan","مسح الشاشة"),
                              pick("Visibility","إظهار وإخفاء"),pick("Region","تحديد المنطقة"),
                              pick("Subtitle mode","وضع الحوار"),pick("Translation error","خطأ ترجمة"),pick("General issue","مشكلة عامة")]):
        combo = QComboBox()
        combo.addItems([f"F{x}" for x in range(1,13)])
        combo.setCurrentIndex(panel.numbers[i]-1)
        choices.append(combo)
        form.addRow(label,combo)
    tabs.addTab(shortcuts,pick("Shortcuts","الاختصارات"))
    page = QWidget()
    log = QVBoxLayout(page)
    enabled = QCheckBox(pick("Save last 100 translations locally","حفظ آخر 100 ترجمة محليًا"))
    enabled.setChecked(panel.keep)
    log.addWidget(enabled)
    history = QPlainTextEdit()
    history.setReadOnly(True)
    history.setPlainText("\n\n".join(panel.store.history(panel.game)))
    log.addWidget(history)
    clear = QPushButton(pick("Clear saved translations","مسح الترجمات المحفوظة"))
    def erase():
        if QMessageBox.question(dialog,"WAS",pick("Clear history?","مسح السجل؟")) == QMessageBox.Yes:
            panel.store.clear(panel.game)
            history.clear()
    clear.clicked.connect(erase)
    log.addWidget(clear)
    tabs.addTab(page,pick("History","السجل"))
    buttons = QDialogButtonBox(QDialogButtonBox.Save|QDialogButtonBox.Cancel)
    buttons.button(QDialogButtonBox.Save).setText(pick("Save","حفظ"))
    buttons.button(QDialogButtonBox.Cancel).setText(pick("Cancel","إلغاء"))
    layout.addWidget(buttons)
    buttons.rejected.connect(dialog.reject)
    def apply():
        try:
            mapping = parse_terms(terms.toPlainText())
        except ValueError as error:
            QMessageBox.warning(dialog,"WAS",pick("Invalid glossary line ","خطأ في السطر ")+str(error))
            return
        numbers = [c.currentIndex()+1 for c in choices]
        if len(set(numbers)) != len(numbers):
            QMessageBox.warning(dialog,"WAS",pick("Choose unique keys","اختر مفاتيح مختلفة"))
            return
        if numbers != panel.numbers:
            panel.keys.close()
            trial = Keys(panel,panel.actions,numbers)
            if trial.failed:
                trial.close()
                panel.keys = Keys(panel,panel.actions,panel.numbers)
                QMessageBox.warning(dialog,"WAS",pick("Unavailable: ","غير متاح: ")+", ".join(trial.failed))
                return
            panel.keys = trial
            panel.numbers = numbers
            panel.prefs.setValue("keys",",".join(map(str,numbers)))
        panel.terms = mapping
        panel.keep = enabled.isChecked()
        panel.save()
        panel.labels()
        dialog.accept()
    buttons.accepted.connect(apply)
    dialog.exec()
