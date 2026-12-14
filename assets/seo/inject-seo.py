#!/usr/bin/env python3
"""
ETouch Web Studio — SEO head injection.

Adds to every page:
  - canonical link
  - og:url / og:locale / og:image / og:image:alt / og:image:width+height
  - twitter:card / twitter:title / twitter:description / twitter:image
  - theme-color
  - JSON-LD @graph (WebSite, WebPage, BreadcrumbList, ImageObject, LocalBusiness)

Idempotent: re-running replaces the previous block instead of duplicating.

Usage:  python3 assets/seo/inject-seo.py [--check]
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

SITE = "https://etouchwebstudio.com/"
LOGO = SITE + "assets/img/logo.png"
MODIFIED = "2026-11-30"
FOUNDED = "2024"

# Business facts — keep in sync with assets/seo/README.md
BUSINESS = {
    "name": "ETouch Web Studio",
    "legalName": "ETouch Web Studio",
    "url": SITE,
    "logo": LOGO,
    "email": "info@etouchwebstudio.com",
    "image": LOGO,
    "description": "Web design and web app studio in Houston, Texas. We build fast, conversion-focused websites and web apps for local businesses.",
    "priceRange": "$$",
    "foundingDate": FOUNDED,
    "address": {
        "@type": "PostalAddress",
        "addressLocality": "Houston",
        "addressRegion": "TX",
        "addressCountry": "US",
    },
    "geo": {
        "@type": "GeoCoordinates",
        "latitude": 29.7604,
        "longitude": -95.3698,
    },
    "areaServed": [
        {"@type": "City", "name": "Houston"},
        {"@type": "AdministrativeArea", "name": "Texas"},
        {"@type": "Country", "name": "United States"},
    ],
    "openingHoursSpecification": [{
        "@type": "OpeningHoursSpecification",
        "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
        "opens": "09:00",
        "closes": "18:00",
    }],
    "knowsAbout": [
        "Web design", "Web application development", "Local SEO", "Cloudflare Workers",
        "Web hosting", "E-commerce", "Branding", "Video production",
    ],
    "hasOfferCatalog": {
        "@type": "OfferCatalog",
        "name": "Services",
        "itemListElement": [
            {
                "@type": "Offer",
                "itemOffered": {
                    "@type": "Service",
                    "name": "Website Design and Development",
                    "description": "Marketing websites built for local search and conversion, with SEO foundations, fast mobile-first pages, and click-to-call.",
                    "serviceType": "Web design",
                    "areaServed": {"@type": "City", "name": "Houston"},
                },
            },
            {
                "@type": "Offer",
                "itemOffered": {
                    "@type": "Service",
                    "name": "Web Application Development",
                    "description": "Client portals, booking systems, quote and job dashboards, and ordering applications with real accounts and role-based permissions.",
                    "serviceType": "Web application development",
                    "areaServed": {"@type": "City", "name": "Houston"},
                },
            },
            {
                "@type": "Offer",
                "itemOffered": {
                    "@type": "Service",
                    "name": "Website Redesign and Rescue",
                    "description": "Diagnosis and repair of slow, broken, or underperforming websites, prioritising fixes by real cost in calls and traffic.",
                    "serviceType": "Website rescue",
                    "areaServed": {"@type": "City", "name": "Houston"},
                },
            },
            {
                "@type": "Offer",
                "itemOffered": {
                    "@type": "Service",
                    "name": "Hosting and Support",
                    "description": "Managed hosting, uptime monitoring, patching, and performance maintenance after launch.",
                    "serviceType": "Web hosting",
                    "areaServed": {"@type": "City", "name": "Houston"},
                },
            },
        ],
    },
}

# page file -> (path, page name, meta description, breadcrumb label, position)
PAGES = {
    "index.html": (
        "/",
        "Websites & Web Apps for Local Business in Houston",
        "ETouch Web Studio builds fast, conversion-focused websites and web apps for local businesses in Houston. Fixed scope, fixed price, two to six weeks to launch.",
        "Home",
        1,
    ),
    "services.html": (
        "/services.html",
        "Web Design, Web App & Hosting Services in Houston",
        "Websites, web apps, rescue work, and hosting for local businesses. Fixed scope and fixed price before the build starts — see what each service includes.",
        "Services",
        2,
    ),
    "work.html": (
        "/work.html",
        "Selected Work & Case Studies",
        "Live website and web app projects for local businesses, with the measured outcomes: traffic, calls, and load time after launch.",
        "Work",
        2,
    ),
    "pricing.html": (
        "/pricing.html",
        "Website & Web App Pricing",
        "Transparent package pricing for websites and web apps, including what's included at each tier and what hosting costs after launch.",
        "Pricing",
        2,
    ),
    "about.html": (
        "/about.html",
        "About ETouch Web Studio",
        "How ETouch Web Studio works: fixed scope, fixed price, no lock-in, and answers to the questions local business owners ask most.",
        "About",
        2,
    ),
    "contact.html": (
        "/contact.html",
        "Contact & Free Site Audit",
        "Request a free audit of your website. We'll tell you what it's costing you in calls and traffic — and whether you even need a rebuild.",
        "Contact",
        2,
    ),
    "help.html": (
        "/help.html",
        "How to Use This Site",
        "Guidance for clients using the ETouch Web Studio site: editing content, requesting changes, and what happens next in a project.",
        "How to use this site",
        2,
    ),
}


def build_graph(page_name, page_desc, page_path, crumb_label, position):
    page_url = SITE + page_path.lstrip("/") if page_path != "/" else SITE
    crumbs = [{"@type": "ListItem", "position": 1, "name": "Home", "item": SITE}]
    if position > 1:
        crumbs.append({
            "@type": "ListItem",
            "position": position,
            "name": crumb_label,
            "item": page_url,
        })

    business = dict(BUSINESS)
    business.update({
        "@type": "LocalBusiness",
        "@id": SITE + "#business",
        "name": BUSINESS["name"],
        "url": SITE,
    })

    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": SITE + "#website",
                "url": SITE,
                "name": "ETouch Web Studio — Web Design & Development in Houston",
                "description": "Web design and web app studio in Houston, Texas, building fast websites and web applications for local businesses.",
                "inLanguage": "en-US",
                "publisher": {"@id": SITE + "#business"},
                "potentialAction": {
                    "@type": "SearchAction",
                    "target": {
                        "@type": "EntryPoint",
                        "urlTemplate": SITE + "search?q={search_term_string}",
                    },
                    "query-input": "required name=search_term_string",
                },
            },
            {
                "@type": "WebPage",
                "@id": page_url + "#webpage",
                "url": page_url,
                "name": page_name,
                "description": page_desc,
                "isPartOf": {"@id": SITE + "#website"},
                "about": {"@id": SITE + "#business"},
                "primaryImageOfPage": {"@id": SITE + "#primaryimage"},
                "breadcrumb": {"@id": page_url + "#breadcrumb"},
                "inLanguage": "en-US",
                "dateModified": MODIFIED,
                "potentialAction": {
                    "@type": "ReadAction",
                    "target": [page_url],
                },
            },
            {
                "@type": "ImageObject",
                "@id": SITE + "#primaryimage",
                "url": LOGO,
                "contentUrl": LOGO,
                "inLanguage": "en-US",
                "width": 512,
                "height": 512,
                "caption": "ETouch Web Studio",
            },
            {
                "@type": "BreadcrumbList",
                "@id": page_url + "#breadcrumb",
                "itemListElement": crumbs,
            },
            business,
        ],
    }


def head_block(page_name, page_desc, page_path, crumb_label, position):
    page_url = SITE + page_path.lstrip("/") if page_path != "/" else SITE
    schema = json.dumps(build_graph(page_name, page_desc, page_path, crumb_label, position), indent=2)
    return f"""<link rel="canonical" href="{page_url}">
