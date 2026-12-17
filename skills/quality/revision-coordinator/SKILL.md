---
name: revision-coordinator
description: Coordinate bounded media repairs and invalidate affected reviews.
version: 0.4.0
---

# Revision Coordinator

Read the audit and assign each issue to its owner. Use scripts/revise_video.py
for mechanical delivery-profile repairs. It preserves inputs and reaudits each
candidate. Creative changes, missing narration and factual issues require
the relevant skill or a human decision.

Compare review templates with scripts/compare_reviews.py. Carry checks only
where the exact render and scene remain unchanged. A new render requires
fresh visual and audio checks. Stop after two attempts for the same issue
and report any remaining blocker.
