#!/usr/bin/env python3
"""
SatTrack 3D - Interactive Earth Globe Satellite Tracker
Port: 8102 (Served via Tailscale HTTPS on port 8450)
"""

import os
import sys
import json
import time
import urllib.request
import urllib.parse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
CACHE_FILE = BASE_DIR / "satellite_cache.json"
PORT = 8102
HOST = "127.0.0.1"

# Curated satellite categories
CATEGORIES = {
    "stations": {
        "url": "https://celestrak.org/NORAD/elements/gp.php?GROUP=stations&FORMAT=tle",
        "category": "Space Stations",
        "color": "#fbbf24",
        "icon": "🚀",
        "limit": 10
    },
    "science": {
        "url": "https://celestrak.org/NORAD/elements/gp.php?GROUP=science&FORMAT=tle",
        "category": "Science & Space",
        "color": "#c084fc",
        "icon": "🔭",
        "limit": 15
    },
    "weather": {
        "url": "https://celestrak.org/NORAD/elements/gp.php?GROUP=weather&FORMAT=tle",
        "category": "Weather & Climate",
        "color": "#00e5ff",
        "icon": "⛅",
        "limit": 20
    },
    "gps": {
        "url": "https://celestrak.org/NORAD/elements/gp.php?GROUP=gps-ops&FORMAT=tle",
        "category": "GPS & Navigation",
        "color": "#10b981",
        "icon": "🌐",
        "limit": 24
    },
    "starlink": {
        "url": "https://celestrak.org/NORAD/elements/gp.php?GROUP=starlink&FORMAT=tle",
        "category": "Starlink Constellation",
        "color": "#38bdf8",
        "icon": "🛰️",
        "limit": 45
    }
}

def parse_tle(tle_text, cat_key, meta):
    lines = [l.strip() for l in tle_text.splitlines() if l.strip()]
    satellites = []
    i = 0
    limit = meta.get("limit", 20)
    count = 0

    while i < len(lines) - 2 and count < limit:
        line0 = lines[i]
        line1 = lines[i+1]
        line2 = lines[i+2]

        if line1.startswith("1 ") and line2.startswith("2 "):
            name = line0.strip()
            norad_id = line1[2:7].strip()
            satellites.append({
                "name": name,
                "norad_id": norad_id,
                "line1": line1,
                "line2": line2,
                "category_key": cat_key,
                "category": meta["category"],
                "color": meta["color"],
                "icon": meta["icon"]
            })
            count += 1
            i += 3
        else:
            i += 1

    return satellites

def get_all_satellites():
    now = time.time()
    # Check cache (2 hours TTL)
    if CACHE_FILE.exists():
        try:
            with open(CACHE_FILE, "r") as f:
                cached = json.load(f)
                if now - cached.get("timestamp", 0) < 7200:
                    return cached.get("satellites", [])
        except Exception as e:
            print(f"[!] Error reading cache: {e}")

    all_sats = []
    headers = {"User-Agent": "SatTrack3D/1.0"}

    for cat_key, meta in CATEGORIES.items():
        try:
            req = urllib.request.Request(meta["url"], headers=headers)
            with urllib.request.urlopen(req, timeout=6) as resp:
                text = resp.read().decode("utf-8")
                sats = parse_tle(text, cat_key, meta)
                all_sats.extend(sats)
                print(f"[*] Loaded {len(sats)} satellites for {cat_key}")
        except Exception as e:
            print(f"[!] Error loading {cat_key}: {e}")

    # Save cache
    try:
        with open(CACHE_FILE, "w") as f:
            json.dump({"timestamp": now, "count": len(all_sats), "satellites": all_sats}, f)
    except Exception as e:
        print(f"[!] Failed to write cache: {e}")

    return all_sats

class SatTrackHandler(BaseHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/satellites":
            qs = urllib.parse.parse_qs(parsed.query)
            cat = qs.get("category", ["all"])[0].lower()

            sats = get_all_satellites()
            if cat != "all":
                sats = [s for s in sats if s["category_key"] == cat]

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok", "count": len(sats), "satellites": sats}).encode("utf-8"))
            return

        if path == "/api/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "running", "service": "SatTrack 3D", "port": PORT}).encode("utf-8"))
            return

        if path == "/" or path == "/index.html":
            file_path = STATIC_DIR / "index.html"
            if file_path.exists():
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                with open(file_path, "rb") as f:
                    self.wfile.write(f.read())
                return

        self.send_response(404)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"Not Found")

if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), SatTrackHandler)
    print(f"[*] SatTrack 3D Server listening on http://{HOST}:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    server.server_close()
