#!/usr/bin/env python3
"""Generate the searchable pages of the Plus 15 site (GitHub Pages, served from docs/).

Writes docs/b/<building>.html, docs/buildings.html, docs/hours.html,
docs/entrances.html, docs/accessible.html and docs/sitemap.xml from the same
data the app ships (assets/data/*.json, tool/curation.json).

Run from the repo root after the data changes:  python3 tool/build_site.py
"""
import datetime
import html
import json
import os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, 'docs')
SITE = 'https://harshalpathak97.github.io/plus15/'
PLAY = 'https://play.google.com/store/apps/details?id=com.plus15.plus15_navigator'
TODAY = datetime.date.today()
e = html.escape


def load(path):
    with open(os.path.join(ROOT, path), encoding='utf-8') as f:
        return json.load(f)


net = load('assets/data/network.json')
shops = load('assets/data/shops.json')
closures = load('assets/data/closures.json')
curation = load('tool/curation.json')

buildings = sorted((b for b in net['buildings'] if b['type'] != 'street'), key=lambda b: b['name'].lower())
by_id = {b['id']: b for b in buildings}
regions = {r['id']: r for r in net['regions']}
nodes = {n['id']: n for n in net['nodes']}
bridges = {b['number']: b for b in net['bridges']}
stairs_only = {s['bridge']: s['note'] for s in curation.get('stairsOnlyBridges', [])}

# Which buildings each node belongs to: its +15 regions, plus buildings that list the node directly.
node_buildings = defaultdict(set)
for n in net['nodes']:
    for r in n['regionIds']:
        node_buildings[n['id']].update(regions[r]['buildingIds'])
for b in net['buildings']:
    for n in b.get('nodeIds', []):
        node_buildings[n].add(b['id'])

neighbours = defaultdict(set)      # building -> buildings reachable over one +15 link
crossings = defaultdict(dict)      # building -> bridge number -> street it crosses
for edge in net['edges']:
    if edge['kind'] in ('street_transfer', 'street_exit'):
        continue
    ends = node_buildings[edge['from']] | node_buildings[edge['to']]
    for a in ends:
        neighbours[a].update(ends - {a})
        num = edge.get('bridgeNumber')
        if num and edge['kind'] == 'bridge' and bridges.get(num, {}).get('crossing'):
            crossings[a][num] = bridges[num]['crossing']
for r in net['regions']:
    for a in r['buildingIds']:
        neighbours[a].update(set(r['buildingIds']) - {a})

shops_in = defaultdict(list)
for s in shops:
    shops_in[s['buildingId']].append(s)


def active(c):
    start = c.get('start')
    return (start is None or datetime.date.fromisoformat(start) <= TODAY) and \
        (c.get('end') is None or datetime.date.fromisoformat(c['end']) > TODAY)


live_closures = [c for c in closures['closures'] if active(c)]

TYPE_WORD = {'office': 'office tower', 'hotel': 'hotel', 'parking': 'parkade', 'government': 'government building',
             'education': 'campus building', 'retail': 'shopping centre', 'convention': 'convention centre',
             'entertainment': 'venue', 'residential': 'residential tower', 'transit': 'transit stop',
             'landmark': 'landmark'}
H = net['hours']
HOURS_LINE = (f"The City lists the +15 as open {H['weekday'][0]}–{H['weekday'][1]} on weekdays and "
              f"{H['weekendHoliday'][0]}–{H['weekendHoliday'][1]} on weekends and holidays, closed December 25. "
              "Some buildings and bridges keep shorter hours.")


def play(medium):
    return f"{PLAY}&amp;referrer=utm_source%3Dsite%26utm_medium%3D{medium}"


def cta(medium, heading='Get the indoor route', text=None):
    text = text or ('Plus 15 finds the walkway route from any downtown building, names every bridge you cross, '
                    'and has step-free and Mostly indoors options. Free, no account, no ads.')
    return (f'<section class="cta-box"><h2>{e(heading)}</h2><p>{e(text)}</p>'
            f'<a class="badge" href="{play(medium)}"><img src="{{up}}img/google-play-badge.png" width="646" height="250" '
            f'alt="Get it on Google Play"></a></section>')


