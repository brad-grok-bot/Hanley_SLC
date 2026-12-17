#!/usr/bin/env python3
"""Pull post titles + excerpts from a WordPress site's public REST API (/wp-json/wp/v2/posts) for a metro's search terms.
Only for sites whose robots.txt allows AI agents (checked here). Polite: one request at a time with a pause; stops on 429/403.
Usage: wp_pull.py METRO BASE_URL OUTNAME --terms "a|b|c" [--after 2021-01-01] [--filter REGEX]
       -> work/METRO/OUTNAME.json  [{url, date, title, excerpt}]  (filter REGEX is applied to title+excerpt)"""
import html, json, os, re, sys, time, urllib.parse, urllib.request
from common import wdir, ai_disallowed

code, base, outname = sys.argv[1], sys.argv[2].rstrip('/'), sys.argv[3]
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
terms = [t for t in arg('--terms', '').split('|') if t]
after = arg('--after', '2021-01-01'); flt = re.compile(arg('--filter'), re.I) if arg('--filter') else None
if ai_disallowed(base + '/'): sys.exit('robots.txt disallows AI agents: ' + base)
UA = {'User-Agent': 'research-client contact@example.com'}
clean = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))).strip()
out = os.path.join(wdir(code), outname + '.json')
posts = {p['url']: p for p in (json.load(open(out)) if os.path.exists(out) else [])}
for t in terms:
    page = 1
    while True:
        q = urllib.parse.urlencode(dict(search=t, per_page=100, page=page, after=after + 'T00:00:00', _fields='link,date,title,excerpt'))
        try:
            with urllib.request.urlopen(urllib.request.Request(f'{base}/wp-json/wp/v2/posts?{q}', headers=UA), timeout=40) as r:
                rows = json.load(r); total = int(r.headers.get('X-WP-TotalPages') or 1)
        except urllib.error.HTTPError as e:
            if e.code == 400: break  # past the last page
            print('stop', t, page, e.code); total = 0; break
        for p in rows:
            rec = dict(url=p['link'], date=p['date'][:10], title=clean(p['title']['rendered']), excerpt=clean(p['excerpt']['rendered'])[:400])
            if not flt or flt.search(rec['title'] + ' ' + rec['excerpt']): posts[rec['url']] = rec
        print(t, 'page', page, '/', total, 'kept', len(posts), flush=True)
        if page >= total: break
        page += 1; time.sleep(2)
    time.sleep(2)
json.dump(sorted(posts.values(), key=lambda p: p['date'], reverse=True), open(out, 'w'), indent=0, ensure_ascii=False)
print('saved', len(posts), '->', out)
