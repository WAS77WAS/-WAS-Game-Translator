# WAS Game Translator
Windows 10/11 · WAS77WAS · English to Arabic

First targets are The Last of Us Part I and Part II Remastered on PC. Support is unverified. See PROGRESS.md.

Use 64-bit Python 3.12. Run `py -3.12 -m pip install -r requirements.txt` then `py -3.12 src/capture.py` for a ten-frame primary monitor check. No image files are written. Pillow is the multi-display fallback.

Install English OCR under Windows language options. Run tests in PowerShell with `$env:PYTHONPATH="src"` and `py -3.12 -m unittest discover -s tests -v`. Windows OCR is the first offline backend. Comparative RapidOCR and PaddleOCR testing is pending.
