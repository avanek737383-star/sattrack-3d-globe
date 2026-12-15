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
# v1.2.0 orbit line: one solid current-orbit ring, direction arrows,
# no dashed/vanishing segments, no past-vs-future duplication
check("solid orbit line, no dashes",
      "pathDashLength" not in html and "pathDashGap" not in html
      and "pathDashAnimateTime" not in html)
check("current orbit only, one period from now",
      "2 * Math.PI / satrec.no" in html and "m = -20" not in html)
check("orbit direction arrowheads",
      "drawOrbitArrows" in html and "ConeGeometry" in html
      and "clearOrbitArrows" in html)
# Core features untouched
check("roster present", "btn-open-roster" in html and "roster-modal" in html)
check("auto-rotate present", "btn-toggle-rotate" in html)
check("telemetry drawer present", "telemetry-drawer" in html)
check("server categories kept for roster labels", "CATEGORIES" in server)
check("version tracker", re.fullmatch(r"\d+\.\d+\.\d+\n?", (ROOT / "VERSION").read_text()) is not None)
sys.exit(1 if fails else 0)
