#!/usr/bin/env python3
"""
Generate the showcase section HTML with real hover-scroll project reels.

Writes a fragment to assets/seo/_showcase.html, and splices it into
index.html between the <!--SHOWCASE_START--> and <!--SHOWCASE_END--> markers.
"""
import json
import os

ROOT = "/Users/eddy/projects/etouchwebstudio"
REELS = os.path.join(ROOT, "assets/img/projects/_reels.json")
FRAG = os.path.join(ROOT, "assets/seo/_showcase.html")
INDEX = os.path.join(ROOT, "index.html")

# category -> ordered list of project slugs
CATEGORIES = [
    ("Marketing Sites", ["etouch-computers", "computer-hospital", "data-doctors", "masonry"]),
    ("Web Apps & Booking", ["phoenix-msp", "rock-pool", "andalus"]),
    ("E-commerce & Retail", ["gawee-jewelry", "eurostone"]),
    ("Branding & Content", ["virus-repair", "ads-houston"]),
]


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;"))


def reel_html(p):
    frames = p["frames"]
    alts = p.get("alts", [])
    n = len(frames)
    # duration scales with frame count so the scroll speed feels constant
    dur = max(6, round(n * 2.6))
    imgs = []
    # One copy only — app.js clones the strip for the seamless loop seam.
    for i, f in enumerate(frames):
        alt = alts[i % len(alts)] if alts else f"{p['title']} screenshot"
        imgs.append(
            f'        <img src="assets/img/projects/{f}" alt="{esc(alt)}" '
            f'loading="lazy" decoding="async" width="1440" height="900">'
        )
    body = "\n".join(imgs)
    return f"""      <article class="project-card reveal" data-reel>
        <a class="reel" href="{esc(p['url'])}" target="_blank" rel="noopener"
           aria-label="Visit {esc(p['title'])} — live site">
          <span class="reel__live"><i aria-hidden="true"></i>Live site</span>
          <div class="reel__track" style="--reel-dur:{dur}s">
            <div class="reel__strip">
{body}
            </div>
          </div>
          <span class="reel__hint">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 5v14M5 12l7 7 7-7"/></svg>
            Hover to scroll
            <span class="reel__count">{n} views</span>
          </span>
        </a>
        <div class="project-card__body">
          <span class="project-card__type">{esc(p['type'])}</span>
          <h3>{esc(p['title'])}</h3>
          <p>{esc(p['blurb'])}</p>
          <div class="project-card__facts">
            {''.join(f'<span><b>{esc(v)}</b>{esc(k)}</span>' for k, v in p['facts'])}
          </div>
          <a class="project-card__link" href="{esc(p['url'])}" target="_blank" rel="noopener">
            Visit live site
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>
          </a>
        </div>
      </article>"""


def main():
    data = {p["slug"]: p for p in json.load(open(REELS))}

    tabs = []
    panels = []
    for cat, slugs in CATEGORIES:
        present = [s for s in slugs if s in data]
        if not present:
            continue
        cid = cat.lower().replace(" ", "-").replace("&", "and")
        tab_id = f"tab-{cid}"
        panel_id = f"panel-{cid}"
        first = cat == CATEGORIES[0][0]

        tab = (f'        <button class="showcase__tab" role="tab" id="{tab_id}" '
               f'aria-controls="{panel_id}" aria-selected="{"true" if first else "false"}" '
               f'tabindex="{0 if first else -1}">{esc(cat)}</button>')
        tabs.append(tab)

        cards = "\n".join(reel_html(data[s]) for s in present)
        panel = f"""      <div class="showcase__panel{' is-active' if first else ''}" role="tabpanel" id="{panel_id}" aria-labelledby="{tab_id}"{' hidden' if not first else ''}>
        <div class="project-grid">
{cards}
        </div>
      </div>"""
        panels.append(panel)

    frag = f"""<!--SHOWCASE_START-->
<section class="section section--dark" id="showcase">
  <div class="wrap">
    <div class="section-head reveal">
      <span class="eyebrow eyebrow--center">Real work</span>
      <h2>Live sites we built, shown as they are</h2>
      <p class="lead">Every project below is running right now on the open internet. Hover any card to scroll through the real pages — nothing here is a mockup.</p>
    </div>

    <div class="showcase reveal">
      <div class="showcase__tabs" role="tablist" aria-label="Project categories">
{chr(10).join(tabs)}
      </div>

{chr(10).join(panels)}
    </div>
  </div>
</section>
<!--SHOWCASE_END-->"""

    with open(FRAG, "w") as f:
        f.write(frag)

    # splice into index.html between markers
    html = open(INDEX).read()
    start = html.find("<!--SHOWCASE_START-->")
    end = html.find("<!--SHOWCASE_END-->")
    if start == -1 or end == -1:
        print("!! markers not found in index.html — wrote fragment only")
        return
    new = html[:start] + frag + html[end + len("<!--SHOWCASE_END-->"):]
    with open(INDEX, "w") as f:
        f.write(new)

    print(f"Showcase written: {len(CATEGORIES)} tabs, "
          f"{sum(len([s for s in sl if s in data]) for _, sl in CATEGORIES)} project cards")


if __name__ == "__main__":
    main()