def page(path, title, desc, body, jsonld=None):
    up = '../' * path.count('/')
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>\n' if jsonld else ''
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}{path}">
<link rel="icon" href="{up}favicon.png">
<link rel="stylesheet" href="{up}site.css">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}og.png">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
{ld}</head>
<body>
<main>
<nav><a class="mark" href="{up}./">+15</a><a href="{up}buildings.html">Buildings</a><a href="{up}hours.html">Hours</a><a href="{up}entrances.html">Entrances</a><a href="{up}accessible.html">Step-free</a><a href="{play('nav')}">Get the app</a></nav>
{body.replace('{up}', up)}
<footer><p>Plus 15 is an independent app, not affiliated with or endorsed by The City of Calgary. Contains information licensed under the Open Government Licence – City of Calgary. Map data © OpenStreetMap contributors. Google Play and the Google Play logo are trademarks of Google LLC. Generated {TODAY.isoformat()} from the app's data. <a href="{up}privacy.html">Privacy policy</a>.</p></footer>
</main>
</body>
</html>
"""
    out = os.path.join(DOCS, path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8') as f:
        f.write(doc)
    return path


def link(bid):
    return f'<a href="{{up}}b/{bid}.html">{e(by_id[bid]["name"])}</a>'


def building_page(b):
    bid, name = b['id'], b['name']
    kind = TYPE_WORD.get(b['type'], 'building')
    near = sorted((n for n in neighbours[bid] if n in by_id), key=lambda n: by_id[n]['name'].lower())
    if not near:  # reached only through a dead-end link: point at the closest buildings instead
        near = sorted((o for o in by_id if o != bid and neighbours[o]),
                      key=lambda o: (by_id[o]['lat'] - b['lat']) ** 2 + (by_id[o]['lng'] - b['lng']) ** 2)[:3]
        near_h = 'Closest buildings on the +15'
    else:
        near_h = 'Connected by +15 to'
    parts = [f'<p class="muted"><a href="{{up}}buildings.html">All +15 buildings</a></p>',
             f'<h1>{e(name)} on the Calgary +15</h1>',
             f'<p>{e(name)} is a downtown Calgary {kind} on the +15 (Plus 15) skywalk network'
             + (f', at {e(b["address"])}' if b['address'] else '') + '.'
             + (f' Also known as {e(", ".join(b["aliases"]))}.' if b['aliases'] else '') + '</p>',
             f'<h2>{near_h}</h2><ul>' + ''.join(f'<li>{link(n)}</li>' for n in near) + '</ul>']
    if crossings[bid]:
        items = []
        for num, street in sorted(crossings[bid].items(), key=lambda kv: kv[1]):
            extra = ' (stairs only)' if num in stairs_only else ''
            items.append(f'<li>Over {e(street)}{extra}</li>')
        parts.append('<h2>+15 bridges from here</h2><ul>' + ''.join(sorted(set(items))) + '</ul>')
    mine = [c for c in live_closures if bid in c['targets'].get('buildings', [])
            or set(c['targets'].get('bridges', [])) & set(crossings[bid])]
    if mine:
        parts.append('<h2>Closures</h2><ul>' + ''.join(
            f'<li>{e(c["cityText"])} (City of Calgary, checked {e(c["retrieved"])})</li>' for c in mine) + '</ul>')
    if shops_in[bid]:
        rows = ''.join(f'<tr><td>{e(s["name"])}</td><td>{e(s["category"].capitalize())}</td>'
                       f'<td>{e(s["hours"] or "Hours not published")}</td></tr>'
                       for s in sorted(shops_in[bid], key=lambda s: s['name'].lower()))
        parts.append(f'<h2>Food, coffee and services in {e(name)}</h2>'
                     f'<table><tr><th>Place</th><th>Type</th><th>Hours</th></tr>{rows}</table>'
                     '<p class="muted">Hours change; check with the business before you go.</p>')
    parts.append(f'<h2>+15 hours</h2><p>{e(HOURS_LINE)} <a href="{{up}}hours.html">More on +15 hours</a>.</p>')
    parts.append(f'<p><a href="https://www.google.com/maps/search/?api=1&amp;query={b["lat"]},{b["lng"]}">'
                 f'{e(name)} on Google Maps</a></p>')
    parts.append(cta('building', f'Walk to {name} indoors'))
    shop_n = len(shops_in[bid])
    desc = (f'How {name} connects to Calgary\'s +15 skywalk: '
            + (f'linked to {", ".join(by_id[n]["name"] for n in near[:3])}' if near_h.startswith('Connected') else 'nearest +15 buildings')
            + (f', {shop_n} places to eat or shop with hours' if shop_n else '') + ', and indoor routes from anywhere downtown.')
    ld = {'@context': 'https://schema.org', '@type': 'Place', 'name': name,
          'geo': {'@type': 'GeoCoordinates', 'latitude': b['lat'], 'longitude': b['lng']},
          'containedInPlace': {'@type': 'Place', 'name': 'Calgary +15 Skywalk'}}
    if b['address']:
        ld['address'] = {'@type': 'PostalAddress', 'streetAddress': b['address'], 'addressLocality': 'Calgary',
                         'addressRegion': 'AB', 'addressCountry': 'CA'}
    return page(f'b/{bid}.html', f'{name}: +15 connections, food and hours | Plus 15', desc, '\n'.join(parts), ld)


pages = [building_page(b) for b in buildings]

# Buildings index
items = ''.join(f'<li>{link(b["id"])}' + (f' <span class="muted">({e(", ".join(b["aliases"]))})</span>' if b['aliases'] else '')
                + '</li>' for b in buildings)
pages.append(page('buildings.html', 'All Calgary +15 buildings: skywalk directory | Plus 15',
                  f'Every building on Calgary\'s +15 skywalk ({len(buildings)}), with what each connects to and the food and shops inside.',
                  f'<h1>Calgary +15 buildings</h1><p>All {len(buildings)} downtown buildings Plus 15 can route through, '
                  f'with their +15 connections, bridges and the food and services inside. Former names are in brackets.</p>'
                  f'<ul class="cols">{items}</ul>' + cta('buildings')))

# Hours
closure_rows = ''.join(f'<li>{e(c["cityText"])}' + (' (end date is an estimate)' if c.get('endIsEstimate') else '') + '</li>'
                       for c in live_closures) or '<li>No closures listed.</li>'
pages.append(page('hours.html', 'Calgary +15 hours and closures | Plus 15',
                  'When the Calgary +15 skywalk is open: weekday, weekend and holiday hours, December 25, and current bridge closures.',
                  f"""<h1>Calgary +15 hours</h1>
