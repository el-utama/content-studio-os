---
name: video-backend-router
description: Check video production prerequisites and select the default backend.
version: 0.3.0
---

# Video Backend Router

Choose HyperFrames for video by default. Check Node, npm, FFmpeg, the browser and pinned renderer dependencies. Use scripts/setup_renderer.py only when installation is requested.

If rendering fails, retain source and record the error. Canva requires an explicit user request and an authorized connection. Do not switch backends automatically.
