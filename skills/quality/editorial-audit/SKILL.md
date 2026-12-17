---
name: editorial-audit
description: Review final text and evidence for concrete editorial defects.
version: 0.2.0
---

# Editorial Audit

Read docs/editorial/guide.md. Check hook, payoff, claims, source support,
CTA, natural language and requested format. For radar, check evidence scope.
For scripts, check scene roles, timing and accents. Identify exact failing
phrases with a scene ID, owner and fix.

Return an audit tied to the artifact revision and scope. Route defects back
to the owning skill for at most two repair cycles. Mark unresolved blockers.
Text review cannot certify visuals or audio.
