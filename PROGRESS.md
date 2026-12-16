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

Pillow desktop check at 2560×1440 averaged 70.51 ms/grab (10 crops). DXcam untested. English Windows OCR read one generated caption at the correct location and returned no text on blank input. Dictionary and mocked model requests passed. Ollama and model unavailable here. Real translation quality, latency and hallucination risk remain unverified. Pipeline fixture passed. Qt runtime unavailable here, overlay and shortcuts need Windows verification. SQLite isolation passed for both games. Desktop test card Continue → متابعة passed using actual capture, OCR and local dictionary. Search bands are provisional. Ten tests passed. Four identical simulated frames caused one OCR call. Mocked repeated dialogue suppressed a second model call. Two simulated menu entries retained coordinates. Actual menu layout, overlapping notes, scene transitions and hardware load unmeasured. Arabic guide added. CI started on e939cec. Next: confirm panel and packaging, then verify real model and overlay.

No game sessions tested. All in-game gates remain open. Remaining scope includes advanced OCR evaluation, performance on target hardware, optional languages, providers, voice, installer and release testing.

Previous verified remote commit: e939cec052afe1d0bf5c4e2012c18ceda3146f20. Current revision is the commit containing this report.
