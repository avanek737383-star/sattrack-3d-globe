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

One loader overall (v1.5.0, Andrew Dec 19: launcher loader then SatTrack
loader back to back): inside the Service Launcher, SatTrack hides its own
overlay and reports its real weighted percentage/stage to the launcher via
postMessage (registry readySignal 'globe', same protocol as Jukebox); the
launcher overlay is the only loader and clears at the ready signal.
Standalone, SatTrack keeps its own overlay. v1.5.0 also auto-prompts for
location on open and pins an amber you-are-here dot + pulsing ring on the
globe (position stays on the phone, never sent to the NUC; tap the pill to
re-center), and the selected satellite's orbit line/arrows are ONE shade
and width on both halves (no dim-past/bright-future split).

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

The selected satellite's trail is one full period centered on the satellite
(v1.3.0): half an orbit behind it and half an orbit ahead of it, one shade/width
since v1.5.0 (originally dimmer behind / brighter ahead),
joined at the satellite's current position, with a legend in the telemetry
drawer. Sampling is dense (720 steps per period) so the path is smooth
instead of kinked/wobbly like the old 2-minute steps. Multiple cone
arrowheads mark the trajectory (v1.4.0): 6 per half, 12 total, one every
1/12 of a period, smaller on the past half and full-size ahead, same shade, all pointing the way the satellite travels with wide-baseline
(~1-minute) tangents; the nearest arrow sits 1/24 of a period from the
satellite marker so none overlaps it, and far-side arrows are hidden by
depth testing so nothing shows through the Earth.

Day/night shading (v1.6.0, Andrew Dec 20): the globe is lit by the
real sun — NOAA solar declination + equation of time place the
subsolar point for right now, the directional light sits over it, and
the terminator falls where it actually is (low blue ambient keeps the
night side readable). Satellite sprites dim blue-grey inside Earth's
shadow and blush warm crossing the terminator (a satellite stays
sunlit past the ground terminator, so the shadow threshold accounts
for altitude). The UI accent, atmosphere rim, background tint, and a
header chip (Day / Golden hour / Twilight / Night where Andrew is,
from real solar elevation once location lands) follow the time of
day; the sun/phase refresh every 30 seconds.

Follow mode (v1.7.0, Andrew Dec 20): tapping a satellite (globe or
roster) auto-centers it and follows it — the satellite stays
dead-center while the globe rotates underneath (re-propagated every
animation frame, pinch zoom preserved, drag rotate/pan disabled so a
thumb can't fight the follow). There is no Center button and no big
bottom CLOSE button; each bottom flyout (telemetry drawer and roster)
has just an X in its upper-right corner. Tapping the telemetry X
stops following and snaps back to the exact view and auto-rotate
state from before the first selection (switching satellites while
following keeps that original return view). The orbit trail
re-centers every 30 seconds while following, and location
auto-centering never steals the camera mid-follow.
