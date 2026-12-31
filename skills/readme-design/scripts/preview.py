#!/usr/bin/env python3
"""Check a README and screenshot it as GitHub renders it.

Needs an authenticated `gh`. Screenshots also need Chromium or Chrome.
Exits 1 if a check finds an error, 2 if rendering fails.
"""

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

CSS = "https://cdn.jsdelivr.net/npm/github-markdown-css@5/github-markdown.min.css"
BROWSERS = ("chromium", "chromium-browser", "google-chrome-stable", "google-chrome",
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
WIDTHS = {"phone": 390, "desktop": 980}
THEMES = {"dark": 0, "light": 1}  # Blink's preferredColorScheme values
PAGE = 1800
MAX_PAGES = 20
WORKERS = 4


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.images, self.ids, self.headings = [], [], set(), []
        self.heading = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        for key in ("id", "name"):
            if a.get(key):
                self.ids.add(a[key].removeprefix("user-content-"))
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])
        if tag == "img":
            self.images.append((a.get("data-canonical-src") or a.get("src") or "", a.get("alt")))
        if tag == "source" and a.get("srcset"):
            self.links += [part.split()[0] for part in a["srcset"].split(",") if part.split()]
        if re.fullmatch(r"h[1-6]", tag):
            self.heading = ""

    def handle_data(self, data):
        if self.heading is not None:
            self.heading += data

    def handle_endtag(self, tag):
        if re.fullmatch(r"h[1-6]", tag) and self.heading is not None:
            self.headings.append(self.heading)
            self.heading = None


def like_github(body):
    """Undo the ways the API's HTML differs from a README on github.com."""
    def box(match):
        kind = match[1].lower()
        return (f'<div class="markdown-alert markdown-alert-{kind}">'
                f'<p class="markdown-alert-title">{kind.title()}</p>\n<p>{match[2]}</div>')
    # The API links the <img> inside <picture>, which makes browsers ignore <source>.
    body = re.sub(r"<picture>.*?</picture>",
                  lambda m: re.sub(r"</?a\b[^>]*>", "", m[0]), body, flags=re.S)
    # Open every <details> so its contents are captured too.
    body = re.sub(r"<details(?![^>]*\bopen\b)", "<details open", body)
    # It also leaves `[!NOTE]` as text instead of an alert box.
    return re.sub(r"<blockquote>\s*<p[^>]*>\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*(.*?)</blockquote>",
                  box, body, flags=re.S)


def slugs(headings):
    """GitHub's heading anchors, including the -1, -2 suffixes on repeats."""
    seen, out = {}, set()
    for text in headings:
        slug = re.sub(r"[^\w\- ]", "", text.strip().lower()).replace(" ", "-")
        n = seen.get(slug, 0)
        seen[slug] = n + 1
        out.add(f"{slug}-{n}" if n else slug)
    return out


def check(source, page, readme, root):
    errors = []
    anchors = page.ids | slugs(page.headings)
    for url in dict.fromkeys(page.links + [src for src, _ in page.images]):
        parts = urlsplit(url)
        if parts.scheme or parts.netloc:
            continue
        if not parts.path:
            if parts.fragment and unquote(parts.fragment) not in anchors:
                errors.append(f"broken jump link: {url}")
            continue
        path = unquote(parts.path)
        target = root / path.lstrip("/") if path.startswith("/") else readme.parent / path
        if not target.exists():
            errors.append(f"missing local file: {url}")
    errors += [f"image without alt text: {src}" for src, alt in page.images if not alt]
    prose = re.sub(r"^(```|~~~).*?^\1", "", source, flags=re.S | re.M)
    if "<!--" in prose:
        errors.append("HTML comment left in the README")
    return errors


