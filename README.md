# ETouch Web Studio

Marketing site for **ETouch Web Studio** — a Houston studio that builds websites
and web apps for local businesses. Not connected to Etouch Computers; it is a
separate studio selling to local business owners.

- **Account:** ACC #2 — Eddyshaar@gmail.com (`802bc7bcc08691a9c620397cf3241d69`)
- **Pages project:** `etouchwebstudio`
- **Live:** https://etouchwebstudio.com · https://www.etouchwebstudio.com
- **Contact form:** posts to `/api/contact` → Pages Function → `etouch-mailer` Worker → email

## Pages

| File | Purpose |
|---|---|
| `index.html` | Home — hero, services, selected work, process, stack, CTA |
| `services.html` | Websites, web apps, rescue job, FAQ |
| `work.html` | Six case studies with outcome numbers |
| `pricing.html` | Three fixed-price packages + money FAQ |
| `about.html` | Three non-negotiables + how we work |
| `contact.html` | Enquiry form + details |
| `help.html` | How to use this site (required page) |

Every page carries the canonical `Site by Etouch Sites` footer signature.

## Design

Built on the **house standard** (`~/projects/pestmaster-houston`): the
bone/ink ramp system, Archivo / Inter / JetBrains Mono, the
`site-header` + `eyebrow` + `btn--primary` + `section--alt` + `cta-band`
class vocabulary, and the `.accent` coloured word inside the h1.

ETouch brand colours: navy `#0f1f3d` + electric blue `#1a56db`.

Reveal motion uses the `.js`-gated rect sweep with `.d1`–`.d4` stagger —
**not** IntersectionObserver (IO fired 0/31 in a real browser).

## Structure

```
assets/css/style.css      single stylesheet, all tokens in :root
assets/js/app.js          nav toggle + reveal sweep + FAQ accordion
assets/js/contact.js      form submit handler
assets/img/logo.png       ETouch logo
functions/api/contact.js  Pages Function — POST /api/contact
mailer/src/index.js       etouch-mailer Worker (owns the send_email binding)
mailer/wrangler.toml      Worker config
```

## Deploy

**Repository:** https://github.com/eyadshaar/etouchwebstudio
(public). Every push to `main` deploys through GitHub Actions — the
workflow versions the assets, checks the pages, deploys the site and
deploys the mailer Worker. The Cloudflare token lives in the repository as
an Actions secret, encrypted; it is not in the code and not in any log.

To deploy by hand instead:

```bash
./deploy.sh
```

which does the same three steps in the same order. The steps are not
optional:

| step | what it does |
|---|---|
| `version-assets.py` | the CSS and JS filenames carry a hash of their contents |
| `check-assets.py` | refuses to deploy a stale reference, a missing file, unbalanced markup, or a card outside its grid |
| `wrangler pages deploy` | the site |
| `wrangler deploy --config mailer/wrangler.toml` | the mailer Worker, which owns the `send_email` binding |

### Why the versioning matters

`/assets/*` is served `immutable, max-age=31536000`. That is the right
header for a file whose name changes when its content changes, and the
wrong one for a file whose name never does. With a fixed name, a changed
stylesheet is never picked up: the browser keeps last year's copy for a
year and the deploy looks like it did nothing. So the filename carries
the hash — `style.d46d9da1b4.css` — and a changed file gets a new URL.

`~/projects/.deploy-helper.sh etouchwebstudio` prints the account details.

## Status: LIVE ✅

- **https://etouchwebstudio.com** — 200, Google Trust Services cert, HTTP→HTTPS 301
- **https://www.etouchwebstudio.com** — 200, own cert
- Pages domain status: `active` / validation `active` (both)
- Mail intact: 5 MX + exactly 1 SPF, unchanged through the cutover

## DNS records (as built)

| Type | Name | Content | Proxy |
|---|---|---|---|
| CNAME | `@` | `etouchwebstudio.pages.dev` | Proxied |
| CNAME | `www` | `etouchwebstudio.pages.dev` | Proxied |
| MX ×5 | `@` | `eforward1–5.registrar-servers.com` | DNS only |
| TXT | `@` | `v=spf1 include:spf.efwd.registrar-servers.com ~all` | DNS only |

The apex is a CNAME (not an A record) — Pages requires it, and CNAME
flattening resolves it at the edge. Namecheap's parking A record
(`192.64.119.67`) and the `www` CNAME to `parkingpage.namecheap.com` were
deleted.

## Credentials

| Token | File | Scope |
|---|---|---|
| `acc2-full` | `~/.cf-multi/snapshots/acc2-full.toml` | **DNS read/write** on `etouchwebstudio.com` + `Zone\|Edit` |
| `acc2` | keychain `cf-acc2` | Pages only (project create, domain attach, deploy) |

