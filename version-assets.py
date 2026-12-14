#!/usr/bin/env python3
"""Version the CSS and JS filenames, so the immutable cache is safe.

The site serves /assets/* with `max-age=31536000, immutable`. That is the
right header for a file whose name changes when its content changes, and
the wrong header for a file whose name never changes.

With a fixed name, a changed stylesheet is never picked up: the browser
has it cached for a year and the site keeps serving the old design. That
is not theoretical - it is what happened when the project cards were
made smaller: the new CSS was deployed, the deploy succeeded, and every
returning visitor still saw the old two-across cards.

So the fix is the one the cache header assumes: the filename carries a
hash of the file's contents.

    assets/css/style.css      ->  assets/css/style.<hash>.css
    assets/js/app.js          ->  assets/js/app.<hash>.js

and every reference in the HTML is rewritten to match. A changed file
gets a new name, a new URL, and the browser fetches it. An unchanged
file keeps its name, so the cache still does its job.

Usage:
    python3 version-assets.py          version and write in place
    python3 version-assets.py --check  report only, write nothing
"""

import hashlib
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent

# The files whose names carry the version, and the glob that finds the
# copies of them in the built site.
VERSIONED = [
    ("assets/css/style.css", "assets/css/style.*.css"),
    ("assets/js/app.js", "assets/js/app.*.js"),
    ("assets/js/contact.js", "assets/js/contact.*.js"),
]


def digest(path):
    """A short hash of the file's bytes - the first 10 hex characters."""
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()[:10]


def main():
    check = "--check" in sys.argv

    for source, pattern in VERSIONED:
        src = ROOT / source
        if not src.exists():
            print(f"  MISSING  {source}")
            continue

        version = digest(src)
        stem = src.parent / src.stem
        suffix = src.suffix
        target = stem.with_name(f"{src.stem}.{version}{suffix}")

        # remove the previous version of this file, if there is one
        for old in src.parent.glob(f"{src.stem}.*{suffix}"):
            if old != target:
                old.unlink()

        if not target.exists():
            target.write_bytes(src.read_bytes())
            if not check:
                print(f"  WROTE    {source} -> {target.name}")

    # rewrite the references in every HTML file
    htmls = list(ROOT.rglob("*.html"))
    changed = 0
    for html in htmls:
        text = html.read_text(encoding="utf-8")
        original = text

        for source, _ in VERSIONED:
            src = ROOT / source
            if not src.exists():
                continue
            version = digest(src)
            stem = src.stem
            suffix = src.suffix
            # The HTML refers to the assets by a RELATIVE path
            # ("assets/css/style.css"), while the script knows the
            # absolute one. So the match is on the relative path, and the
            # bare name and any OLD versioned name both match - a file
            # that was versioned before is re-pointed, not left stale.
            rel = f"{src.parent.name}/{src.stem}"
            # "assets/css/style.css" or "assets/css/style.<hash>.css"
            pattern = re.compile(
                re.escape(rel) + r"(?:\.[0-9a-f]{8,12})?" + re.escape(suffix))
            text = pattern.sub(f"{rel}.{version}{suffix}", text)

        if text != original:
            changed += 1
            if not check:
                html.write_text(text, encoding="utf-8")

    if not check:
        print(f"  {changed} HTML file(s) re-pointed at the new versions")


if __name__ == "__main__":
    main()
