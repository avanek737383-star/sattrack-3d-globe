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
check("fetches all satellites", "fetch('/api/satellites')" in html)
# Header reserves room for the launcher Awake + close overlay
check("header reserve for Awake overlay", "padding-right: 210px" in html)
check("brand + badge present", "SatTrack 3D" in html and "LIVE ORBITS" in html)
# Core features untouched
check("roster present", "btn-open-roster" in html and "roster-modal" in html)
check("auto-rotate present", "btn-toggle-rotate" in html)
check("telemetry drawer present", "telemetry-drawer" in html)
check("server categories kept for roster labels", "CATEGORIES" in server)
check("version tracker", re.fullmatch(r"\d+\.\d+\.\d+\n?", (ROOT / "VERSION").read_text()) is not None)
sys.exit(1 if fails else 0)
