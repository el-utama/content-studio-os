---
name: canva-production
description: Prepare an explicitly requested Canva handoff with authorized access.
version: 0.3.0
---

# Canva Production

Require an explicit Canva request. The local command scripts/produce.py canva requires --explicit-request and prepares editable SVG pages.

Use an authorized Canva connection only if available. Import pages and inspect the resulting design before reporting success. If access is missing, report the handoff as awaiting connection. Do not publish or silently replace HyperFrames.
