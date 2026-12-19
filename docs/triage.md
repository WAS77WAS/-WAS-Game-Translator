# Translation Quality Monitor

Enable Detailed and consent to local text before starting either supported game. Basic omits dialogue. Developer requires separate crop permission. After stopping, Analyze Session opens local HTML. Optional local AI review uses an installed Qwen model and resumes from a per-session checkpoint. Its flags may be wrong. Collect again after review. Inspect the ZIP locally before sharing.

F11 marks a translation and F12 a general issue. A cleared display is retained as previous_display for a late report. Only the retained rotation window is analyzed. A paint callback indicates a rendering attempt. It cannot confirm visibility over an exclusive fullscreen game. Unknown source reference, model revision, hardware or timings must remain unknown. The source field is OCR-derived. Correlate with ocr-log timestamps and marked crops where available. Empty model results are operational failures. Suspected errors and free-form user notes are separate.

## Developer reproduction

Keep incoming archives and the database outside the checkout. After permission, use the local developer environment with src on PYTHONPATH.

```
python scripts/triage.py local.db --archive session.zip
python scripts/triage.py local.db --case ID --state "Under Investigation"
python scripts/triage.py local.db --case ID --state Reproduced --expected "..."
python scripts/triage.py local.db --case ID --state "Fix Implemented"
python scripts/triage.py local.db
```

The tool checks names, sizes, CRC, consent and row references without extracting files or running bundled HTML. A CRC cannot authenticate a sender. Rows include control examples. Replay passes the recorded raw output through current clean_output, compares flags and a supplied exact reference if available. It cannot rerun the original scene or prove semantic correctness. Compare output in context and add an independently written synthetic regression before marking Verified. Set Reopened on failure. Never commit the private database, command output, player texts or crops.

## Tested maintenance scope

The separate Beta 13 verification now starts at the official Beta 12 package, exercises a changed-file upgrade, forces rejection, launches the restored application and reapplies the upgrade. See [post-release evidence](beta13-evaluation.md).
