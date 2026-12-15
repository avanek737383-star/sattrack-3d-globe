# SatTrack 3D

Live interactive WebGL Earth globe satellite tracker, self-hosted on Andrew's NUC
(Tailscale HTTPS :8450, local port 8102). Ingests CelesTrak NORAD TLE sets and
propagates them in the browser with Satellite.js (SGP4) on a Three.js globe.

- `server.py` — zero-dependency Python HTTP server + TLE cache/API
  (`/api/satellites`, `/api/health`)
- `static/index.html` — the whole front end
- `VERSION` — version tracker (current: see file)

Screen-awake is handled by the Service Launcher master toggle; SatTrack has no
reload button or category filter row (v1.1.0) — it always shows every satellite,
and its header reserves top-right room so the launcher Awake/close overlay never
covers the title.
