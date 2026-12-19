# WAS Game Translator verification roadmap

Only The Last of Us Part I and Part II Remastered on PC are active. No new title work or merge of PR 1 without explicit owner approval.

## Beta 14 acceptance
Verify both games with English captions, automatic menus and F7, repeated Alt+Tab, resolution changes and game restarts. Compare foreground FPS and inference latency before and after shader compilation. Verify overlays visually against the local ZIP timeline. Check zero-output reporting and conservative device selection on hardware before marking the game gates complete.

## Implemented, with limited evidence

- External capture guarded by title, client bounds and focus. OCR uses the Windows English pack. Native transparent RTL rendering, automatic and manual regions, separate game dictionaries and bounded context.
- Integrated private engine, resumable layers, model reuse, CPU fallback, automated preparation, offline installer, portable package, changed-file update and repair.
- Opt-in local event logging, F11 and F12, grouped review signals, post-play Qwen classification, ZIP export and offline triage replay. See [diagnostic workflow](docs/triage.md).
- [CPU comparison and monitor probes](docs/beta13-evaluation.md). These are development results.

## Next verification work

1. For each title, verify exact game detection, loss of focus, DPI and display changes. Check automatic and manual regions, cinematic speaker changes, long notes and dense inventory pages at 1080p, 1440p and 4K. Report missed captions and wrong context separately.
2. Measure cold and warm inference on the named RTX 5060 Ti and record compute activity for the owned runner PID. Compare the same scene with and without logging and overlay using an independent frame-time counter. Sample 1% lows, RAM, VRAM and dropped frames over a long run.
3. Collect consented evidence only. Reproduce errors locally, then create independently authored regression cases with human-reviewed meaning and acceptable variants. Maintain a fresh blind split for new model decisions. Assess the post-session classifier separately from the fast checker.
4. Exercise physical clean Windows, no-network cold startup, interrupted disk writes, multi-monitor switches, upgrade across packages and emergency repair without a launchable app. Investigate code signing and verify all licenses again before changing bundled binaries.
5. Compare additional OCR approaches under identical crops and real-time constraints. Improve paragraph segmentation, subtitle timing and title-specific terminology from reviewed examples. Preserve the trusted English reference only when supplied.
