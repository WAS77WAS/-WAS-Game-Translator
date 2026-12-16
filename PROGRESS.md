# Progress · Windows PC

Verified checkpoints: 3/16 (18.75%). Each phase has one automated or desktop gate and one in-game gate requiring both titles. This measures validation, not estimated effort.

|Phase|Local gate|Both games|
|---|---|---|
|1|Physical crop and resolution math PASS|untested|
|2|Recognize a synthetic English caption PASS|untested|
|3|Real offline model and Arabic review pending|untested|
|4|Visible RTL and click-through pending|untested|
|5|Profile isolation PASS|untested|
|6|Measured frame and translation suppression pending|untested|
|7|Positioned menu scan pending|untested|
|8|Additional game integration pending|untested|

Pillow desktop check at 2560×1440 averaged 70.51 ms/grab (10 crops). DXcam untested. English Windows OCR read one generated caption at the correct location and returned no text on blank input. Dictionary and mocked model requests passed. Ollama and model unavailable here. Real translation quality, latency and hallucination risk remain unverified. Pipeline fixture passed. Qt runtime unavailable here, overlay and shortcuts need Windows verification. SQLite isolation passed for both games. Desktop test card Continue → متابعة passed using actual capture, OCR and local dictionary. Search bands are provisional. Nine tests passed. UI syntax checked only. Next: performance and menu checks.

No game sessions tested. All in-game gates remain open. Remaining scope includes advanced OCR evaluation, performance on target hardware, optional languages, providers, voice, installer and release testing.

Previous verified remote commit: af3ba0ff0e4079d8d814c1d8cb76663225e8711a. Current revision is the commit containing this report.
