# WAS Game Translator · WAS77WAS

Target Windows 10/11. Prioritize The Last of Us Part I (PC) and The Last of Us Part II Remastered (PC). Neither is verified until actually played with the translator. Keep separate profiles. Develop in order:

1. External screen capture, multiple monitors, physical DPI coordinates and manual regions at 1080p, 1440p and 4K. Prefer DXcam or Windows Graphics Capture with fallback.
2. English OCR, automatic subtitle localization with manual override, preprocessing and accuracy fixtures. Compare RapidOCR and PaddleOCR.
3. Natural offline English to Arabic translation without subscriptions. Respect emotion, previous dialogue, names and game terms. Never generate spoilers or invent lines. Verify model support and licensing.
4. Transparent click-through RTL overlay with wrapping, capture exclusion, adjustable font, color, opacity and position. Configurable conflict-checked F6 start/stop, F7 snapshot, F8 visibility, F9 region, F10 subtitles.
5. Dedicated game profiles with per-game settings, terminology and OS window suggestions.
6. Tune for i5-12400F, RTX 5060 Ti and 32 GB RAM. Bound worker queues, deduplicate frames and text, cache translations, cap capture and OCR rates. Provide CPU fallback and low, balanced and quality modes. Measure actual performance.
7. Menus, objectives, tutorials, notes and collectibles with positioned full-screen translations. Cinematics require visible captions until voice support.
8. Additional games, language detection, Japanese, Chinese and Korean, optional providers and later voice translation.

Use modular Python, PySide6 dark bilingual UI, system tray, SQLite settings, profiles, dictionaries, cache and optional erasable history. Build functional dashboard, live view, profiles, engines, history, dictionary, performance, settings and about. Never fake metrics. Use English code, docs and commits. Provide Arabic and English guides.
No injection, game file or memory access, protection bypass or screenshot uploads. Keep data local by default. Explain optional transfers before opt-in. Use official providers only, secure secrets and never commit keys, environments, large models or generated files.

Verify repository ID 1498729936 before publishing. The confirmed remote is WAS77WAS/WAS-Game-Translator. Check the current name after any rename. Commit and push every meaningful task immediately, verify remote SHA, use feature branches and PRs for major work. Keep main stable. Never force push or delete work without permission. Update PROGRESS.md with tested counts, percentages, known issues, remaining work, previous verified SHA and next task. Update README and CHANGELOG. Report each phase. Separate automated, desktop and real in-game tests. Add Windows CI, unit and integration tests. Release only tested builds with portable executable, installer, scripts, developer docs, test report and third-party notices.

Verify the branch after each push. Create a new Windows test artifact at each stable milestone. Never merge untested changes into main.

For a stable beta, bump src/version.py, keep earlier tags and artifacts, test the installed panel, shortcut, removal and portable app on a separate runner, and publish only when checks pass. Verify the public SHA-256 downloads before changing README links. Use opt-in local engine setup with size disclosure and retry. Only include explicitly licensed, verified weights with notices in the user-requested offline edition. No Python or terminal required for users.

## Scope from beta 6 onward

Only The Last of Us Part I PC and Part II Remastered PC are active. Do not add other games until both are stable and the owner explicitly requests expansion. Keep engine code independent of title data. Store profile, window aliases, glossary, speaker hints and display settings separately per game. Preserve overrides on upgrades.
Use only observed dialogue and non-plot terminology. Preserve speaker, gender when known, emotion, sarcasm, idioms, negation, numbers and names. Never introduce later story facts. Test unseen dialogue, objectives, inventory, crafting, upgrades, tutorials, notices, world text, menus and long notes. Match subtitle timing, expire old results, support optional source masking and manual selection, avoid blocking controls.
Compare local models with identical synthetic fixtures, timings and measured memory before changing defaults. Check available VRAM with CPU fallback. Prioritize the RTX 5060 Ti, i5-12400F and 32 GB without claiming target hardware tests on hosted runners. Maintain privacy-safe local diagnostics including frame pacing and resource observations. Never label capture frequency as game FPS. Keep offline setup, GUI, beta installation and verified download links accessible without shell commands. Follow the original permanent release instructions after every meaningful task.

Keep PR #1 open until stability is demonstrated. Use fresh unseen probes and grade complete Arabic meaning in context, not keywords. Publish source, full outputs, timing, model request counts, failure analysis and test limitations. Keep previously reviewed probes as regression cases. Never equate CPU comparisons or GPU memory samples with GPU inference benchmarks.

Live Diagnostics Mode is opt-in. Separate local dialogue and image consent. Never export full desktop frames, secrets, arbitrary key events or private data automatically. Bound storage and queues, recover interrupted sessions, document unavailable signals. Offer local review before sharing and simple model setup with consent. Never remove weights automatically. Keep evaluation probes out of production rules and prompts.

Beta 12 onward: provide a private managed engine and Arabic first-run preparation, no manual external install. Benchmark replacement engines against equivalent workloads. Keep manual model management in advanced settings. Require consent before downloads and image or dialogue recording. Preserve local state, validate release assets and test recovery, updates and offline startup. Never label residency as evidence of GPU execution. Never merge PR #1.

Keep Translation Quality Monitor local and opt-in. Store unknown reference text as null. Distinguish OCR, raw model output, presentation and reviewed corrections. Never commit imported logs, screenshots or the local issue database. Treat ZIP input as untrusted. Keep post-session model review optional and separate from live inference. Report false positives, misses and coverage without inferring linguistic accuracy from automated flags.

## Beta 14 and later
Keep the Arabic WAS77WAS home screen simple. Start must wait for either supported PC game. Pause capture outside the foreground game and resume safely without stopping a busy engine. Preserve F7 and F11/F12. Keep detailed logging consent separate from translation, even during zero-output sessions. Export locally to Desktop/WAS Logs or the chosen destination. Never commit personal logs, screenshots or captured text. Test attach/detach, first-run setup, lost focus, black frames and menu recovery. Distinguish model name from device requests and measured residency, and submitted rows from actual painting. Keep PR #1 open. Verify public checksums before linking releases.
