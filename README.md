# WAS Game Translator

[![Download Windows Setup](https://img.shields.io/badge/Download-Windows%20Setup-c40c2b?style=for-the-badge&logo=windows)](https://github.com/WAS77WAS/WAS-Game-Translator/releases/download/v0.2.0-beta.15/WAS-Game-Translator-Setup.exe) [![Download Portable](https://img.shields.io/badge/Download-Portable%20ZIP-212127?style=for-the-badge)](https://github.com/WAS77WAS/WAS-Game-Translator/releases/download/v0.2.0-beta.15/WAS-Game-Translator-Portable.zip)

**[Download Setup.exe](https://github.com/WAS77WAS/WAS-Game-Translator/releases/download/v0.2.0-beta.15/WAS-Game-Translator-Setup.exe)** · [Full Offline + Qwen3 1.7B](https://github.com/WAS77WAS/WAS-Game-Translator/releases/download/v0.2.0-beta.15/WAS-Game-Translator-Full-Offline.exe) · [Portable ZIP](https://github.com/WAS77WAS/WAS-Game-Translator/releases/download/v0.2.0-beta.15/WAS-Game-Translator-Portable.zip) · [SHA-256](https://github.com/WAS77WAS/WAS-Game-Translator/releases/download/v0.2.0-beta.15/SHA256SUMS.txt) · [All releases](https://github.com/WAS77WAS/WAS-Game-Translator/releases)

Windows x64 · Beta 0.2.0-beta.15 · English to Arabic · WAS77WAS

[دليل التثبيت والتجربة بالعربية](https://github.com/WAS77WAS/WAS-Game-Translator/blob/feat/tlou-live/docs/quickstart-ar.md) · [Source](https://github.com/WAS77WAS/WAS-Game-Translator/tree/feat/tlou-live) · [Test evidence](https://github.com/WAS77WAS/WAS-Game-Translator/blob/feat/tlou-live/PROGRESS.md) · [Third-party notices](https://github.com/WAS77WAS/WAS-Game-Translator/blob/feat/tlou-live/THIRD_PARTY.md)

[Arabic meaning tests and all 160 outputs](https://github.com/WAS77WAS/WAS-Game-Translator/blob/feat/tlou-live/docs/meaning-review.md) · [Windows package verification](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/50479638071)

[Fresh offline model evaluation](https://github.com/WAS77WAS/WAS-Game-Translator/blob/feat/tlou-live/docs/fresh-review.md) · [Live diagnostics guide بالعربية](https://github.com/WAS77WAS/WAS-Game-Translator/blob/feat/tlou-live/docs/quickstart-ar.md)

## التشغيل الأول

اختر ملفًا واحدًا فقط. النسخة العادية **Setup** تتضمن المحرك وتحتاج الإنترنت عند تنزيل النموذج لأول مرة. اختر **Full Offline** إذا أردت النموذج ضمن المثبّت. يوفّر **Portable** المحرك دون تثبيت.

اضغط **تشغيل الترجمة** ووافق على التجهيز الأول عند الحاجة. انتظر عبارة **بانتظار تشغيل اللعبة** ثم شغّل أحد الجزأين وفعّل النصوص الإنجليزية. استخدم نافذة بلا حدود. يتوقف الالتقاط عند مغادرة اللعبة ويستأنف عند العودة. إن فاتتك قائمة فاضغط **F7** داخل اللعبة.

## Start playing

1. Run Setup and open the desktop shortcut. Alternatively extract the entire portable ZIP and open WAS.exe. Neither route requires Python or a terminal.
2. Click Start translation. Approve first-time local preparation if prompted. Setup and Portable may download about 1.4 or 2.5 GB once. Full Offline includes the smaller model. Keep the app data folder to reuse weights.
3. Start Part I or Part II Remastered with English subtitles. Use borderless windowed mode. Return focus to the game to resume. Stop from the dashboard or with F6.

The two The Last of Us PC titles are priority targets. **Neither has been verified in-game.** This unsigned beta needs English Windows OCR and modern Windows 10 (2004+) or 11. Use Advanced settings for manual model selection, updates and repair. Checksum verification confirms file integrity, not publisher identity.

| Default | Action |
|---|---|
| F6 | Start or stop |
| F7 | Scan once when idle or temporarily scan the game during translation |
| F8 | Toggle overlay visibility |
| F9 | Drag a replacement subtitle region while stopped |
| F10 | Switch between captions and screen translation while stopped |

## Performance check

Enable Measure next session, run a dialogue with F6, stop with F6 and save WAS-Diagnostics.json. No pictures or OCR text are included. Optional game FPS values come from your own counter. CPU and RAM cover the main process only. GPU metrics include other apps. [Model comparison](https://github.com/WAS77WAS/WAS-Game-Translator/blob/feat/tlou-live/docs/model-comparison.md).

## Translation Quality Monitor

اضغط **بدء تسجيل الأخطاء** ووافق على حفظ النصوص محليًا. استخدم **F11** لتمييز خطأ ترجمة و**F12** لأي مشكلة أخرى. اختر **إنهاء التسجيل وجمع اللوقز**. ستجد ملف ZIP في **WAS Logs** على سطح المكتب افتراضيًا. راجعه قبل إرساله. لا يُرفع شيء تلقائيًا.

[500 synthetic inputs and model results](https://github.com/WAS77WAS/WAS-Game-Translator/blob/feat/tlou-live/docs/beta13-evaluation.md) · [Diagnostic replay](https://github.com/WAS77WAS/WAS-Game-Translator/blob/feat/tlou-live/docs/triage.md) · [Known issues](https://github.com/WAS77WAS/WAS-Game-Translator/blob/feat/tlou-live/KNOWN-ISSUES.md)

## Live Diagnostics Mode

Start logging requests permission for local Detailed text recording each session. It works before game detection and during translation. Finish and collect logs saves a local ZIP even with zero translations. Settings includes the destination, system check and advanced reports. Basic excludes dialogue. Developer optionally saves marked subtitle crops with separate consent. Review before sharing.

The AI Model Manager tests a real local response before activation. TranslateGemma 4B is optional and single-turn. Review [Gemma terms](https://gemma.ai/resources/terms/) before downloading. No final model is selected.

## Data and limits

Capture stays in memory unless marked crops are enabled. Only text, a relevant glossary and up to three dialogue pairs go to local Ollama. No paid API. The game must be in focus. Other windows drawn above it can appear in a capture. Optional local history keeps up to 100 translated entries per game. Configuration remains on the PC after uninstalling. Uninstalling removes the bundled runtime and keeps the model store. An existing system Ollama installation stays independent.

Use the glossary editor for names or recurring phrases. The local model can miss nuance, produce wrong words or omit short dialogue. Automatic scanning reads visible captions and probes for common game menus. Dense screens can still misread or overlap. Overflow cycles every nine seconds. No speech translation yet. Never inject into games, edit game data or bypass protected capture.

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
