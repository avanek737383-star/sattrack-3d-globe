# SatTrack 3D

Live interactive WebGL Earth globe satellite tracker, self-hosted on Andrew's NUC
(Tailscale HTTPS :8450, local port 8102). Ingests CelesTrak NORAD TLE sets and
propagates them in the browser with Satellite.js (SGP4) on a Three.js globe.

- `server.py` — zero-dependency Python HTTP server + TLE cache/API
  (`/api/satellites`, `/api/health`)
- `static/index.html` — the whole front end
- `VERSION` — version tracker (current: see file)
- `test_sattrack.py` — static regression checks (`python3 test_sattrack.py`)

Screen-awake is handled by the Service Launcher master toggle; SatTrack has no
reload button or category filter row (v1.1.0) — it always shows every satellite,
and its header reserves top-right room so the launcher Awake/close overlay never
covers the title. The plain-text title sits in the same 52px row as that
Awake pill / X (v1.2.0, "LIVE ORBITS" badge removed).

Loading is asset-aware (v1.2.0): SatTrack's own overlay percentage is the
weighted sum of the real tasks — 3D libraries, Earth texture, terrain bump,
star background, satellite TLE data (byte progress where the server reports
it), and first render — and only reaches 100% once the globe reports ready
and the first satellite sprites are placed. The star background alone is a
small slice, so the overlay never clears on wallpaper while the globe and
satellites are still loading (the launcher's iframe overlay clears on
document load, which is much earlier). Satellite sprites are fat-finger
sized (scale 21.0 stations / 14.5 others, up from 14.0 / 9.5); sprite scale
is both the visual size and the tap target.

The selected satellite's orbit is one solid ring for its current orbit only
(one full period from now, no past/future segments, no dashing) with cone
arrowheads laid tangent to the path showing direction of travel; far-side
arrows are hidden by depth testing so nothing shows through the Earth.
