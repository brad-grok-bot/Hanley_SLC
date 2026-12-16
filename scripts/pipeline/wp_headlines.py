#!/usr/bin/env python3
"""Step 4 (local module): pull headline + excerpt (never full text) from a WordPress news site category via /wp-json/wp/v2/posts.
For paywalled outlets this keeps to the free headline/summary rule. Check robots.txt allows /wp-json/ before use.
Usage: wp_headlines.py METRO SITE CATEGORY_ID TAG [--after 2024-01-01] [--pages 30]   -> work/METRO/wp_<TAG>.json"""
import json, sys, subprocess, re, html
from common import wdir, BROWSER_UA
code, site, cat, tag = sys.argv[1:5]
after = sys.argv[sys.argv.index('--after') + 1] if '--after' in sys.argv else '2024-01-01'
pages = int(sys.argv[sys.argv.index('--pages') + 1]) if '--pages' in sys.argv else 30
out = []
for p in range(1, pages + 1):
    u = f'https://{site}/wp-json/wp/v2/posts?categories={cat}&per_page=100&page={p}&after={after}T00:00:00&_fields=date,link,title,excerpt'
    r = subprocess.run(['curl', '-sL', '-m', '60', '-A', BROWSER_UA, u], capture_output=True, text=True)
    try: data = json.loads(r.stdout)
    except Exception: print('stop', p, r.stdout[:120]); break
    if not isinstance(data, list) or not data: break
    for o in data:
        ex = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', o['excerpt']['rendered']))).strip()
        out.append(dict(url=o['link'], date=o['date'][:10], title=html.unescape(o['title']['rendered']), excerpt=ex[:400]))
    if len(data) < 100: break
json.dump(out, open(f'{wdir(code)}/wp_{tag}.json', 'w'), indent=0, ensure_ascii=False)
print(tag, len(out), 'posts since', after)
