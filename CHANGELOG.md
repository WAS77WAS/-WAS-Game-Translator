# Beta 15 · 2026-12-19

- Reduce repeated prior speech in local translation. Preserve speaker identity and reject nested names.
- Add short contextual replies and constrained pronoun and tense patterns for both games. Keep novel clauses on the local model path.

# Beta 14 · 2026-12-19

- Pause protected capture on focus loss, follow window changes, drain active requests before shutdown and retry transient connection resets.
- Probe for game menus outside the dialogue band, prioritize reviewed labels and support F7 during play. Keep shader progress out of the dialogue path where recognized.
- Simplify the Arabic home screen with WAS77WAS styling and one-click waiting. Add live counters, explicit text consent, local report export and a system check.
- Sample model residency separately from requested execution. React to sustained memory changes between requests. Real GPU performance and visibility in both games remain unverified.

# Development history
- Establish the two PC targets and verification gates.
- feat: capture physical Windows regions with DXcam and Pillow fallback
- feat: recognize English caption lines and coordinates with Windows OCR
- feat: add offline Arabic phrases and contextual local Ollama adapter
- feat: integrate caption detection and transparent Arabic overlay renderer
- feat: isolate both game profiles and verify Windows desktop pipeline
- feat: connect display selection, subtitle controls and global hotkeys
- test: measure duplicate suppression and check two positioned menu entries
- ci: add Windows panel smoke test and portable build workflow
- docs: add Arabic setup and troubleshooting guide
- docs: record successful Windows CI and identify untested portable build
- ci: verify renamed origin and add CPU Arabic model integration check
- fix: isolate dialogue cache by scene context and preserve speaker names
- feat: handle menu collisions and launch packaged Windows OCR and RTL checks
- perf: limit fallback capture to the selected pixels and reuse idle DXcam frames
- perf: discard superseded subtitles and bound inference backlog
- perf: use lighter CPU inference and filter glossary by caption
- test: check native Windows overlay visibility and input transparency
- fix: preserve the distinction between locked and closed in Arabic
- fix: verify Arabic meaning and prefer reviewed window translations
- fix: resolve Arabic pronoun gender after reviewed door and window captions
- build: test per-user Windows installer and portable archive before publishing betas
- feat: detect available GPU memory and prepare resumable local model setup
- feat: add bilingual first-run setup, download progress and opt-in updates
- test: exercise official Ollama download, installation and local model reuse on Windows
- feat: map both game windows to displays and track OCR subtitle bands
- feat: use bilingual dialogue context and reject changed quest numbers
- fix: emit Arabic Windows integration results as UTF-8
- feat: add editable game glossaries, hotkeys and optional local history
- feat: translate complete navigation objectives and verify installed onboarding
- test: interrupt a real installer transfer and verify HTTP partial content on resume
- docs: publish verified setup links, Arabic game checklist and Windows evidence
- fix: tolerate Ollama startup and delayed Windows model registration
- docs: record successful beta 6 recovery, Windows checks and release hashes
- test: compare offline Arabic models and lock scope to both PC titles
- refactor: load independent title dictionaries, speaker hints and display profiles
- feat: isolate dialogue memory and pass explicit speaker and addressee hints
- test: compare instruction-tuned 4B against both baseline models
- feat: map caption bounds, mask English text and separate speaker turns
- feat: export opt-in session timings and resource samples without screen text
- perf: switch automatic model to 4B Instruct and check memory before play
- feat: improve Arabic prompts and reduce Windows OCR transfer overhead for beta 7
- fix: invalidate outdated full-screen translations when menus change
- feat: paginate crowded overlays and distinguish objectives, alerts and tutorials
- test: record sustained Windows OCR timings for both synthetic profiles
- docs: document the two-profile architecture, benchmark limits and verified beta 8 release

## 0.2.0-beta.9

- test: compare two prompt styles on 24 unseen dialogue and UI cases offline
- perf: let reviewed captions bypass busy inference and discard obsolete dialogue state
- docs: score all 96 translations against meaning and dialogue context
- feat: resolve object references and emotional polarity from explicit dialogue cues
- feat: show session latency and record selected Ollama model residency separately
- feat: anchor captions to the game window and stabilize multi-column OCR for beta 9
- test: separate 16 fresh dialogue and screen probes from tuned regression examples

## 0.2.0-beta.10

- fix: keep the named listener separate from the speaker in expressions of concern
- feat: preserve regret intent and objective time qualifiers in beta 10
- docs: publish full holdout scores Windows measurements and Arabic diagnostics guide
- docs: record verified beta 10 downloads and remaining game acceptance gates

## Beta 11 development
- test: freeze 18 unseen probes and compare two new local model families
- feat: distinguish fear for and fear of someone and preserve negative past clauses
- feat: persist consent-gated diagnostic events and recover incomplete sessions into offline ZIP reports
- docs: grade all 72 raw Arabic responses for meaning and response time
- feat: test local inference before activation and add opt-in TranslateGemma backend
- feat: manage and test local models in Arabic or English and opt into profile auto start
- feat: trace OCR context translation routes and queue with guarded game capture
- feat: add bilingual live diagnostics page configurable gameplay marks and local review
- feat: measure model load and capture-to-paint latency and label manual FPS comparisons
- feat: retain the displayed caption in reports and validate explicit consent for beta 11
- docs: explain diagnostic consent recovery and model tradeoffs and report replay results
- docs: verify beta 11 release installation and public asset hashes

## Beta 12 development
- test: compare private Windows runtimes against identical local GGUF and prompts
- feat: resume digest-checked transfers and pin Windows comparison fallback
- feat: supervise a private loopback Ollama process and release its runners on stop
- feat: bundle pinned Windows runtime and provision resumable verified private weights
- feat: simplify Arabic first run and select local weights by available memory
- feat: stage verified changed ZIP members and roll back failed startup checks
- feat: connect consent-driven maintenance startup recovery and GPU compute checks
- release: gate beta 12 on bundled inference recovery and offline Windows installation
- docs: explain private setup offline edition recovery and diagnostic permissions
- test: verify registered Windows uninstall path after reinstall
- test: add Windows recovery drill for published portable assets
- docs: publish Beta 12 evidence and verify public repair
- fix: join detached Arabic subject pronouns in emotional clauses
- docs: record Windows repair and post-release Arabic regression evidence
- feat: correlate translation quality signals with OCR and overlay paint events
- feat: offer optional post-session local model review with resumable results
- test: compare three offline CPU models on 500 synthetic inputs
- feat: import diagnostic evidence into a local regression database and replay output filters
- fix: constrain capture to the selected game and improve subtitle layout and OCR
- fix: preserve OCR evidence and distinguish ammunition from reading material
- release: gate Beta 13 on Windows diagnostics stress and installation checks
- test: verify public repair and Beta 12 upgrade with local reviewer probes
- test: compare local reviewers and rule coverage on paired error and control sets
- docs: record cross-version rollback and measured reviewer limitations
- fix: pause capture on lost focus and drain active inference before engine shutdown
- fix: recognize game menus beyond the caption band and scan with F7 during play
- feat: diagnose missing output and export a verified archive even without translations
- feat: simplify Arabic start, live counters, ZIP export and offline system checks
- release: build Beta 14 with guarded device changes, paint evidence and WAS icons
- docs: link Beta 14 and verify public repair from Beta 13
- test: replay focus transitions from waiting through Arabic painting and ZIP collection
- release: Beta 15 guards against cross-speaker echoes and improves Arabic dialogue
- docs: link Beta 15 downloads and verify public repair from Beta 14
- docs: record verified Beta 15 rollback and held-out Arabic limitations