<table><tr><th>Day</th><th>+15 hours</th></tr>
<tr><td>Monday to Friday</td><td>{H['weekday'][0]} – {H['weekday'][1]}</td></tr>
<tr><td>Weekends and holidays</td><td>{H['weekendHoliday'][0]} – {H['weekendHoliday'][1]}</td></tr>
<tr><td>December 25</td><td>Closed</td></tr></table>
<p>These are the network hours published by <a href="https://www.calgary.ca/plus15">The City of Calgary</a>. The City notes that hours can change and that some bridges keep shorter hours or close on weekends and statutory holidays. Each building sets its own hours for its part of the +15, and per-bridge hours aren't published.</p>
<h2>Current +15 closures</h2>
<p class="muted">From the City's closure table, checked {e(closures['retrieved'])}.</p>
<ul>{closure_rows}</ul>
<p>The Plus 15 app routes around these closures and warns you when a route needs a building that's closed at the time you plan to walk.</p>
<h2>Shop and food court hours</h2>
<p>Shops and food courts on the +15 keep their own hours. Each <a href="{{up}}buildings.html">building page</a> lists the places inside with their hours.</p>
""" + cta('hours', 'Check if your route is open')))

# Entrances
with_doors = [b for b in buildings if b.get('entranceNodeIds')]
rows = ''.join(f'<tr><td>{link(b["id"])}</td><td>{e(b["address"]) or "—"}</td></tr>'
               for b in with_doors if b['address'])
pages.append(page('entrances.html', 'How to get into the Calgary +15 from the street | Plus 15',
                  'Where to enter Calgary\'s +15 skywalk from the street: how the entrances work and which downtown buildings to walk into.',
                  f"""<h1>How to get into the +15 from the street</h1>
<p>The +15 runs about 15 feet above the street, on the second level of most downtown towers. To get in, walk into the lobby of a connected building and take the escalator, stairs or elevator up one level.</p>
<p>Not every building is on the +15, and some lobbies only connect on certain sides. The surest way in is a building that's on the network. {len(with_doors)} buildings in Plus 15 have a mapped street entrance; these are the ones with a published address:</p>
<table><tr><th>Building</th><th>Address</th></tr>{rows}</table>
<p>The full list is on the <a href="{{up}}buildings.html">buildings page</a>.</p>
""" + cta('entrances', 'Find the nearest +15 entrance', 'In the app, Find nearest +15 entrance walks you along the sidewalk to the closest way in, then guides you inside bridge by bridge.')))

# Step-free
stair_items = ''.join(f'<li>{e(note.split(" on the ", 1)[-1].rstrip("."))}</li>' for note in stairs_only.values())
pages.append(page('accessible.html', 'Step-free and wheelchair routes on the Calgary +15 | Plus 15',
                  'Getting around Calgary\'s +15 skywalk without stairs: which links are stairs only and how to plan a step-free route.',
                  f"""<h1>Step-free routes on the +15</h1>
<p>Most +15 bridges are step-free, but a few links have stairs only. The official City map marks these:</p>
<ul>{stair_items}</ul>
<p>Plus 15 has an <strong>Accessible</strong> route option that avoids these stairs-only links. Getting up to the +15 level from the street uses each building's own elevators, which keep the building's hours.</p>
<p>The City publishes the official map and accessibility notes at <a href="https://www.calgary.ca/plus15">calgary.ca/plus15</a>.</p>
""" + cta('accessible', 'Plan a step-free route')))

# Sitemap
urls = ['', 'privacy.html'] + pages
with open(os.path.join(DOCS, 'sitemap.xml'), 'w', encoding='utf-8') as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    f.writelines(f'<url><loc>{SITE}{u}</loc><lastmod>{TODAY.isoformat()}</lastmod></url>\n' for u in urls)
    f.write('</urlset>\n')

print(f'{len(pages)} pages + sitemap ({len(urls)} urls)')
