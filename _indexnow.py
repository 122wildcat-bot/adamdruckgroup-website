#!/usr/bin/env python3
"""Ping IndexNow with URLs changed in the latest deploy."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HOST = "adamdruckgroup.com"
SITE = f"https://{HOST}"
ENDPOINT = "https://api.indexnow.org/indexnow"
SKIP_PREFIXES = ("images/", ".git/", ".github/", "_tests/")
SKIP_SUFFIXES = (".py", ".cjs", ".md", ".json", ".yml", ".yaml")


def find_key():
    keys = sorted(ROOT.glob("*.txt"))
    for path in keys:
        name = path.stem
        if path.name in {"robots.txt", "llms.txt", "CNAME"}:
            continue
        if len(name) >= 8 and all(ch in "0123456789abcdef" for ch in name.lower()):
            value = path.read_text(encoding="utf-8").strip()
            if value == name:
                return name
    raise SystemExit("IndexNow key file not found")


def git_changed(before, after):
    if not before or set(before) == {"0"}:
        return None
    result = subprocess.run(
        ["git", "diff", "--name-only", before, after],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def file_to_url(path):
    if path == "index.html":
        return f"{SITE}/"
    if path.endswith("/index.html"):
        return f"{SITE}/{path[: -len('index.html')]}"
    if path.endswith(".html"):
        return f"{SITE}/{path}"
    if path in {"sitemap.xml", "llms.txt", "robots.txt"}:
        return f"{SITE}/{path}"
    return None


def sitemap_urls():
    sitemap = ROOT / "sitemap.xml"
    if not sitemap.is_file():
        return []
    urls = []
    for line in sitemap.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith("<loc>") and line.endswith("</loc>"):
            urls.append(line[5:-6])
    return urls


def urls_for_changes(changed):
    if changed is None:
        return sitemap_urls()
    urls = []
    sitemap_changed = False
    for path in changed:
        if path.startswith(SKIP_PREFIXES) or path.endswith(SKIP_SUFFIXES):
            if path == "sitemap.xml":
                sitemap_changed = True
            continue
        if path == "sitemap.xml":
            sitemap_changed = True
        url = file_to_url(path)
        if url:
            urls.append(url)
    if sitemap_changed:
        urls.extend(sitemap_urls())
    # Keep order, drop duplicates, IndexNow accepts up to 10,000 URLs.
    seen = set()
    unique = []
    for url in urls:
        if url not in seen:
            seen.add(url)
            unique.append(url)
    return unique


def ping(key, urls):
    payload = {
        "host": HOST,
        "key": key,
        "keyLocation": f"{SITE}/{key}.txt",
        "urlList": urls,
    }
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        ENDPOINT,
        data=data,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.status, response.read().decode("utf-8", "replace")


def main():
    key = find_key()
    before = os.environ.get("INDEXNOW_BEFORE", "")
    after = os.environ.get("INDEXNOW_AFTER", "HEAD")
    if not before:
        parent = subprocess.run(
            ["git", "rev-parse", f"{after}~1"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        if parent.returncode == 0:
            before = parent.stdout.strip()
    changed = git_changed(before, after)
    urls = urls_for_changes(changed)
    if not urls:
        print("No public URLs to submit.")
        return
    print(f"Submitting {len(urls)} URL(s) to IndexNow")
    last_error = None
    for attempt in range(1, 6):
        try:
            status, body = ping(key, urls)
            print(f"IndexNow HTTP {status}")
            if body:
                print(body)
            if status in {200, 202}:
                return
            last_error = f"HTTP {status}"
        except urllib.error.HTTPError as err:
            last_error = f"HTTP {err.code}: {err.read().decode('utf-8', 'replace')}"
            print(last_error)
            if err.code in {200, 202}:
                return
        except urllib.error.URLError as err:
            last_error = str(err)
            print(last_error)
        time.sleep(attempt * 8)
    raise SystemExit(f"IndexNow ping failed: {last_error}")


if __name__ == "__main__":
    sys.exit(main())
