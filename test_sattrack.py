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
check("past trail dimmer and thinner than future",
      "dimTrailColor" in html and "stroke: 1.5" in html
      and "stroke: 2.8" in html and "d.stroke" in html)
check("trail legend explains been vs going",
      "trail-legend" in html and "where it's been" in html
      and "where it's going" in html)
check("orbit direction arrowheads on both halves",
      "drawOrbitArrows" in html and "ConeGeometry" in html
      and "clearOrbitArrows" in html and "trail.past" in html
      and "trail.future" in html)
check("arrow tangent uses wide baseline",
      "coords[idx + span]" in html and "coords[idx - span]" in html)
# Core features untouched
check("roster present", "btn-open-roster" in html and "roster-modal" in html)
check("auto-rotate present", "btn-toggle-rotate" in html)
check("telemetry drawer present", "telemetry-drawer" in html)
check("server categories kept for roster labels", "CATEGORIES" in server)
check("version tracker", re.fullmatch(r"\d+\.\d+\.\d+\n?", (ROOT / "VERSION").read_text()) is not None)
sys.exit(1 if fails else 0)
