# Windows beta verification · WAS Game Translator

## Beta 15 · current status

[Download](https://github.com/WAS77WAS/WAS-Game-Translator/releases/tag/v0.2.0-beta.15) · [Windows checks](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/50479638071) · [CPU smoke test](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/50479638079)

Windows passed all 92 tests and the simulated player replay through rendering and ZIP export. Installed, portable and offline checks passed. Public downloads matched the published SHA-256 list. No in-game, game FPS or hardware GPU inference claim. The historical matrix remains 16/26.

[Beta 14 public upgrade and repair](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/50479209642) passed from Beta 13 with six files and 3,426,687 compressed bytes. Verified rollback, selective repair, relaunch and user state preservation. The 1.7B CPU reviewer missed eight of ten seeded errors. In eight new two-line scenes, two responses copied a previous character's turn. Those cases are now regressions. The follow-up removes speaker labels from target history, blocks long copied turns and adds constrained patterns for regret, tense, fear, references, sarcasm and idioms. New generalization remains unproven.

## Beta 14 · verified

[Release](https://github.com/WAS77WAS/WAS-Game-Translator/releases/tag/v0.2.0-beta.14) · [Windows verification](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/50477852177) · [Arabic instructions](docs/quickstart-ar.md)

- 89/89 Windows tests passed. Packaged English OCR and RTL drawing, native click-through attributes, interrupted weight transfer, local inference and recovery after forced process termination passed. Setup, shortcut, uninstall, Full Offline, reinstallation preserving the model and Portable passed on a separate Windows runner with Python and external Ollama off PATH. This is not a physical clean Windows or game test.
- 5,000 paced attempts per logging mode with zero dropped log events. Median call times for the synthetic phrase workload were 9.1 µs without a journal, 40.8 µs Basic and 38.9 µs Detailed. These measurements exclude gameplay, OCR and AI inference.
- Linux Qt offscreen replay with mocked camera, English readings and game focus covered automatic menu, paused capture, restored caption, F7, F11/F12 and exported ZIP. Another 600-second simulated run processed 6,519 frames and 424 outputs with 30 focus losses and 29 returns before stop during the final pause. No dropped journal events or ZIP CRC failures.
- Continue validating language quality. A [CPU sample](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/50477717454) showed a raw 1.7B mistranslation of a broken window. The reviewed route produced the correct phrase and feminine reference. No rating for unseen dialogue from this sample.
- The earlier 16/26 verification matrix remains unchanged. Open gates include real game display, GPU compute and FPS, prolonged gameplay, independent linguistic review and physical Windows testing. No personal player data is included.

## Beta 13 · previous checks

[Download](https://github.com/WAS77WAS/WAS-Game-Translator/releases/tag/v0.2.0-beta.13) · [Verified Windows publication](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/50014350660) · [Evaluation](docs/beta13-evaluation.md) · [Local triage](docs/triage.md) · [Roadmap](ROADMAP.md) · [Known issues](KNOWN-ISSUES.md)

81/81 automated Windows tests passed locally and in CI. Separate Windows installation, desktop shortcut, uninstall, private model recovery, portable and offline checks passed. Three public binaries and the update index matched SHA-256 on re-download. The diagnostic stress run retained 5,000 attempts per logging mode under paced load. The fast detector missed 3/10 seeded problems and flagged 3/10 controls. CPU evaluation used 500 synthetic inputs per model and a 25-source meaning sample. No general translation accuracy claim.

The original verification matrix remains 16/26 (61.54%). Actual game acceptance, target GPU compute and FPS, physical clean Windows and independent human evaluation remain open.

## Beta 12 · previous checks

[Download](https://github.com/WAS77WAS/WAS-Game-Translator/releases/tag/v0.2.0-beta.12) · [Windows checks](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49973912619) · [Arabic guide](docs/quickstart-ar.md) · [Engine measurements](docs/runtime.md)

73 Windows tests passed. A second hosted runner started with empty model stores and no Python or Ollama on the app PATH. Setup, shortcut, packaged OCR, startup, removal, offline installation, repeated local CPU inference, process recovery, reinstallation without replacing weights and portable startup passed. The registered uninstaller changed from unins000 to unins001. All three public binaries and the update index matched SHA-256 after downloading.

Historical acceptance stays at 16/26 (61.54%). Neither game, target GPU, FPS, a retail Windows image without developer tools, a fully disconnected host nor a real version-to-version upgrade has been verified. An earlier smoke response in 49973667231 produced the awkward «أنا سعيد أن أنت هنا.» for “I am glad you are here.” The release run returned «أنا سعيد أنك هنا.» Natural wording also includes «يسعدني أنك هنا.» Track grammar separately from successful engine recovery.

## Beta 11 · previous checks

[Download](https://github.com/WAS77WAS/WAS-Game-Translator/releases/tag/v0.2.0-beta.11) · [Windows checks](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49795727996) · [Arabic guide](docs/quickstart-ar.md) · [Model comparison](docs/fresh-review.md) · [Synthetic session](docs/windows-smoke.md)

Only Part I and Part II Remastered are in scope. 66 Windows tests passed, including opt-in logging, privacy filters and abrupt exit recovery. The installer and portable package passed on a separate hosted runner. Both public assets were downloaded again and matched SHA-256. Beta 9 and 10 both passed Windows installation, shortcut, packaged checks, uninstall and public download verification. See [Beta 9](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49772050751) and [Beta 10](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49772833671). Beta 7 and beta 8 both passed clean-target installation, shortcut, startup, uninstall, portable launch and independent SHA-256 checks. Beta 8 tested offscreen rendering and masking at 1920×1080, 2560×1440 and 3840×2160. These checks are not in-game tests. The historical 26 gates below have not changed. The new work improves tested components without counting extra desktop tests as game acceptance.

| System | Implementation |
|---|---|
| Profile loader and title matching | src/profiles.py and src/game_window.py load two src/games directories. Each contains profile, context, display and dictionary JSON. |
| Capture and OCR | src/capture.py, src/recognition.py, src/ocr.ps1 |
| Dialogue and translation | src/context_engine.py, src/arabic_patterns.py, src/translation.py |
| Presentation and scheduling | src/overlay.py and src/pipeline.py |
| Resources and private reports | src/performance.py, src/diagnostics.py |
| Local models, setup and updates | src/model_manager.py, src/bootstrap.py, src/update_manager.py |

## Interpreting the numbers

The original 16 checks cover eight development phases, each with a separate game gate. **7/16 passed (43.75%)**. Both PC games still need live tests. Installation was added separately, so it cannot change the original denominator. Do not infer total product completion from either percentage.

| Original phase | Local or CI evidence | Both titles |
|---|---|---|
| 1 Capture | PASS · physical Windows crop, 3 resolution calculations | pending |
| 2 OCR | PASS · synthetic English, blank frames and desktop card | pending |
| 3 Translation | PASS · limited real CPU output review with corrections | pending |
| 4 Overlay | PASS · RTL pixels, native visibility and Windows flags | pending |
| 5 Profiles | PASS · SQLite isolation, title fixtures and panel switching | pending |
| 6 Performance | PASS · timed crops, duplicate and stale-result tests | pending |
| 7 Screen | PASS · two positioned simulated menu entries | pending |
| 8 Additional games | deferred by owner | pending |

## Windows delivery

| Additional verification | Result |
|---|---|
| Build a standalone installer | PASS |
| Install into a fresh per-user target on a second Windows runner, check desktop shortcut and uninstall | PASS |
| Extract portable archive and launch packaged self-test | PASS |
| Publish both to a versioned GitHub prerelease | PASS |
| Download both from public URLs and verify SHA-256 | PASS |
| Install official Ollama and pull local CPU weights on Windows | PASS |
| Reuse installed model without bootstrap downloads and return Arabic | PASS |
| Query available releases | PASS |
| Resume an interrupted official installer download | PASS · restarted after 20 MiB with HTTP 206 and digest verification |
| Physical RTX 5060 Ti and no-network cold launch | pending · GPU memory recommendation tested with fixtures |

**9/10 added checks passed (90%). Combined evidence is 16/26 (61.54%).** No weighted forecast of project effort. The installation VM is a fresh hosted runner with preinstalled developer tools, not a retail Windows machine without any software. No Python installation step is run on the second VM. The packaged checks run offscreen.

## Measurements and limitations

- [Offline regression](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49772834114) passed. The 40-case comparison shows ongoing failures on unseen lines and idioms. No final model decision or target GPU inference measurement.
- Historical Beta 8 measurements from 39 local tests and desktop card passed. At 2560×1440, 20 grabs of a 1946×432 area averaged 65.65 ms with Pillow and 10.36 ms with GDI. No FPS, GPU, full 4K or in-game benchmark. Release builds use GDI with Pillow fallback.
- [Windows setup integration](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49741004639) downloaded the official installer asset, checked its GitHub digest, ran the installer unattended and downloaded Qwen3 1.7B. The cached test disabled bootstrap downloads, not the machine network. Manual publisher prompts remain untested. The application checks the SHA-256 digest, not Authenticode.
- [Model evidence](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49740183812) includes raw model errors. Locked versus closed, broken window, door/window gender and station/port were corrected with reviewed rules. Unknown expressions still need human review. Earlier Qwen3 4B CPU runs timed out at 15 and 45 seconds. Hardware routing is advisory and cannot guarantee GPU use.
- [Installer and portable](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49741004651) include separate packaging, installation and public verification steps. Builds are unsigned. Earlier releases stay available.
- Full scan groups text, invalidates outdated blocks and paginates overflow. Dense notes may still be misread. Protected and exclusive fullscreen surfaces may be blank. Manual F9 override available. No audio translation.
- Localized controls, custom glossary, editable shortcuts, opt-in history, device selection and automatic region search shipped. Diagnostic errors can still use English.

## Open work

Use [the Arabic game test](docs/quickstart-ar.md) separately for each PC title. Check caption timing, real click-through, scene changes, window titles, in-game text coverage and FPS/VRAM at 1080p, 1440p and 4K. Test offline restarts and interrupted downloads. Validate translation on more unseen dialogue and review competing OCR engines. Other planned areas include system tray, broader language support, voice, optional cloud providers, more games and a signed stable release.

## Earlier checks and development log

Beta 5 (cd30c0f) passed standalone setup, desktop shortcut, installed startup, uninstall and portable self-tests. Both public download hashes matched. Only the verified README was changed on main. [Windows automatic model setup](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49741004639) produced a correct previously unseen Arabic sentence.

29 tests passed. Real download interrupted after 20 MiB and resumed with HTTP 206, verified digest. Subsequent immediate model lookup failed once. Added bounded service readiness and model registration retries. Beta 6 integration rerun passed.

[Beta 6](https://github.com/WAS77WAS/WAS-Game-Translator/releases/tag/v0.2.0-beta.6) · a0c1a1c. Both public download hashes passed after the fresh Windows install and removal check. [Engine setup](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49741004639) resumed at byte 20971520, installed Ollama, pulled 1.7B, reused the local model, translated a new sentence and queried updates. Model-layer outage recovery and full physical offline restart still need tests.

29 checks and desktop card rerun. Identical eight synthetic captions queued for CPU-only 1.7B and 4B comparison with networking disabled after download.

30 tests passed. Each title has its own profile, dictionary, spoiler-free speaker context and display file. Windows packaging includes both folders. User overrides persist.

32 tests passed. Known speaker labels, explicit vocatives, common inflections, fear, sadness, sarcasm and anger fixtures covered. Missing labels remain ambiguous. No future story data supplied.

First network-isolated run: 1.7B median 0.995s and 3/8 word probes. Original 4B produced no accepted output on eight prompts. Investigating instruction-specific weights and token budget. Lexical probes are not an accuracy percentage.

33 tests passed. Windows OCR returns full line bounds. Optional source mask follows OCR. Empty captions now invalidate active inference before refocusing. Multi-speaker splits and long-note grouping tested. No fixed 24-line scan cutoff.

35 tests passed. 5,000 synthetic turns across both profiles, bounded memory structures and report privacy. Manual FPS entry is optional. CPU and RAM cover the app process, GPU and VRAM cover the first NVIDIA adapter.

36 tests passed. Isolated CPU comparison documented in docs/model-comparison.md. Automatic mode requests 4B Instruct on a separate opt-in download. CPU mode keeps 1.7B. Actual RTX routing remains unverified.

37 tests passed. Warm Windows OCR with a single synthetic 1500×330 card averaged 48.20 ms with BMP and 13.11 ms with grayscale PNG (12 recognitions each). New rules handle named requests, location prepositions and UI buttons with direction isolation. Beta 7 queued.

38 checks passed. Live screen scans now invalidate delayed blocks and stop queuing old menu rows when OCR changes. F7 remains a manual snapshot.

39 tests passed. Beta 8 includes paged screen translations and packaged offscreen rendering checks at 1080p, 1440p and 4K. Long frames with overflow cycle every nine seconds.

Two 60-second synthetic runs with real English OCR, 463 frames and 92 outputs. Median OCR 16 ms both. See docs/windows-smoke.md for method and limitations. No in-game test.

Release 0.2.0-beta.8 corresponds to 71aa599. Both public assets matched SHA-256. README only updated on main. In-game timing, extended play and RTX 5060 Ti benchmarks remain open.

39 regression checks passed. Added 24 original meaning probes and four isolated CPU runs. Results require contextual Arabic review before a routing decision.

41 tests passed. Rechecked frames on inference completion, isolated context per in-flight request, and verified that a known caption displays before a blocked model returns.

CPU review (docs/meaning-review.md) scores 6, 10, 26, 23 out of 48 in A–D order. Neither model approved as final. No GPU inference measured.

44 local tests passed. Added contextual object agreement, fear, loss, negative feelings and mixed-language output filters. The CPU review predates these fixes.

45 local tests passed. Two Windows synthetic OCR sessions on 22368d4, 60 seconds per profile, 466 captures and 94 outputs. Median OCR 16 ms each, no model or game. Diagnostics now distinguish observed model VRAM from system GPU use.

48 local tests passed. Added HUD filtering, note column grouping, tolerance for small OCR shifts and game-relative subtitle positioning. Preserved left-aligned continuation lines after a mask regression test caught a missing line. Awaiting packaged checks.

Retained the 24-case suite and added a separate 16-item holdout including a coat/jacket gender contrast and whole clauses. Log request count to distinguish model calls from rule hits. Windows packaging tracked at 49771768689.

49 local tests passed. Live CPU check 49771318047 exposed malformed concern addressed to Ellie. Extended reviewed grammar for both profiles and kept the failing assertion. Awaiting offline rerun before tagging a fix.

Beta 9 released from 8bdc524, public SHA-256 checks passed in 49772050751. Concern regression passed offline in 49772288186. 52 local checks passed for beta 10 including gender-aware replies, regret and timed objectives. Retest installation before updating links.

Second CPU set 49772050730 completed 64 inference calls across 16 cases with scores 8, 11, 20, 18 out of 32. 24 synthetic Windows OCR crops passed at 1080p, 1440p and 4K on cec58bb. No GPU inference, live game or game FPS claim.

Beta 10 cec58bb passed Windows packaging, installation and public SHA-256 verification in 49772833671. PR #1 stays open. No game acceptance gate advanced.

Previous verified remote commit: c7cfc9228c1599a118f7845a4ad2637fa358a55f.

Reviewed all 40 prior cases. 52 tests on Linux, one Windows skip. CPU comparisons pending. Existing acceptance gates unchanged. Previous verified head 174e36a5dc3533ba08d42f2e0cf3bdb1c284468e.

55 tests, one platform skip. Added full-clause polarity, idioms, sarcasm and regret, foreign script checks and scene expiry before deduplication. Frozen test set excluded. Previous verified head d66a4ae9fac6189cfc94096431821a92a55af4c6.

59 tests including an abruptly terminated subprocess, buffered rotation, marker context and ZIP privacy checks. Journal backend only. UI wiring follows. Previous verified head 1561b1c97c5149e289e3fa93301e2d81e0570140.

Blind CPU comparison 49793309225 scored 25, 13, 0, 17 / 36 in T C G B order. No final model or GPU claim. Local 500-event synthetic burst showed 0 dropped, median enqueue 0.931 microseconds, p95 11.177 microseconds. Excludes writer cost and game FPS. Previous verified head 9cf70bc697db1e89900b88a241388bd6cd1a1381.

62 tests with one platform skip. Model allowlist, offline reuse, verified response path, repair by re-pull without deletion and throughput events. Windows model integration pending. Previous verified head a2b326900513047630a8c45f6f8b1c88787c441f.

62 tests with one skip. Added model manager with speed, layer progress, consent, retry, repair and test-before-activation. Auto start opt-in on detection with automatic region. Hosted Windows UI check pending. Previous verified head f38d895ee104b0933fc42f1a435bc5da0920fe2f.

64 tests, one skip. Captures in guarded mode require a matching foreground game client and bounded region. Instrumentation records uncertainty, rejected outputs, model timing, queue depth and system resource samples. Previous verified head 0fc4ee65d5565d9477ef417ed912fc9d52c87e86.

64 tests with one skip. Added report controls, default F11/F12, annotation review, explicit consent and opt-in subtitle crops, game client guard and overlay paint events. Windows UI validation pending. Previous verified head fb65259a4102a26b0e68ca82a786162be3142cf8.

66 tests including crop and FPS export, OCR spacing, crash recovery and privacy. Real Qwen 1.7B install, activation and repair passed on Windows 49794275255. Rule-only coverage rose from 13/40 to 23/40 prior examples, not a generalization score. Previous verified head 772bb902c46492a7d054cbbc6b85cc661cd06034.

66 tests, one platform skip. Added event alignment and initial game focus wait. Developer timing harness ready. Verify beta 11 packaging, SHA-256 and live game behavior separately. Previous verified head 59cee019129fd8aae8f4c2d32f5eef482620f0c5.

Six mocked pipeline-to-ZIP combinations passed. Measured Detailed vs disabled CPU time in scripts/log_cost.py and documented limits. Known cases with newly added rules scored 19/20 versus 13/20 historical model, selected subset only. Previous verified head 3b566cbddc97f8dccd584f4501100158812bbae3.

Beta 11 at 3b566cb passed 49795727996. PR #1 remains open. Next: dual game, target GPU and sustained frame-rate checks. No live acceptance gates advanced. Previous verified head d4fc68f8e0d8ac9636b8c02f6556eaaaece9c405.

Beta 12 comparison harness uses isolated Windows ports, four threads and identical model bytes. Linux regression baseline 65 passed with one Windows skip. No engine migration yet. Previous verified head 00fb82dc1a951f4af2a69d722a18547e7bc30a29.

68 tests including one platform skip. Existing-file reuse, interrupted stream restart at 512 KiB and corruption checks passed locally. Latest llama.cpp release lacked a matching Windows asset. Retry with a pinned build. Previous verified head 1d2a265c37158f9f26d1992945234c41e7d14d43.

70 tests including one Windows skip. Private engine uses a dynamic port and separate model store. No global service shutdown or cloud inference. Standalone Windows build validation pending. Previous verified head c557f7bf19b5adc42ba8f412abf2a047ff3b5bb5.

Windows CPU engine comparison completed at 49965458904. Retained Ollama for compatibility and lower observed memory. Private engine smoke on Windows pending. No target GPU results. Previous verified head 60a082fb75ffc4831a3f0cdd42a56bc1812c6ef3.

71 tests with one platform skip. Added consent-first preparation, collapse advanced settings, remembered diagnostic permissions, single-click collection and low-memory CPU routing. Waiting for Windows checks. Previous verified head dccdb0d3d009d9dfbb352a039fb154e62c09b24b.

73 tests including one Windows skip. Tested changed-file ZIP extraction and recovery after forced validation failure in a temporary installation. Actual public updater validation pending. Previous verified head 46c08a183c2143bf69e68532623bfe93f050f7da.

73 tests with one Windows skip. GPU confirmation requires positive compute counter on an owned PID. Missing samples remain unconfirmed. Packaged offline and update checks pending. Previous verified head 23eabd2e0033877253885c4fa08ddc057922ddcb.

Candidate v0.2.0-beta.12. Windows private runtime smoke 49965862363 verified transfer interruption, resume, offline provisioning and re-inference after termination. Release awaits independent runner installation and public verification. Previous verified head 7fef5eb258d9d40135e0328e420cb9e92e30751b.

Documented standalone setup and limitations. Windows private runtime interruption, offline provisioning and process restart passed. Release asset verification still pending. Previous verified head c4c57b40d448edb8b4d00fcfcd6627b03d41f6be.

Run 49966813056 built all three packages but failed looking up unins000.exe. Test the actual per-user registration twice and check shortcut removal on both cycles. Linux 72 passed, 1 skipped. Windows rerun required before publishing. Previous verified head 67a413b55d71940cd317a184918334b2efe40dbc.

Added a separate post-publication Windows drill for damaged files, real GitHub byte ranges, actual packaged launches, rollback and preserving the untouched engine and local data. Awaiting the public Beta 12 assets. Linux 72 passed, one platform skip. Previous verified head 3fde1c8c5026e150dcfe424c4c6306885d3853f1.

Public Beta 12 assets verified. Next check the post-release repair workflow and review the Arabic pronoun regression. Previous verified head e4816414df9d08b72499d253d3597da6a02db189.

[Public repair passed](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49976476409) on Windows. Downloaded only 2,936,486 compressed bytes for two damaged or missing members, forced rollback after opening the packaged app, restored both files and confirmed no further changes. Post-release source now corrects detached subject pronouns before caching. Five positive and six preservation cases. Linux 73 passed, one skipped. Windows rerun pending. This language fix is outside the immutable Beta 12 downloads. Previous verified head eddc8770bcc60592693713104e4e7c5837568640.

Post-release source passed 74/74 Windows tests and packaged installation in 49976695482, engine recovery in 49976695642 and local CPU checks in 49976695620. Raw window description still failed meaning. See docs/runtime.md. Published Beta 12 unchanged. Next verify both games, RTX inference and frame pacing, retail Windows and a real version transition. Historical gates 16/26 (61.54%). Previous verified head fdeafa47a7c0215d2be196c4b94fb25abaaee7ca.
76 Windows tests passed locally. Added retained history with null English reference, grammar and semantic risk flags, per-page paint correlation, previous subtitle reporting and session ZIP evidence. No in-game tests. Previous head 890a79d7613618e67d99ad0d838a00b73fa37acc.
77 Windows tests passed locally. Added cancellable local-only classification after recording with reviewed category allowlist. No automatic corrections. Hardware review quality remains unverified. Previous head 46852f21407b332be88d9323d97c9089b6f554b7.
Generated 500 distinct synthetic inputs across 50 templates, separate from production. Local run interrupted after 96 rows when automatic review blocked unexpected Visual Studio telemetry. No local logs included. Independent network-isolated comparison pending. Previous head e24f759445f3febcd376639596d866fe254797c4.
79 Windows tests passed locally. Checked untrusted archive rejection, idempotent import and before/after grammar replay. Semantic and in-game reproduction remain manual. Previous head 57d95a61f45c5e6405ee86f83dd5fdf1408297ac.
80 Windows tests passed locally. Enforce the game guard for manual mode too. Scale small OCR crops, normalize broken contractions and keep overlay boxes inside the game viewport. Balanced remains default. Speed is optional. Detailed rotation is two 8 MiB segments. Previous head 11093bc2c01701dc8cdd0c48e1a4ce33eb142da3.
81 local Windows tests passed. Added scoped contextual firearm terms, raw OCR caption evidence under consent, review target selection, and distinct discarded-result reasons. CPU holdout revealed wrong senses and dropped subjects. No model promoted. Previous head 8fcee90fce93f143a48ec70c0aef342af764841a.
Beta 13 candidate. Local Windows 81/81. Paced stress 5000 operations per mode with zero logged drops. On 20 synthetic cases the rule monitor found 7 of 10 seeded problems with 3 false reports on 10 controls. Windows distribution checks pending. Previous head 77ad257e802039d2a4bcab7b682c25f704434bb5.
Published Beta 13 and verified public asset digests. Recorded CPU outputs from public synthetic checks and recovery limits. Initiating cross-version and reviewer probes. Previous head 2c0a8f0febed2361d775474c5f73aa05bbc51cfc.
Public Windows run 50017911609 upgraded Beta 12 to Beta 13 with 3,394,608 compressed bytes in 2 members. Previous executable restored and relaunched on forced rejection. Two-file repair consumed 2,953,793 bytes. Model reviewer checkpoint and shutdown passed, but Qwen3 1.7B missed 8/10 seeded errors. Testing larger reviewer on synthetic cases. Previous head f562057e288160abe7a903eaa056cf97eedabf96.
Isolated CPU run 50018434084 on 20 fresh examples found 9/10 errors with 4 false positives using Qwen3 4B Instruct. The union with fast rules caught 10/10 with the same 4 false alerts. No general accuracy estimate. Original gates remain 16/26. Next obtain consented game evidence and independent Arabic review. Previous head b8bd4c8e84abcacad69b900680c1543201d55e7b.

Beta 14 development. Revalidate the foreground game before resuming, retry a reset once and throttle repeated crashes. Local 82 passed and one platform skip. No game evidence published. Previous verified head bc2ab7c7d7d40d6858cdc6c4afac0dc62939ad2c.

84 local tests passed with one platform skip. Periodic menu probe, dictionary-first rendering, shader progress filtering and F7 scan while running. Real game validation remains pending. Previous verified head 5b6e7894c6079a53b5eb98bf9ed3978e8edc61a7.

86 passed, one platform skip. Retain old sessions, add attachable consent-gated logging, session-stage evidence and verified timestamped ZIP delivery. Automatic rotation remains within a recording. Previous verified head b9f629ba4abe348f55a530a09af6bcb41acba79d.

Beta 14 dashboard and repair checks. Linux 86 passed, one Windows skip. Qt offscreen wait, cancel, consent refusal, recording and zero-output ZIP passed. Native checks pending. Previous verified head 1a144e88eaa40a8f4c65572834a5376eeee6dfb8.

Beta 14 candidate. Linux 88 tests passed, one Windows skip. Offscreen player UI passed. Added conservative memory transitions and packaged file validation. Pending Windows installer, download and in-game checks. Previous verified head ed2275aa57489ee1fcba24676ba5bc00196fd9ec.

Public Setup, Full Offline, Portable and update index downloaded and matched SHA-256. Public upgrade and rollback verification pending. Previous verified head 4097259458c3c008318425b591e4527cbf5db7ba.

Added the passing offscreen Qt regression to Windows CI. Game detection, capture and OCR are simulated. The dashboard, pipeline, journal, Arabic drawing and archive are exercised together. No packaged program source changed. Previous verified head 348d93bb047569dfea8b449653d02f081fe6f7f7.

Linux 91 passed with one Windows skip. Offscreen panel and staged menu-to-dialogue replay passed. Eight reviewed scenes now take the short local route. Pending Windows release validation. Previous verified head dc45d56e447324a699d61b5d8ca317ce68d603dc.

Verified release tag f61e257, checksums, Windows packaging, local runtime recovery and retention after reinstall. See the completed public repair test below. Previous verified head f61e25754d23abb546e9836ee9855d9866804d61.

[Public Beta 14 to 15 upgrade](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/50481132194) passed with 3 changed files and 3,409,079 compressed bytes. Verified rollback, relaunch, selective two-file repair and unchanged model state. [New dialogue review](docs/beta15-evaluation.md) documents persistent CPU model errors. Previous verified head 7e7e3609da76a19ab02d13ffd8ffeafccb539df9.
