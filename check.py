#!/usr/bin/env python3
"""Re-fetch every source and report quotes that are no longer on the page."""
import html, json, pathlib, re, sys, urllib.request

def text(page):
    page = re.sub(r'(?s)<(script|style)\b.*?</\1>', '', page)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^<>]+>', ' ', page)))

stale, pages = 0, {}
for f in json.loads((pathlib.Path(__file__).parent / 'facts.json').read_text()):
    try:
        if f['url'] not in pages:
            req = urllib.request.Request(f['url'], headers={'User-Agent': 'Mozilla/5.0 (fact check)'})
            pages[f['url']] = text(urllib.request.urlopen(req, timeout=60).read().decode('utf-8', 'replace'))
        ok = f['quote'] in pages[f['url']]
        status = 'OK' if ok else 'GONE'
    except Exception as e:
        ok, status = False, f'UNREACHABLE ({e})'
    stale += not ok
    print(f"{status:5} {f['id']}: {f['quote']}")
sys.exit(1 if stale else 0)
