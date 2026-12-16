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
        window.size.setValue(55)
        window.games.setCurrentIndex(1)
        assert window.size.value() == 38
        window.games.setCurrentIndex(0)
        assert window.size.value() == 55
        window.close()
        app.processEvents()