def write_doc(doc, body, base, width, offset):
    doc.write_text(
        f'<!doctype html><meta charset="utf-8"><base href="{base}/">'
        f'<link rel="stylesheet" href="{CSS}">'
        "<style>:root{color-scheme:light dark}html,body{margin:0;overflow:hidden;"
        "background:light-dark(#fff,#0d1117)}"
        f"article.markdown-body{{box-sizing:border-box;width:{width}px;padding:16px;margin-top:-{offset}px}}</style>"
        f'<article class="markdown-body">{body}</article>'
        "<script>onload=()=>document.documentElement.dataset.height="
        "document.querySelector('article').offsetHeight</script>", encoding="utf-8")


def run_browser(browser, doc, width, *flags):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        return subprocess.run(
            [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
             f"--user-data-dir={profile}", "--virtual-time-budget=15000",
             f"--window-size={max(width, 500)},{PAGE}", *flags, doc.as_uri()],
            capture_output=True, text=True, timeout=120)


def screenshots(browser, body, readme, out):
    """Capture every page; returns False if any capture failed."""
    base = readme.parent.as_uri()
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(WORKERS) as pool:
        def measure(item):
            size, width = item
            doc = Path(tmp) / f"{size}.html"
            write_doc(doc, body, base, width, 0)
            found = re.search(r'data-height="(\d+)"', run_browser(browser, doc, width, "--dump-dom").stdout)
            return -(-int(found[1]) // PAGE) if found else 0

        def capture(job):
            size, width, n, theme = job
            doc = Path(tmp) / f"{size}-{theme}-{n}.html"
            write_doc(doc, body, base, width, n * PAGE)
            shot = out / f"{size}-{theme}-{n + 1}.png"
            shot.unlink(missing_ok=True)
            run_browser(browser, doc, width, f"--blink-settings=preferredColorScheme={THEMES[theme]}",
                        f"--screenshot={shot}")
            return shot

        jobs = []
        for (size, width), pages in zip(WIDTHS.items(), pool.map(measure, WIDTHS.items())):
            if not pages:
                print(f"error: could not measure the page at {size} width")
                return False
            if pages > MAX_PAGES:
                print(f"note: {size} is {pages} pages long; capturing the first {MAX_PAGES}")
            jobs += [(size, width, n, theme) for n in range(min(pages, MAX_PAGES)) for theme in THEMES]
        shots = list(pool.map(capture, jobs))
    ok, seen = True, {}
    for shot in shots:
        if not shot.exists():
            print(f"error: no screenshot written for {shot.name}")
            ok = False
            continue
        print(shot)
        twin = seen.setdefault(shot.read_bytes(), shot)
        if twin is not shot:
            print(f"error: {shot.name} is identical to {twin.name}")
            ok = False
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("readme", type=Path, nargs="?", default=Path("README.md"))
    ap.add_argument("--out", type=Path, help="directory for screenshots; omit to only run the checks")
    args = ap.parse_args()

    readme = args.readme.resolve()
    source = readme.read_text(encoding="utf-8")
    top = subprocess.run(["git", "-C", str(readme.parent), "rev-parse", "--show-toplevel"],
                         capture_output=True, text=True)
    root = Path(top.stdout.strip()) if top.returncode == 0 else readme.parent

    # "gfm" mode is for comments: it turns every wrapped source line into a <br>.
    api = subprocess.run(["gh", "api", "markdown", "--input", "-"], capture_output=True, text=True,
                         input=json.dumps({"text": source, "mode": "markdown"}))
    if api.returncode:
        print(f"GitHub could not render it: {api.stderr.strip()}", file=sys.stderr)
        return 2

    page = Page()
    page.feed(api.stdout)
    errors = check(source, page, readme, root)
    for error in errors:
        print(f"error: {html.unescape(error)}")
    print(f"{len(errors)} error(s), {len(page.headings)} headings, {len(page.images)} images")

    if args.out:
        browser = next(filter(None, map(shutil.which, BROWSERS)), None)
        if browser:
            args.out.mkdir(parents=True, exist_ok=True)
            if not screenshots(browser, like_github(api.stdout), readme, args.out.resolve()):
                return 2
        else:
            print("no Chromium or Chrome found; view the page in another browser")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
