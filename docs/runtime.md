# Beta 12 private engine decision

[Windows CPU comparison](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49965458904) on one hosted runner. Same Qwen3 1.7B GGUF (SHA-256 3d0b790534fe4b79525fc3692950408dca41171676ed7e21db57af5c65ef6ab6), eight original prompts in the same order, 4 CPU threads, 2048 context, temperature 0 and 80 output tokens. Timing is request wall time. Memory is the largest sampled process-tree working set after each response, with potential shared-page double counting.

|Engine|Median excluding first request|Largest sample|
|---|---:|---:|
|Ollama v0.40.23|465 ms|1659 MiB|
|llama.cpp b13404|437 ms|2093 MiB|

Outputs matched in all eight trials. Both confused who was seen, mishandled regret and irony, and mixed Chinese into two outputs. Raw prompts bypassed application safeguards. No language advantage from switching. Preserve the existing Ollama interface behind an app-owned, private server. Direct llama.cpp CUDA integration remains unproven on the target GPU. Loading behavior differs so cold times are not compared. No FPS evidence.

## Provisioning and failure handling

WAS starts its own copy of Ollama on a loopback port. It uses a per-user store outside the installation and validates model layers against the packaged catalog. Valid matching Beta 11 layers can be copied from the previous store. The embedded engine has cloud inference disabled. Windows English OCR and a compatible GPU driver are operating-system prerequisites. The GPU check samples process-specific Windows compute counters after a translation. It can miss short GPU bursts. A zero or missing sample is inconclusive.

[Private runtime smoke](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49965862363) used the pinned Windows archive, deliberately interrupted the weight transfer, verified a partial file, completed the transfer, repeated provisioning in offline-only mode, generated Arabic, killed the private process and successfully generated Arabic again. These tests used a hosted runner and a generated line. No in-game frame rate or target hardware validation.

The standard and offline installers use the same installation ID. Repair and update use a GitHub asset digest to check an index of portable ZIP offsets and file hashes. Each changed member is individually downloaded via HTTPS range, extracted and verified. The updater stages files outside the application, tests startup and restores overwritten files on a failed check. It cannot recover from every power failure or replace an executable that cannot launch the repair UI. Backups may require additional disk space. Hash checks do not authenticate a publisher signature.

## Public recovery and post-release regression

[Windows repair drill](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49976476409) verified the downloaded portable digest, damaged WAS.exe and removed a runtime license file in a disposable directory. Repair fetched 2,936,486 compressed bytes of the 810,344,074-byte archive plus metadata. A forced failure after application startup restored the exact prior state, including the damage. A second pass applied the verified files and launched successfully. The next scan reported no changes. This covers restoring the pre-update state, not a downgrade across two public versions.

[Post-release Windows checks](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49976695482) passed 74 tests and installation. The published Beta 12 files predate the new grammar filter. Replaying the observed error «أنا سعيد أن أنت هنا.» now gives «أنا سعيد أنك هنا.» without another inference request. [Private CPU smoke](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49976695642) returned the latter twice. These outputs varied even before the filter, so the live sample alone cannot measure the effect.

[Local CPU check](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49976695620) produced «النافذة مُرَتَّفة.» for “The window is broken.” The raw answer failed the intended meaning. The application's reviewed path returned «النافذة مكسورة.» followed by «هل يمكنك فتحها؟» for “Can you open it?” This fixed example gives no accuracy estimate on unseen dialogue.
