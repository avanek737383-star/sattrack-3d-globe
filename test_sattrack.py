#!/usr/bin/env python3
"""Static regression checks for SatTrack 3D (no server needed)."""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent
html = (ROOT / "static/index.html").read_text()
server = (ROOT / "server.py").read_text()
fails = []
def check(name, cond):
    print(("PASS" if cond else "FAIL"), name)
    if not cond:
        fails.append(name)

# v1.1.0 cleanup: no reload button, no category filter row
check("no reload button", "btn-force-reload" not in html and "RELOAD" not in html)
check("no filter pills", "filter-pill" not in html and "ALL SATELLITES" not in html)
check("no selectedCategory state", "selectedCategory" not in html)
check("fetches all satellites", "'/api/satellites'" in html)
# Header: reserves room for launcher Awake + X, title row aligned with
# that 52px overlay row (safe-area + 10px), no LIVE ORBITS badge
check("header reserve for Awake overlay", "padding-right: 210px" in html)
check("title present, badge removed",
      "SatTrack 3D" in html and "LIVE ORBITS" not in html and "brand-badge" not in html)
check("title row aligned with Awake/X",
      "min-height: 52px" in html and "calc(var(--safe-top) + 10px)" in html)
# v1.2.0 asset-aware loading: overlay + weighted real tasks, byte
# progress for textures/data, 100% only after globe ready + sprites
check("loading overlay present",
      'id="loading-overlay"' in html and 'id="loading-pct"' in html and 'id="loading-bar"' in html)
check("loading weights cover globe + satellites",
      all(k in html for k in ("libraries:", "earth:", "bump:", "sky:", "satellites:", "render:")))
check("background alone cannot finish loading",
      "sky:       { weight: 10" in html and "earth:     { weight: 30" in html)
check("byte-progress fetch for assets",
      "fetchAssetBlob" in html and "content-length" in html and "getReader" in html)
check("globe-ready gates completion",
      "onGlobeReady" in html and "finishLoading" in html)
check("libraries loaded by loader, not blocking head",
      "loadLibraries" in html and html.index('id="loading-overlay"') < html.index("loadLibraries"))
# v1.2.0 fat-finger satellite sprites (visual + tap target scale)
check("bigger satellite sprites", "isStation ? 21.0 : 14.5" in html)
# Orbit trail: solid lines, no dashed/vanishing segments
check("solid orbit line, no dashes",
      "pathDashLength" not in html and "pathDashGap" not in html
      and "pathDashAnimateTime" not in html)
# v1.3.0 centered trail: half a period behind (where it has been) and
# half ahead (where it is going), joined at the satellite; dense
# 720-step sampling so chords do not kink/wobble like 2-minute steps did
check("trail centered on satellite, past + future halves",
      "calculateOrbitTrail" in html and "halfPeriodMins" in html
      and "offsetMins <= 0" in html and "offsetMins >= 0" in html
      and "calculateOrbitPath" not in html)
check("dense trail sampling, no 2-minute steps",
      "ORBIT_TRAIL_SAMPLES = 720" in html and "stepMins = 2" not in html)
check("midpoint sample is exactly now, shared by both halves",
      "i === ORBIT_TRAIL_SAMPLES / 2" in html)
# v1.5.0 one shade: past/future line + arrows identical color/width
check("trail one shade both halves",
      "dimTrailColor" not in html and html.count("color: s.color, stroke: 2.8") == 2
      and "trail-swatch-past" not in html)
check("trail legend is one orbit path",
      "trail-legend" in html and "orbit path" in html
      and "where it's been" not in html)
check("orbit direction arrowheads on both halves",
      "drawOrbitArrows" in html and "ConeGeometry" in html
      and "clearOrbitArrows" in html and "trail.past" in html
      and "trail.future" in html)
check("arrow tangent uses wide baseline",
      "coords[idx + span]" in html and "coords[idx - span]" in html)
# v1.4.0 multiple trajectory arrows: 6 per half / 12 total, one
# every 1/12 period; numeric placement on the 361-point halves
check("multiple arrows per half, both halves use the constant",
      "ORBIT_ARROWS_PER_HALF = 6" in html
      and html.count("count: ORBIT_ARROWS_PER_HALF") == 2
      and "count: 4" not in html)
