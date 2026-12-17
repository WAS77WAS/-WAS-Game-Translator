# WAS Game Translator

[![Download Windows Setup](https://img.shields.io/badge/Download-Windows%20Setup-008865?style=for-the-badge&logo=windows)](https://github.com/WAS77WAS/WAS-Game-Translator/releases/download/v0.2.0-beta.13/WAS-Game-Translator-Setup.exe) [![Download Portable](https://img.shields.io/badge/Download-Portable%20ZIP-2851a3?style=for-the-badge)](https://github.com/WAS77WAS/WAS-Game-Translator/releases/download/v0.2.0-beta.13/WAS-Game-Translator-Portable.zip)

**[Download Setup.exe](https://github.com/WAS77WAS/WAS-Game-Translator/releases/download/v0.2.0-beta.13/WAS-Game-Translator-Setup.exe)** · [Full Offline + Qwen3 1.7B](https://github.com/WAS77WAS/WAS-Game-Translator/releases/download/v0.2.0-beta.13/WAS-Game-Translator-Full-Offline.exe) · [Portable ZIP](https://github.com/WAS77WAS/WAS-Game-Translator/releases/download/v0.2.0-beta.13/WAS-Game-Translator-Portable.zip) · [SHA-256](https://github.com/WAS77WAS/WAS-Game-Translator/releases/download/v0.2.0-beta.13/SHA256SUMS.txt) · [All releases](https://github.com/WAS77WAS/WAS-Game-Translator/releases)

Windows x64 · Beta 0.2.0-beta.13 · English to Arabic · WAS77WAS

[دليل التثبيت والتجربة بالعربية](https://github.com/WAS77WAS/WAS-Game-Translator/blob/feat/tlou-live/docs/quickstart-ar.md) · [Source](https://github.com/WAS77WAS/WAS-Game-Translator/tree/feat/tlou-live) · [Test evidence](https://github.com/WAS77WAS/WAS-Game-Translator/blob/feat/tlou-live/PROGRESS.md) · [Third-party notices](https://github.com/WAS77WAS/WAS-Game-Translator/blob/feat/tlou-live/THIRD_PARTY.md)

[Arabic meaning tests and all 160 outputs](https://github.com/WAS77WAS/WAS-Game-Translator/blob/feat/tlou-live/docs/meaning-review.md) · [Windows package verification](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/50014350660)

[Fresh offline model evaluation](https://github.com/WAS77WAS/WAS-Game-Translator/blob/feat/tlou-live/docs/fresh-review.md) · [Live diagnostics guide بالعربية](https://github.com/WAS77WAS/WAS-Game-Translator/blob/feat/tlou-live/docs/quickstart-ar.md)

## التشغيل الأول

اختر ملفًا واحدًا فقط. النسخة العادية **Setup** تتضمن المحرك وتحتاج الإنترنت عند تنزيل النموذج لأول مرة. اختر **Full Offline** إذا أردت النموذج ضمن المثبّت. يوفّر **Portable** المحرك دون تثبيت.

افتح البرنامج واضغط **تجهيز الترجمة** ثم **أوافق وأبدأ التجهيز** وانتظر **جاهز للعب**. فعّل الترجمة الإنجليزية في اللعبة، واختر نافذة بلا حدود، واضغط **F6** لبدء الترجمة أو إيقافها.

## Start playing

1. Run Setup and open the desktop shortcut. Alternatively extract the entire portable ZIP and open WAS.exe. Neither route requires Python or a terminal.
2. Select Prepare translation and approve local preparation. The private Ollama engine is included. Setup and Portable can download about 1.4 or 2.5 GB once. Full Offline includes the smaller model. Keep the app data folder to reuse verified weights. Wait for Ready to Play.
3. Enable English subtitles in a window or borderless game. Select Part I or Part II Remastered and the display if detection misses. Click Start translation. Press F6 to stop.

The two The Last of Us PC titles are priority targets. **Neither has been verified in-game.** This unsigned beta needs English Windows OCR and modern Windows 10 (2004+) or 11. Use Advanced settings for manual model selection, updates and repair. Checksum verification confirms file integrity, not publisher identity.

| Default | Action |
|---|---|
| F6 | Start or stop |
| F7 | Scan the detected game window once while idle |
| F8 | Toggle overlay visibility |
| F9 | Drag a replacement subtitle region while stopped |
| F10 | Switch between captions and screen translation while stopped |

## Performance check

Enable Measure next session, run a dialogue with F6, stop with F6 and save WAS-Diagnostics.json. No pictures or OCR text are included. Optional game FPS values come from your own counter. CPU and RAM cover the main process only. GPU metrics include other apps. [Model comparison](https://github.com/WAS77WAS/WAS-Game-Translator/blob/feat/tlou-live/docs/model-comparison.md).

## Translation Quality Monitor

لرصد الترجمات اختر **Detailed** ووافق على حفظ النصوص محليًا قبل اللعب. اضغط **F11** عند ملاحظة خطأ. بعد الإيقاف اختر **تحليل جلسة اللعب** ثم **جمع كل السجلات**. راجع الأرشيف قبل مشاركته.

[500 synthetic inputs and model results](https://github.com/WAS77WAS/WAS-Game-Translator/blob/feat/tlou-live/docs/beta13-evaluation.md) · [Diagnostic replay](https://github.com/WAS77WAS/WAS-Game-Translator/blob/feat/tlou-live/docs/triage.md) · [Known issues](https://github.com/WAS77WAS/WAS-Game-Translator/blob/feat/tlou-live/KNOWN-ISSUES.md)

## Live Diagnostics Mode

Use the main logging button for Basic or open Diagnostics & Bug Reports under Advanced before translation. Basic excludes dialogue. Detailed requires local text consent. Developer optionally saves marked subtitle crops with separate consent. Start logging, then press F6 in a detected game. Mark translation errors with F11 or general issues with F12. Remap conflicts in preferences. Stop with F6, review corrections and choose Collect All Logs to create a local ZIP for the selected session. Review sensitive content before sharing. No automatic upload.

The AI Model Manager tests a real local response before activation. TranslateGemma 4B is optional and single-turn. Review [Gemma terms](https://gemma.ai/resources/terms/) before downloading. No final model is selected.

## Data and limits

Capture stays in memory unless marked crops are enabled. Only text, a relevant glossary and up to three dialogue pairs go to local Ollama. No paid API. The game must be in focus. Other windows drawn above it can appear in a capture. Optional local history keeps up to 100 translated entries per game. Configuration remains on the PC after uninstalling. Uninstalling removes the bundled runtime and keeps the model store. An existing system Ollama installation stays independent.

Use the glossary editor for names or recurring phrases. The local model can miss nuance, produce wrong words or omit short dialogue. Automatic scanning reads visible captions only. Dense screens can still misread or overlap. Overflow cycles every nine seconds. No speech translation yet. Never inject into games, edit game data or bypass protected capture.

## Developer checks

Use Windows x64 with Python 3.12, English OCR and dependencies in requirements.txt. The development tree can use DXcam. Release builds use native GDI and Pillow. The [Windows workflow](.github/workflows/windows.yml) tests, packages and publishes versioned betas after verification on a second runner. A release is never overwritten.

```powershell
py -3.12 -m pip install -r requirements.txt
$env:PYTHONPATH="src"
py -3.12 -m unittest discover -s tests -v
py -3.12 scripts/desktop_check.py
py -3.12 src/main.py
```

Use `WAS.exe --self-test` to test the packaged OCR and rendering path with synthetic data. The interactive first launch is also tested offscreen using `--startup-check`. Neither mode captures gameplay.
