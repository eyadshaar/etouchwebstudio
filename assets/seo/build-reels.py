#!/usr/bin/env python3
"""
Build the project reel markup for the ETouch Web Studio showcase.

Each project gets a hover-scroll reel of real screenshots captured from
its live site. The frames are emitted twice inside .reel__strip so the
CSS animation has a seamless loop seam (it travels -50% of the strip).

Writes: assets/img/projects/_reels.json  (frame data for the HTML step)
"""
import json
import os

ROOT = "/Users/eddy/projects/etouchwebstudio"
OUT = os.path.join(ROOT, "assets/img/projects")

# slug -> (title, url, tag, blurb, category, facts, alt per frame)
PROJECTS = [
    {
        "slug": "etouch-computers",
        "title": "ETouch Computers",
        "url": "https://etouchcomputers.com/",
        "tag": "Computer repair · Houston, TX",
        "cat": "Marketing Sites",
        "type": "Service site",
        "blurb": "A repair shop site that leads with proof: 500+ devices repaired, a 4.9 rating on 127 reviews, and same-day service. Click-to-call on every screen.",
        "facts": [("Devices repaired", "500+"), ("Avg. rating", "4.9 ★"), ("Built in", "4 weeks")],
        "alts": [
            "ETouch Computers homepage — 'Technology You Trust, Service You Rely On' hero with certified technicians panel",
            "ETouch Computers services section — repair service cards and pricing",
            "ETouch Computers service area and coverage details",
        ],
    },
    {
        "slug": "computer-hospital",
        "title": "The Computer Hospital",
        "url": "https://computer-hospital-repair.pages.dev/",
        "tag": "Computer repair · Houston, TX",
        "cat": "Marketing Sites",
        "type": "Shop site",
        "blurb": "A walk-in repair shop with the price list up front and every service on its own page — built for someone whose laptop is already broken.",
        "facts": [("Service pages", "6"), ("Price on page 1", "Yes"), ("Built in", "3 weeks")],
        "alts": [
            "The Computer Hospital homepage — Houston computer repair since 1986",
            "The Computer Hospital pricing page — virus removal from $99, Windows reinstall $79",
            "The Computer Hospital services list",
        ],
    },
    {
        "slug": "data-doctors",
        "title": "Data Doctors Houston",
        "url": "https://datadoctorshouston.com/",
        "tag": "Data recovery · Houston, TX",
        "cat": "Marketing Sites",
        "type": "SEO landing site",
        "blurb": "A landing page for the Computer Hospital's data-recovery line — built to rank for the one search a scared person actually types, and to turn them into a walk-in.",
        "facts": [("Per-service pages", "5"), ("Primary keyword", "1"), ("Built in", "2 weeks")],
        "alts": [
            "Data Doctors Houston hero — data recovery promise with review proof",
            "Data Doctors Houston services — every device type they recover from",
            "Data Doctors Houston pricing and walk-in details",
        ],
    },
    {
        "slug": "phoenix-msp",
        "title": "Phoenix Solutions",
        "url": "https://phoenixmsp.com/",
        "tag": "Managed IT · Houston, TX",
        "cat": "Web Apps",
        "type": "Managed IT site",
        "blurb": "Managed IT for Houston small businesses — monitoring, security, and support, with a client-facing service dashboard for tickets and response times.",
        "facts": [("Ticket dashboard", "Included"), ("Client login", "Yes"), ("Built in", "6 weeks")],
        "alts": [
            "Phoenix Solutions managed IT homepage",
            "Phoenix Solutions service tiers and coverage",
            "Phoenix Solutions client support dashboard",
        ],
    },
    {
        "slug": "masonry",
        "title": "Nationwide Masonry",
        "url": "https://nationwide-masonry-v3.pages.dev/",
        "tag": "Multifamily masonry · 11 states",
        "cat": "Marketing Sites",
        "type": "Service-area site",
        "blurb": "A masonry subcontractor working across 11 states, so the site ships a service-area page per state — one page per market, each targeting its own local search.",
        "facts": [("Service areas", "11 states"), ("Static pages", "19"), ("Built in", "4 weeks")],
        "alts": [
            "Nationwide Masonry homepage — 'Built brick by brick, across 11 states'",
            "Nationwide Masonry masonry services and project gallery",
            "Nationwide Masonry service area coverage across 11 states",
        ],
    },
    {
        "slug": "rock-pool",
        "title": "The Rock Private Pool",
        "url": "https://rock-private-pool.pages.dev/",
        "tag": "Private pool & apartment · Beirut",
        "cat": "Motion & Ads",
        "type": "Booking site",
        "blurb": "A private pool and holiday apartment rental in Beirut, with an autoplaying hero video, a booking flow that runs to WhatsApp, and JSON-LD so local searches find it.",
        "facts": [("Hero video", "Autoplay"), ("Booking flow", "WhatsApp"), ("Built in", "4 weeks")],
        "alts": [
            "The Rock Private Pool homepage — 'Your own pool in Beirut' with autoplaying hero video",
            "The Rock Private Pool stays and booking options",
            "The Rock Private Pool photo gallery",
        ],
    },
    {
        "slug": "ads-houston",
        "title": "American Druze Society",
        "url": "https://adshoustonchapter-v2.pages.dev/",
        "tag": "Community · Houston, TX",
        "cat": "Motion & Ads",
        "type": "Multipage site",
        "blurb": "A community organisation site with programs, events, and board pages — an editorial build that keeps a century of history readable on a phone.",
        "facts": [("Pages", "6"), ("Image pipeline", "Optimised"), ("Built in", "3 weeks")],
        "alts": [
            "American Druze Society Houston Chapter homepage",
            "American Druze Society programs and center pages",
            "American Druze Society events and history",
        ],
    },
    {
        "slug": "gawee-jewelry",
        "title": "Gawee Jewelers",
        "url": "https://gawee-jewelry.pages.dev/",
        "tag": "Boutique storefront · Rice Village",
        "cat": "E-commerce",
        "type": "Storefront",
        "blurb": "An editorial storefront for a Houston boutique — a product grid that stays fast on mobile data, plus an appointment flow routed to the store calendar.",
        "facts": [("LCP", "0.9s"), ("Mobile-first", "Yes"), ("Built in", "4 weeks")],
        "alts": [
            "Gawee Jewelers homepage — editorial hero with certified diamonds, fine jewellery and Swiss and Japanese timepieces",
            "Gawee Jewelers jewellery collection grid",
            "Gawee Jewelers watches and gifts collection",
        ],
    },
    {
        "slug": "eurostone",
        "title": "Eurostone Marble",
        "url": "https://eurostone.pages.dev/",
        "tag": "Showroom brand · Houston, TX",
        "cat": "Branding",
        "type": "Brand site",
        "blurb": "A showroom brand site built around a project gallery — exceptional marble since 1989, told through the work rather than the adjectives.",
        "facts": [("Gallery projects", "24"), ("Inquiry flow", "Custom"), ("Built in", "5 weeks")],
        "alts": [
            "Eurostone Marble homepage — exceptional marble since 1989",
            "Eurostone Marble project gallery",
            "Eurostone Marble contact and inquiry",
        ],
    },
    {
        "slug": "andalus",
        "title": "Al Andalus Group",
        "url": "https://al-andalus-group.pages.dev/",
        "tag": "Weddings & events · Lebanon",
        "cat": "Motion & Ads",
        "type": "Showcase site",
        "blurb": "A wedding and events showcase with a full-bleed gallery — autoplaying hero video, a responsive gallery, and JSON-LD so local searches find it.",
        "facts": [("Hero video", "Autoplay"), ("Gallery", "Responsive"), ("Built in", "4 weeks")],
        "alts": [
            "Al Andalus Group homepage — weddings and events in Lebanon",
            "Al Andalus Group showcase gallery",
            "Al Andalus Group enquiry page",
        ],
    },
    {
        "slug": "virus-repair",
        "title": "CONTAIN Virus Repair",
        "url": "https://virus-repair.com/",
        "tag": "Virus & malware removal · Houston",
        "cat": "Motion & Ads",
        "type": "Dedicated microsite",
        "blurb": "A standalone site for virus and malware removal, so the fear-driven search has somewhere to land that isn't the general repair page.",
        "facts": [("Dedicated pages", "3"), ("Fear-first copy", "Yes"), ("Built in", "2 weeks")],
        "alts": [
            "CONTAIN Virus Repair homepage — find it, then remove it",
            "CONTAIN Virus Repair services — remote, in-lab and network sweeps",
            "CONTAIN Virus Repair pricing",
        ],
    },
]


def frames_for(slug):
    fs = sorted(
        f for f in os.listdir(OUT) if f.startswith(slug + "-") and f.endswith(".webp")
    )
    return fs


def main():
    data = []
    for p in PROJECTS:
        fs = frames_for(p["slug"])
        if not fs:
            print(f"!! no frames for {p['slug']} — skipping")
            continue
        p = dict(p)
        p["frames"] = fs
        data.append(p)

    with open(os.path.join(OUT, "_reels.json"), "w") as f:
        json.dump(data, f, indent=1)

    print(f"{len(data)} projects with frames:")
    for p in data:
        print(f"  {p['slug']:20} {len(p['frames'])} frames  cat={p['cat']}")


if __name__ == "__main__":
    main()
