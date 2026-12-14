# ETouch Web Studio — shared JSON-LD graph

One `@graph` per page, matching the pattern the reference site uses. The
graph always contains:

- `WebSite`      — the site entity (name, description, language)
- `WebPage`      — this page (name, description, breadcrumb, dates)
- `BreadcrumbList` — hierarchy
- `ImageObject`  — the social share image
- `LocalBusiness`— the business entity (NAP, geo, services, opening hours)

`LocalBusiness` is the one that matters most for AI assistants: it is what
lets an AI answer "who is ETouch Web Studio and what do they do?"

## Business facts used

- Name:        ETouch Web Studio
- Location:    Houston, Texas, United States
- Email:       info@etouchwebstudio.com
- Site:        https://etouchwebstudio.com/
- Service area: Houston metro + remote
- Founded:    2024

## If these change, update every page

- phone number (not currently published — add `telephone` when it exists)
- social profiles (add `sameAs` when they exist)
- exact founding year
- `areaServed` list

## Adding to a new page

Copy the `<script type="application/ld+json">` block, change `pageName`,
`pageDesc`, `pagePath`, `breadcrumbName`, and the `position` in the
BreadcrumbList.
