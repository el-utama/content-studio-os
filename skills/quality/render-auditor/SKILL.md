---
name: render-auditor
description: Audit actual video frames, audio levels and revision-bound review evidence.
version: 0.4.0
---

# Render Auditor

Run scripts/audit_video.py with the approved video script and final MP4.
Read measurements.json and inspect each extracted scene image. Watch the
render to check text, motion, timing and transitions. Listen to audio when
present and compare narration to the recording.

Complete a copy of review-template.json only after checking each item.
Rerun the audit with --review and a new output directory. A DRAFT result
means checks remain pending. Report blockers and preserve the evidence.
