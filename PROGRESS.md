# Windows verification · WAS Game Translator

**7/16 gates passed (43.75%)**. This measures evidence, not effort or release readiness. Each phase has one local or CI gate and one validation gate inside both target games. Neither title has been tested.

| Phase | Local or CI evidence | Both games |
|---|---|---|
| 1 Capture | PASS · physical Windows crop, 3 resolution calculations | pending |
| 2 OCR | PASS · synthetic English and blank images, desktop card | pending |
| 3 Translation | PASS · three real local model outputs reviewed, one precision correction | pending |
| 4 Overlay | PASS · RTL pixels, native visibility, input transparency and exclusion flags | pending |
| 5 Profiles | PASS · SQLite isolation and panel switching | pending |
| 6 Performance | PASS · measured crop time, duplicate and stale-result tests | pending |
| 7 Screen | PASS · two positioned menu entries with simulated OCR | pending |
| 8 Other games | pending | pending |

## Evidence and limitations

- 15 local tests and Windows desktop card passed. On 2560×1440, 20 grabs of a 1946×432 area averaged 65.65 ms with Pillow and 10.36 ms with GDI. No FPS, GPU or real 4K benchmark. DXcam not verified locally.
- [CPU model run](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49726660866) · warm Qwen3 1.7B with Ollama returned three translations in 1.01, 0.78 and 1.09 seconds on GitHub Linux CPU. The follow-up pronoun and Ellie were correct. Locked lost precision, so a dictionary correction and regression test now distinguish locked and closed. No comprehensive quality or disconnected-network test. Model files require a one-time download. Qwen3 4B timed out on CPU at 15 and 45 seconds. RTX inference untested.
- [Packaged check](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49726660890) · EXE launched with --self-test for synthetic OCR, Arabic lookup and transparent rendering. [Native overlay check](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49726757377) · visibility, hiding and Windows flags passed. Actual pointer behavior, display capture exclusion and borderless games still need live verification.
- Full screen capped at 24 lines. Dense notes may truncate. Automatic subtitle bands provisional. Unknown dictionary entries are skipped. A slow model may miss short lines. No speech recognition.

## Next

Test both games with English subtitles at 1080p, 1440p and 4K. Review timing, names, menus, tutorials, objectives, notes, collectibles and real input. Measure FPS and VRAM. Remaining broader work includes configurable shortcuts, editable glossary, bilingual controls, history, alternate OCR, additional games, optional languages and voice, installer and license review.

Branch remains under review in PR #1. Latest wording fix passed locally. Windows build runs after each code push.

16 local tests passed. Manual review of a426833 found an incorrect raw broken-window translation despite the Arabic script check. Added reviewed entries and separate raw model reporting. Acceptance tests now check expected Arabic words in three synthetic outputs. Unseen sentences remain unreliable. No in-game validation.

17 tests passed. Follow-up gender now follows the immediately preceding reviewed door or window caption. The raw model previously used a masculine pronoun after window. Unknown referents still require model review. No in-game verification.

Packaging milestone. 17 local tests plus desktop card passed. Fresh runner install, shortcut, EXE, removal and portable checks gate each new beta. No game tests.

21 tests including simulated range resume, checksum rejection, installed-model offline detection, GPU memory selection and version ordering. Live installer download not tested locally.

Beta 2 adds first-run consent, GPU-aware defaults, retry and progress per model layer, and manual release checks. Installer uses publisher UI. Live setup still needs verification.

Isolated integration job added for real Ollama download and installation, CPU model pull, cached startup, translation and update lookup. No software installed on the user's device.

23 tests passed. Two title fixtures, browser exclusion, coordinate projection and subtitle focus tested. Matching a visible title selects its display. F9 remains available. Real game titles and cutscenes unverified.

25 tests passed. Model context includes up to three English and Arabic pairs. Suppresses repeated lines, obvious explanations and altered numbers. Semantic accuracy still requires human review.

Real Ollama installer and CPU model download completed in a disposable Windows VM. Cached startup produced Arabic. The test failed writing Arabic to cp1252 output. UTF-8 rerun pending.

26 tests passed. Optional Arabic translation history is off by default and capped at 100 per game. Glossary overrides and shortcut editor added. Native key conflicts roll back changes.

28 local tests passed. 26 place terms, complete objective patterns, custom overrides and word boundary checks. Corrects the observed station/port error without truncating unrecognized instructions. Added installed panel and first-run wizard smoke check.

A fresh Windows job now interrupts the live Ollama installer after 1%, requires HTTP 206 at the exact saved offset and validates the completed digest. Result pending.

Previous verified remote commit: cd30c0f42d2aa9374c8ea75f6f0b4348d49ade0f.
