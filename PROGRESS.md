# Progress · Windows PC

Verified checkpoints: 1/16 (6.25%). Each phase has one automated or desktop gate and one in-game gate requiring both titles. This measures validation, not estimated effort.

|Phase|Local gate|Both games|
|---|---|---|
|1|Physical crop and resolution math PASS|untested|
|2|Recognize a synthetic English caption pending|untested|
|3|Real offline model and Arabic review pending|untested|
|4|Visible RTL and click-through pending|untested|
|5|Profile isolation pending|untested|
|6|Measured frame and translation suppression pending|untested|
|7|Positioned menu scan pending|untested|
|8|Additional game integration pending|untested|

Phase 1 desktop check passed. Two unit tests passed including bounds for three sizes. Ten Pillow grabs on a 2560×1440 desktop averaged 70.51 ms for a 1946×432 output. DXcam and other physical resolutions untested. Next: English OCR.

No game sessions tested. All in-game gates remain open. Remaining scope includes advanced OCR evaluation, performance on target hardware, optional languages, providers, voice, installer and release testing.

Previous verified remote commit: e78a0f8851a0ddb5ea13652fd1f9d710d7f2df15. Current revision is the commit containing this report.
