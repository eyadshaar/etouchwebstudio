#!/usr/bin/env python3
"""Check that every page points at assets that exist, and that the
versioned assets are the current ones.

The site serves /assets/* with `immutable, max-age=31536000`. That is
correct for a file whose name changes when its content changes. It is
dangerous for a file whose name never changes: a changed stylesheet is
never picked up, because the browser still has last year's copy cached
for a year.

So the check is that no page refers to a plain `style.css` or `app.js`
anymore - it must carry the content hash - and that the hash in the page
is the hash of the file on disk.

Usage:
    python3 check-assets.py
"""

import hashlib
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent

# source -> the pattern a page must match
VERSIONED = {
    "assets/css/style.css": r"assets/css/style\.[0-9a-f]{8,12}\.css",
    "assets/js/app.js": r"assets/js/app\.[0-9a-f]{8,12}\.js",
    "assets/js/contact.js": r"assets/js/contact\.[0-9a-f]{8,12}\.js",
}

# the unversioned name that must never appear in a page
BARE = [
    r"assets/css/style\.css",
    r"assets/js/app\.js",
    r"assets/js/contact\.js",
]

problems = []


def digest(path):
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()[:10]


def main():
    # the current hash of each source file
    current = {}
    for source in VERSIONED:
        src = ROOT / source
        if src.exists():
            current[source] = digest(src)

    # every asset a page refers to must exist on disk
    pages = sorted(ROOT.glob("*.html"))
    if not pages:
        print("no pages found - nothing to check")
        return 1

    checked = 0
    for page in pages:
        text = page.read_text(encoding="utf-8")

        # 1. no bare (unversioned) asset reference
        for bare in BARE:
            if re.search(bare, text):
                problems.append(
                    f"{page.name}: refers to {bare} without a version - "
                    f"run version-assets.py, or the browser will keep the "
                    f"old file cached for a year"
                )

        # 2. the version in the page must be the current one
        for source, pattern in VERSIONED.items():
            if source not in current:
                continue
            want = current[source]
            found = re.findall(pattern, text)
            if not found:
                # not every page uses every asset, so only complain when
                # the page uses the asset AT ALL
                bare_use = re.search(
                    re.escape(source).replace(r"\.", r"\.") + r"(\?|$)",
                    text)
                if bare_use:
                    problems.append(
                        f"{page.name}: uses {source} with no version hash")
                continue
            checked += 1
            for f in found:
                # the hash inside the filename, not the whole filename
                m = re.search(r"\.([0-9a-f]{8,12})\.", f)
                got = m.group(1) if m else ""
                if got != want:
                    problems.append(
                        f"{page.name}: points at an OLD {source} ({got}) - "
                        f"the current one is {want}. Run version-assets.py."
                    )

        # 3. every referenced asset must exist
        for ref in re.findall(r'(?:href|src)="(assets/[^"]+)"', text):
            if not (ROOT / ref).exists():
                problems.append(f"{page.name}: {ref} does not exist")

        # 4. the markup must BALANCE. A stray close does not break the
        #    page - it moves half the cards out of the grid, and they
        #    render full width. The page looks fine, so nothing catches
        #    it except a check.
        depth = 0
        for m in re.finditer(r"<(/?)div\b[^>]*>", text):
            if m.group(1) == "":
                depth += 1
            else:
                depth -= 1
                if depth < 0:
                    problems.append(
                        f"{page.name}: a </div> with nothing to close at "
                        f"char {m.start()} - half the cards may be outside "
                        f"the grid")
                    depth = 0
                    break
        if depth != 0:
            problems.append(
                f"{page.name}: {depth} <div> never closed - part of the "
                f"page is outside its container")

        # 5. every project card must be inside the project grid. The
        #    grid's own close is found by counting the divs, not by
        #    matching the first </div> - a regex stops at the first one
        #    it sees, which is inside the first card.
        gi = text.find('<div class="project-grid">')
        if gi > -1:
            depth = 0
            j = gi
            close = None
            while True:
                no = text.find('<div', j + 1)
                nc = text.find('</div>', j + 1)
                if nc == -1:
                    break
                if no != -1 and no < nc:
                    depth += 1
                    j = no
                else:
                    if depth == 0:
                        close = nc
                        break
                    depth -= 1
                    j = nc
            if close is None:
                problems.append(f"{page.name}: the project grid is never closed")
            else:
                inside = len(re.findall(
                    r'<article class="project-card', text[gi:close]))
                total = len(re.findall(r'<article class="project-card', text))
                if inside != total:
                    problems.append(
                        f"{page.name}: {total - inside} of {total} project "
                        f"cards are OUTSIDE the project grid - they will "
                        f"render full width instead of in the row"
                    )

    if problems:
        print(f"{len(problems)} PROBLEM(S):")
        for p in problems:
            print(f"  - {p}")
        print("\nthe deploy is blocked. fix these and run it again.")
        return 1

    print(f"{len(pages)} pages checked, {checked} versioned references")
    print("  every asset reference carries its content hash")
    print("  every referenced asset exists on disk")
    print("  no page points at a stale version")
    print("  the markup balances and every card is inside the grid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