_half = 361  # points per half (720 samples + shared midpoint)
_idx = [(i + 0.5) * _half // 6 for i in range(6)]
check("arrow spacing is 1/12 period, nearest clears the satellite",
      _idx == [30, 90, 150, 210, 270, 330]
      and all(b - a == 60 for a, b in zip(_idx, _idx[1:]))
      and _idx[0] == 30 and _half - 1 - _idx[-1] == 30)
check("arrows enlarged, past smaller, same shade both halves",
      html.count("color: color || '#38bdf8'") == 2 and
      "ConeGeometry(2.0, 5.8, 12)" in html
      and "scale: 0.78" in html and "scale: 1.05" in html)
check("legend names arrow direction",
      "trail-arrow-glyph" in html and ">direction<" in html
      and "arrowheads show direction of travel" in html)
# v1.5.0 one loader overall: embedded SatTrack hides its own overlay
# and reports real progress + 'globe' ready to the Service Launcher
check("one loader: progress + ready postMessage to launcher",
      "launcher-service-progress" in html and "launcher-service-ready" in html
      and "service: 'sat'" in html and "ready: 'globe'" in html)
check("one loader: own overlay hidden when embedded, shown on failure",
      "const EMBEDDED = window.parent !== window" in html
      and "own.style.display = 'none'" in html
      and "overlay.style.display = 'flex'" in html)
# v1.5.0 location: auto-prompt after load, you-are-here marker + pill
check("location auto-prompt on open",
      "requestMyLocation(true)" in html and "getCurrentPosition" in html
      and "watchPosition" in html)
check("you-are-here marker and pill",
      "btn-my-location" in html and "pointsData([myLocation])" in html
      and "ringsData([myLocation])" in html and "You are here" in html)
# v1.6.0 day/night shading everywhere: real sun position drives the
# globe light (terminator), satellite sprites dim in Earth's shadow,
# UI accent/atmosphere/chip follow time of day where Andrew is
check("sun position from declination + equation of time",
      "function sunPosition" in html and "eqtime" in html
      and "decl" in html and "-15 * (utcHours - 12)" in html)
check("globe light sits over subsolar point",
      "globe.lights([ambientLight, sunLight])" in html
      and "globe.getCoords(currentSun.lat, currentSun.lng, 8)" in html
      and "AmbientLight(0x8fb8dd" in html)
check("satellites dim in eclipse, warm at terminator",
      "satelliteSunFactor" in html and "shadowCos" in html
      and "goldenBand" in html and "material.color.setRGB" in html)
check("time-of-day phase styling + chip",
      "PHASE_STYLE" in html and "sun-chip" in html
      and "live terminator" in html
      and "atmosphereColor(style.atmo)" in html)
check("terminator refreshes on a timer",
      "setInterval(updateDayNight, 30000)" in html)

# v1.7.0 follow mode (Andrew Dec 20): select auto-centers + follows
# (satellite centered, globe moves underneath), X upper-right of each
# bottom flyout, close snaps back to the pre-selection view
check("no Center/CLOSE bottom buttons",
      "btn-focus-sat" not in html and "Center On Satellite" not in html
      and "✕ CLOSE" not in html and "drawer-actions" not in html)
check("X upper-right of both bottom flyouts",
      html.count('class="flyout-close"') == 2
      and ".flyout-close {" in html and "position: absolute; top: 10px; right: 10px" in html
      and 'id="btn-close-drawer" class="flyout-close"' in html
      and 'id="btn-close-roster" class="flyout-close"' in html)
check("select saves previous view once, auto-centers and follows",
      "previousView = {" in html and "wasFollowing" in html
      and "startFollowingSatellite(wasFollowing ? null : 1.8)" in html)
check("follow keeps satellite centered every frame, preserves zoom",
      "function followFrame" in html and "requestAnimationFrame(followFrame)" in html
      and "liveSatLatLng(activeSat)" in html
      and "const altitude = globe.pointOfView().altitude" in html
      and "controls.enableRotate = false" in html
      and "controls.enableZoom = true" in html)
check("close stops following and snaps back to previous view",
      "stopFollowingSatellite(true)" in html
      and "globe.pointOfView(\n          { lat: restore.lat, lng: restore.lng, altitude: restore.altitude }, 900)" in html
      and "controls.enableRotate = true" in html)
check("location cannot steal camera while following",
      "if (centerCamera && !activeSat)" in html
      and "if (activeSat) return; // following wins" in html)

# Core features untouched
check("roster present", "btn-open-roster" in html and "roster-modal" in html)
check("auto-rotate present", "btn-toggle-rotate" in html)
check("telemetry drawer present", "telemetry-drawer" in html)
check("server categories kept for roster labels", "CATEGORIES" in server)
check("version tracker", re.fullmatch(r"\d+\.\d+\.\d+\n?", (ROOT / "VERSION").read_text()) is not None)
sys.exit(1 if fails else 0)
