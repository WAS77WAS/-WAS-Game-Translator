"""Exercise the control panel without capturing or displaying the desktop."""
import os
import tempfile
from unittest.mock import patch
from PySide6.QtWidgets import QApplication
from main import Panel

app = QApplication([])
with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {"LOCALAPPDATA": folder}):
    with patch("main.Keys") as keys, patch("main.monitors",return_value=[(0,0,1920,1080)]):
        keys.return_value.failed = []
        window = Panel()
        window.show()
        app.processEvents()
        from wizard import Wizard
        from unittest.mock import Mock
        before = window.ar
        window.language.click()
        assert window.ar != before
        assert not window.fields.isVisible() and window.games.isVisible()
        window.more.click()
        assert window.fields.isVisible()
        simple=Wizard(window,True)
        assert simple.combo.isHidden()
        simple.reject()
        wizard = Wizard(window)
        assert "GB" in " ".join(label.text() for label in wizard.findChildren(type(window.status)))
        wizard.reject()
        from report_ui import Reports
        reports = Reports(window)
        reports.level.setCurrentIndex(1)
        reports.begin()
        assert window.journal is None
        reports.text.setChecked(True)
        reports.begin()
        window.mark("general")
        reports.stop()
        assert not window.journal and reports.files.count()>=1
        assert len(window.numbers)==7
        reports.reject()
        window.language.click()
        from PySide6.QtCore import QTimer
        from PySide6.QtWidgets import QDialogButtonBox
        def save_options():
            dialog = app.activeModalWidget()
            dialog.findChild(QDialogButtonBox).button(QDialogButtonBox.Save).click()
        QTimer.singleShot(80, save_options)
        QTimer.singleShot(1500, lambda: app.activeModalWidget() and app.activeModalWidget().reject())
        window.advanced.click()
        window.mask.setChecked(True)
        window.diagnostics.setChecked(True)
        assert window.fps_before.isVisible()
        window.size.setValue(55)
        window.games.setCurrentIndex(1)
        assert window.size.value() == 38 and not window.mask.isChecked()
        window.games.setCurrentIndex(0)
        assert window.size.value() == 55 and window.mask.isChecked()
        window.close()
        app.processEvents()
