# Product Marketing Context: Plus 15 (Calgary +15 Navigator)

Document version: 1.0 (auto-drafted 2026-11-29 from README, docs/store/listing.txt, growth.md, outreach.md, memory notes. Needs owner review.)

## 1. Product overview
- One-liner: Free Android app that gives indoor walking routes through Calgary's +15 skywalk network, naming every bridge.
- What it does: Routes on the City of Calgary's own +15 walkway/bridge data (109 buildings, 80+ bridges (86 City records, 80 routable), 16 km). Profiles: Fastest, Accessible (step-free), Mostly indoors. Live bridge-by-bridge guidance, network hours and closures, 130+ shops/food courts with hours, 3D view, saved routes, offline-capable routing, "Find nearest +15 entrance" from outside downtown, and "Ask +15" (AI Q&A about coffee/food/routes, via Cloudflare Worker + Gemini).
- Category (how people search): "Calgary +15 map", "+15 skywalk map", "Calgary indoor walking route", "Plus 15 app".
- Type: Consumer utility mobile app (Flutter). Android live on Google Play (v1.0.4 build 8); iOS/web/desktop code exists in repo but not shipped (verify).
- Business model: Free. No account, no ads, no tracking. No revenue today. Solo indie developer, independent of the City.
- Links: Play `com.plus15.plus15_navigator`; landing https://harshalpathak97.github.io/plus15/; preview video https://www.youtube.com/watch?v=xxW7FkKi67I

## 2. Audience
- Downtown Calgary office workers (meeting, gym, lunch without a coat).
- Visitors and conference-goers (TELUS Convention Centre, downtown hotels).
- Newcomers/students who exit the wrong door.
- Anyone downtown on cold/windy/icy days. Seasonal peak: first -20° cold snap through winter.
- Secondary multipliers: building managers, BIAs (Downtown Calgary / Calgary Downtown Association), Tourism Calgary, hotels, employers' HR/onboarding, accessibility groups, local media.

## 3. Problem
- The +15 has no good wayfinding: signage changes building to building, City map is a static PDF, entrances from the street are hard to find, hours differ per building.
- Cost: getting lost, going outside in -30°, missing meetings, accessibility barriers (stairs-only links).
- Why current options fall short: Google/Apple Maps don't route through the +15 reliably; the official PDF isn't searchable or live.

## 4. Positioning
- Differentiators: built on City of Calgary open data with cited edges; names each bridge; accessible/step-free profile; honest about outdoor legs and data gaps; no ads/tracking/account; works offline-ish.
- Proof points: 109 buildings, 80+ bridges, 130+ shops, 91% listing conversion (tiny sample), 178 closed-test testers.
- Voice: plain, practical, a bit dry-Calgary-humour ("It's -30°. You're in Bankers Hall."). Graphite neutrals + one teal accent. Light mode default. No purple, no AI-slop styling, real brand logos.

## 5. Current state (growth.md)
- Baseline 2026-11-09 (28 d): 25 impressions, 11 visitors, 10 install clicks, 9 acquisitions, 6 first opens, 7 MAU. Diagnosis: visibility problem, not conversion.
- Done: keyword title "Plus 15 Map: Calgary Skywalk", long description + FAQ, fr-CA listing, landing page on GitHub Pages, Pixel screenshots, unlisted YouTube preview, outreach drafts (r/Calgary, local outlets, Downtown/Tourism Calgary) prepared but not confirmed sent.
- Constraints: no analytics in the app (Play Console only); production in 1 country; user sends all outreach personally (never post for them); one person, limited time.

## 6. Goals
- Get from ~10 installs/month to a few hundred during this winter; build a repeatable, low-effort channel (search, local press, partners).
- Open question: any monetization or portfolio/credibility goal? (ask owner)

## Changelog
- 1.0 (2026-11-29): initial auto-draft.
