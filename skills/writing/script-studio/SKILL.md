---
name: script-studio
description: Write scene-based scripts with explicit payoff and realistic timing.
version: 0.2.0
---

# Script Studio

Read docs/editorial/guide.md and docs/architecture/handoffs.md. Build a
script from the brief, chosen angle and hook. Map the hook promise to a payoff
scene. Give each scene a distinct role, headline, body and feasible visual.

For video, set contiguous start/end times and separate narration from screen
copy. Estimate pace with engine/workflows/pacing.py. For static carousels
omit timing. Use the requested count and duration. Editorial 8-scene video
may default to 72 seconds when no duration is specified.

Validate stored scripts with scripts/validate.py and supplied evidence.