<meta property="og:url" content="{page_url}">
<meta property="og:locale" content="en_US">
<meta property="og:image" content="{LOGO}">
<meta property="og:image:alt" content="ETouch Web Studio — web design and web apps in Houston, Texas">
<meta property="og:image:width" content="512">
<meta property="og:image:height" content="512">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{page_name}">
<meta name="twitter:description" content="{page_desc}">
<meta name="twitter:image" content="{LOGO}">
<meta name="theme-color" content="#05070f">
<script type="application/ld+json">
{schema}
</script>
"""


def inject(html, block):
    """Remove any previously injected block, then insert the new one before </head>."""
    # strip existing canonical / og / twitter / theme-color / ld+json that we manage
    html = re.sub(r'\s*<link rel="canonical"[^>]*>', "", html)
    html = re.sub(r'\s*<meta property="og:(url|locale|image|image:alt|image:width|image:height)"[^>]*>', "", html)
    html = re.sub(r'\s*<meta name="twitter:(card|title|description|image)"[^>]*>', "", html)
    html = re.sub(r'\s*<meta name="theme-color"[^>]*>', "", html)
    html = re.sub(r'\s*<script type="application/ld\+json">.*?</script>', "", html, flags=re.S)
    # also drop og:url/og:locale we may have added inline in index.html originally
    html = html.replace(f'<meta property="og:url" content="{SITE}">', "")

    html = html.replace("</head>", block + "</head>", 1)
    return html


def main():
    check_only = "--check" in sys.argv
    changed = []
    for fname, (path, name, desc, crumb, pos) in PAGES.items():
        full = os.path.join(ROOT, fname)
        if not os.path.exists(full):
            print(f"  !! missing {fname}")
            continue
        src = open(full, encoding="utf-8").read()
        block = head_block(name, desc, path, crumb, pos)
        out = inject(src, block)
        if out != src:
            changed.append(fname)
            if not check_only:
                open(full, "w", encoding="utf-8").write(out)

    if check_only:
        print("Pages missing SEO head:", changed or "none")
    else:
        print("Updated:", ", ".join(changed) if changed else "nothing")
        print(f"Total pages processed: {len(PAGES)}")


if __name__ == "__main__":
    main()
