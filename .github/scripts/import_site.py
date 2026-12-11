#!/usr/bin/env python3
"""Import a complete static Film By Asif portfolio from its public Vercel site.

The GitHub Pages build has no Vercel serverless functions, so the six public
Facebook video covers are downloaded as regular JPG assets instead.
"""
import html
import json
import pathlib
import re
import time
import urllib.parse
import urllib.request
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parents[2]
CONF = json.loads((ROOT / ".github/portfolio-manifest.json").read_text(encoding="utf-8"))
ORIGIN = CONF["source"].rstrip("/") + "/"
FILES = CONF["static_files"]
THUMB_DIR = pathlib.Path("assets/video-thumbnails")
UA = "Mozilla/5.0 (compatible; FilmByAsifPortfolioBackup/1.0)"

class MetaParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = {}
    def handle_starttag(self, tag, attrs):
        if tag != "meta":
            return
        d = dict(attrs)
        key = d.get("property") or d.get("name")
        if key and key not in self.tags:
            self.tags[key] = d.get("content", "")

def download(url, *, user_agent=UA, attempts=4):
    last = None
    for attempt in range(attempts):
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": user_agent,
                "Accept": "*/*",
            })
            with urllib.request.urlopen(req, timeout=45) as response:
                result = response.read()
            if len(result) < 20:
                raise ValueError("Unusually short response")
            return result
        except Exception as exc:
            last = exc
            print("Retry", attempt + 1, urllib.parse.urlsplit(url).path, str(exc), flush=True)
            if attempt + 1 < attempts:
                time.sleep(2 * (attempt + 1))
    raise RuntimeError("Unable to fetch " + url + ": " + str(last))

def checked_path(rel):
    out = (ROOT / rel).resolve()
    if not out.is_relative_to(ROOT) or rel.startswith("/"):
        raise ValueError("Unsafe file path")
    return out

def save(rel, raw):
    path = checked_path(rel)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    print("Saved", rel, len(raw), "bytes", flush=True)

def check(rel, raw):
    if rel.endswith(".webp") and not (raw.startswith(b"RIFF") and raw[8:12] == b"WEBP"):
        raise ValueError("Invalid WebP asset: " + rel)
    if rel.endswith(".html") and b"<html" not in raw[:1000].lower():
        raise ValueError("Invalid HTML page: " + rel)

def facebook_thumbnail(url):
    page = download(url, user_agent="facebookexternalhit/1.1").decode("utf-8", "replace")
    p = MetaParser()
    p.feed(page)
    cover = html.unescape(p.tags.get("og:image", ""))
    parsed = urllib.parse.urlsplit(cover)
    if parsed.scheme != "https" or not (parsed.hostname or "").endswith(".fbcdn.net"):
        raise ValueError("Could not verify public Facebook thumbnail")
    return download(cover, user_agent="facebookexternalhit/1.1")

assert len(FILES) == len(set(FILES)), "Duplicate source paths in manifest"
assert len([p for p in FILES if p.endswith(".webp")]) == 56, "Unexpected photo count"
assert len(CONF["video_urls"]) == 6, "Unexpected video count"

for rel in FILES:
    url = urllib.parse.urljoin(ORIGIN, urllib.parse.quote(rel))
    data = download(url)
    check(rel, data)
    if rel == "gallery.js":
        original = b'cover.src="/api/film-thumbnail?film="+(i+1);'
        replacement = b'cover.src="assets/video-thumbnails/film-"+(i+1)+".jpg";'
        if data.count(original) != 1:
            raise ValueError("Unexpected source code: static thumbnails cannot be wired")
        data = data.replace(original, replacement)
    save(rel, data)

for n, url in enumerate(CONF["video_urls"], start=1):
    try:
        cover = download(urllib.parse.urljoin(ORIGIN, "api/film-thumbnail?film=" + str(n)), attempts=3)
        if not cover.startswith(b"\xff\xd8\xff"):
            raise ValueError("Expected JPEG cover")
    except Exception as exc:
        print("Vercel cover endpoint failed, falling back to Facebook:", n, str(exc), flush=True)
        cover = facebook_thumbnail(url)
    if not cover.startswith(b"\xff\xd8\xff"):
        raise ValueError("Invalid JPEG video cover " + str(n))
    save(str(THUMB_DIR / ("film-" + str(n) + ".jpg")), cover)

# All original browser assets exist; the only server route was replaced above.
for rel in FILES:
    assert checked_path(rel).is_file(), "Missing " + rel
for n in range(1, 7):
    assert checked_path(str(THUMB_DIR / ("film-" + str(n) + ".jpg"))).is_file()
gallery = checked_path("gallery.js").read_text(encoding="utf-8")
assert "/api/film-thumbnail?film=" not in gallery, "GitHub Pages cannot run Vercel API"
assert "assets/video-thumbnails/film-" in gallery
print("PASS: 65 static site files + 6 Facebook covers are present and validated.")
