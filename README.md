# WAS Game Translator
Windows 10/11 · WAS77WAS · English to Arabic

First targets are The Last of Us Part I and Part II Remastered on PC. Support is unverified. See PROGRESS.md.

Use 64-bit Python 3.12. Run `py -3.12 -m pip install -r requirements.txt` then `py -3.12 src/capture.py` for a ten-frame primary monitor check. No image files are written. GDI handles multi-display crops.

Install English OCR under Windows language options. Run tests in PowerShell with `$env:PYTHONPATH="src"` and `py -3.12 -m unittest discover -s tests -v`. Windows OCR is the first offline backend. Comparative RapidOCR and PaddleOCR testing is pending.

For open vocabulary install [Ollama](https://ollama.com), run `ollama pull qwen3:4b` once with internet, and keep the local server running. Only OCR text, glossary and up to three previous lines go to 127.0.0.1. Dictionary mode skips unknown lines. Model output can contain errors. Review before relying on it.

Use windowed or borderless display on Windows 10 2004+ or Windows 11. Protected and exclusive fullscreen surfaces may be black. The overlay requires Windows capture exclusion.

With PYTHONPATH set to src, `py -3.12 scripts/desktop_check.py` briefly displays a native test card and checks the translation. Search bands are provisional and can be overridden.

Launch with `py -3.12 src/main.py`. Choose the game and monitor. F9 draws a manual subtitle box while stopped. F6 toggles continuous capture. F7 scans the whole screen once while idle. F8 toggles visibility. F10 toggles subtitles versus full screen while stopped. Check shortcut conflicts before minimizing. Default dictionary mode only handles known phrases. Enable Ollama for dialogue.

Performance presets cap scan loops at 2, 4 or 5 Hz. One worker handles frames sequentially. Full-screen mode processes up to 24 lines per pass. Long notes and dense menus may overlap or be truncated.

The Windows workflow runs tests and builds an unverified folder with PyInstaller. Test artifacts are not stable releases. Use only licensed dependencies. Review PySide6 (LGPL/GPL/commercial), Pillow (HPND), DXcam and bundled libraries before redistribution. No model weights are bundled.

[دليل التشغيل بالعربية](docs/quickstart-ar.md) · [Windows builds](https://github.com/WAS77WAS/WAS-Game-Translator/actions)

Open a successful Windows checks run in Actions and download WAS-unverified-windows. Extract the full folder and launch WAS.exe. No Python install needed for this build. No installer or stable release yet.

The model workflow runs synthetic captions against local Qwen weights on a CPU runner. It never reads the desktop.

The session cache distinguishes previous dialogue. Known speaker labels and common phrases also work offline without model weights.

Run WAS.exe --self-test for a noninteractive OCR and Arabic rendering check. Exit code 0 indicates success. The check uses synthetic data.

DXcam is preferred on a single monitor. GDI copies just the selected pixels, with Pillow as a last fallback.

Live subtitles now use one inference worker with only the latest caption waiting. Slow replies are dropped after a caption changes.

For CPU mode install `ollama pull qwen3:1.7b` once. The default accelerated Ollama path still uses qwen3:4b. Only matching glossary entries enter the prompt.

First launch offers local AI setup after consent. The dialog shows the approximate model size and downloads Ollama if needed. Complete its official wizard. Retry interrupted transfers using Resume. Use Check for updates to query GitHub. English and Arabic controls are selectable.
