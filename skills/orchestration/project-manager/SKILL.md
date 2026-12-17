---
name: project-manager
description: Manage content project revisions and resume safely.
version: 0.2.0
---

# Project Manager

Use engine/state/store.py ProjectStore for persistent text artifacts.
Choose a safe project ID and keep payloads in projects/<id>/state.json.
Validate artifacts before saving. Pass expected_revision and input revision
references. Read current state on resume. Rebuild stale downstream artifacts.

A lock conflict requires checking active writers. Preserve history and report
conflicts. Never overwrite approved copy silently. See docs/architecture/foundation.md.
