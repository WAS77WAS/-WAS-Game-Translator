# Progress · Windows PC

Verified checkpoints: 5/16 (31.25%). Each phase has one automated or desktop gate and one in-game gate requiring both titles. This measures validation, not estimated effort.

|Phase|Local gate|Both games|
|---|---|---|
|1|Physical crop and resolution math PASS|untested|
|2|Recognize a synthetic English caption PASS|untested|
|3|Real offline model and Arabic review pending|untested|
|4|Visible RTL and click-through pending|untested|
|5|Profile isolation PASS|untested|
|6|Measured frame and translation suppression PASS|untested|
|7|Positioned menu scan PASS|untested|
|8|Additional game integration pending|untested|

Pillow desktop check at 2560×1440 averaged 70.51 ms/grab (10 crops). DXcam untested. English Windows OCR read one generated caption at the correct location and returned no text on blank input. Dictionary and mocked model requests passed. Ollama and model unavailable here. Real translation quality, latency and hallucination risk remain unverified. Pipeline fixture passed. Local environment lacks Qt. Windows CI passed offscreen panel startup and switching profiles with simulated displays and keys. Actual overlay, click-through, capture exclusion and hotkeys remain unverified. SQLite isolation passed for both games. Desktop test card Continue → متابعة passed using actual capture, OCR and local dictionary. Search bands are provisional. Ten tests passed. Four identical simulated frames caused one OCR call. Mocked repeated dialogue suppressed a second model call. Two simulated menu entries retained coordinates. Actual menu layout, overlapping notes, scene transitions and hardware load unmeasured.

[Windows CI on e939cec](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49723853239) passed the tests, offscreen smoke check, PyInstaller build and artifact upload. No packaged runtime test. Phase 3 real model validation is the next priority, followed by visible overlay checks. Arabic guide available in docs.

No game sessions tested. All in-game gates remain open. Remaining scope includes advanced OCR evaluation, performance on target hardware, optional languages, providers, voice, installer and release testing.

Verified all 25 files against 11f1bcd before edits. Windows desktop check and 10 tests passed again. Synthetic model check queued.

11 tests and desktop check passed. Repeated replies in different contexts no longer share model output. Name matching handles OCR case and curly apostrophes. Local model quality pending CI.

Added offscreen EXE validation for bundled English OCR, Arabic lookup, transparent pixels and two rendered labels. Real desktop click-through still pending.

12 tests and desktop OCR passed. Same 1946×432 region on 2560×1440, two 10-grab desktop runs measured 10.05 and 9.98 ms/grab via GDI. No game FPS claim. Initial Ollama CPU job timed out at 15 s. Retry pending.

13 tests passed including delayed translation with three rapidly changing subtitles. Desktop 20-frame comparison measured Pillow 65.65 ms vs GDI 10.36 ms per grab. Windows packaged self-test passed on a284a55. The 4B CPU test timed out at 45 seconds. Smaller CPU model under evaluation.

14 tests passed. CPU now selects Qwen3 1.7B. Local model retest queued. GPU path keeps 4B. No RTX benchmarks yet.

Added native Windows checks for overlay creation, hiding, display affinity and click-through flags. These do not simulate game input. 14 tests and desktop card passed locally.

Previous verified remote commit: 8ebf19ad692083ff5a573e7ce2c9ca756db9c8af.