Both are needed: `acc2-full` for DNS, `acc2` for Pages. The new token is
zone-scoped, so it **lost** the Pages permission the old one had — the
old keychain token still covers that side.

```bash
export CLOUDFLARE_ACCOUNT_ID="802bc7bcc08691a9c620397cf3241d69"
export CLOUDFLARE_API_TOKEN="$(security find-generic-password -s cf-acc2 -w)"
cd ~/projects/etouchwebstudio
npx wrangler pages deploy . --project-name=etouchwebstudio --branch=main
```

For DNS changes, use the `acc2-full` token instead.

## Mail: outbound works, inbound needs one more token row

### OUTBOUND — ✅ LIVE, FREE

Sending from `info@etouchwebstudio.com` works on the Workers Free plan.

| Piece | Where |
|---|---|
| Sending domain | `etouchwebstudio.com` onboarded, id `94a193c98c2d47f8a75b33527599511a` |
| DKIM | `cf-bounce._domainkey.etouchwebstudio.com` (selector `cf-bounce`) — published, resolving |
| Sending SPF | `cf-bounce.etouchwebstudio.com` → `v=spf1 include:_spf.mx.cloudflare.net ~all` |
| DMARC | `_dmarc.etouchwebstudio.com` → `v=DMARC1; p=reject;` |
| Destination | `eddyshaar@gmail.com` — **verified, no click needed** |
| Worker | `etouch-mailer` (`mailer/`), owns the `[[send_email]]` binding, secret `MAIL_TO` |
| Service binding | Pages `etouchwebstudio` → `MAILER` → `etouch-mailer` (production + preview) |

Verified live: quota `200/day`, `recipient_mode: "verified_only"`,
reputation `healthy`. A test message was delivered end-to-end through
`https://etouchwebstudio.com/api/contact`.

**The free tier only sends to verified destination addresses.** The contact
form mails exactly one address, so it stays free. Mailing *customers* as
`info@` needs Workers Paid ($5/mo) — that line is unchanged and was never
touched.

### INBOUND — needs one more token row

Email **Routing** (receive at `info@` / `hello@` / `sales@` / `eddy@` →
`eddyshaar@gmail.com`) is free and unlimited, but every **zone-level**
routing endpoint returns `403 10000` with the `etouch-mail` token:

```
GET  /zones/{z}/email/routing            -> 10000
POST /zones/{z}/email/routing/dns        -> 10000
GET  /zones/{z}/email/routing/rules      -> 10000
```

The token has the **Account-level** email rows but not the **zone-level**
ones. Add these two, in the **"DNS & Zones"** group of the token editor:

| Dashboard row | Permission id |
|---|---|
| Zone → **Email Routing Settings → Edit** | `...zone.email.routing.config.update` |
| Zone → **Email Routing Rules → Edit** | `...zone.email.routing.rule.create` |

Once those are on the token, the rest is a short API sequence:
1. `POST /zones/{z}/email/routing/dns` → replaces the apex MX + SPF with
   `route1/2/3.mx.cloudflare.net` and the routing SPF (this is the step
   that hands the apex over from Namecheap — approved 2026-11-28)
2. `POST /zones/{z}/email/routing/rules` → one catch-all rule
   `info@` / `hello@` / `sales@` / `eddy@` → the verified destination
3. Confirm `MX` = 3 `route*.mx.cloudflare.net`, apex SPF = routing SPF

⚠️ **Apex MX is still Namecheap's** `eforward1-5.registrar-servers.com`,
so inbound at `info@` still forwards via Namecheap today. Both can coexist
until the routing DNS is written.

## Credentials

| Token | File | Scope |
|---|---|---|
| `acc2-mail` | `~/.cf-multi/snapshots/acc2-mail.toml` | Email (account-level), Workers scripts, Pages |
| `acc2-full` | `~/.cf-multi/snapshots/acc2-full.toml` | DNS read/write on the zone + `Zone\|Edit` |
| `acc2` | keychain `cf-acc2` | Pages only |

DNS writes need `acc2-full`; email and Workers need `acc2-mail`.

```bash
export CLOUDFLARE_ACCOUNT_ID="802bc7bcc08691a9c620397cf3241d69"
export CLOUDFLARE_API_TOKEN="$(sed -n 's/.*api_token = "\([^"]*\)".*/\1/p' ~/.cf-multi/snapshots/acc2-mail.toml)"
cd ~/projects/etouchwebstudio
npx wrangler pages deploy . --project-name=etouchwebstudio --branch=main

cd mailer
npx wrangler deploy --config wrangler.toml
```

## Content

All copy is placeholder written for a web design studio. Replace with real
studio copy, real case studies, and real testimonials before launch.
The pricing figures and the testimonial quotes are illustrative, not real.
