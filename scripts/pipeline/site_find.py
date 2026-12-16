#!/usr/bin/env python3
"""Find and validate official websites for a metro's local firms that have none, and read the HQ address off the site.
For each firm: a handful of domains derived from the firm name (.com/.co), robots.txt check (skip and log if it disallows
AI agents), homepage + /contact fetch, then validation: the page title/site name must carry the firm's distinctive name and the
page must not be a parked/for-sale domain. Nothing is written to the db: output is work/METRO/site_candidates.json for review.
Usage: site_find.py METRO [--firms "A|B"] [--try '{"Firm": ["domain.com", ...]}'] [--extra names.txt]
  --try: test these domains instead of derived ones. --extra: names not (yet) in the db, one per line (e.g. a CRM list to
  check for local HQs); output goes to site_candidates_extra.json."""
import json, re, subprocess, sys, urllib.robotparser, concurrent.futures as cf
from common import hcg, metro, wdir, BROWSER_UA
code = sys.argv[1]; m = metro(code)
ONLY = set(sys.argv[sys.argv.index('--firms') + 1].split('|')) if '--firms' in sys.argv else None
AI_UA = ['ClaudeBot', 'Claude-User', 'Claude-SearchBot', 'anthropic-ai', 'GPTBot', 'ChatGPT-User', 'CCBot']
STOP = {'the', 'llc', 'inc', 'co', 'corp', 'corporation', 'company', 'companies', 'cos', 'group', 'lp', 'ltd', 'and'}
SOFT = {'partners', 'capital', 'properties', 'property', 'holdings', 'development', 'developments', 'investments', 'investment',
        'management', 'real', 'estate', 'advisors', 'equities', 'equity', 'realty', 'residential', 'ventures', 'fund', 'associates', 'housing'}
PARKED = re.compile(r'domain (is )?for sale|buy this domain|hugedomains|godaddy|sedo|parked|this domain may be for sale|dan\.com', re.I)
CITY = '|'.join(re.escape(c) for c in sorted(m['cities'], key=len, reverse=True))
ADDR = re.compile(rf"\d{{2,6}}[^<>]{{3,80}}?\b({CITY}),?\s*(?:CA|California)\.?\s*(9\d{{4}})", re.I)


def curl(u, t=15):
    r = subprocess.run(['curl', '-sL', '-m', str(t), '-A', BROWSER_UA, '-o', '-', '-w', '\n%{http_code} %{url_effective}', u],
                       capture_output=True, text=True, errors='ignore').stdout
    body, _, tail = r.rpartition('\n'); code_, _, eff = tail.partition(' ')
    return code_, eff, body


def words(name):
    w = re.findall(r'[a-z0-9]+', name.lower().replace('&', ' and ').replace("'", ''))
    return [x for x in w if x not in STOP]


def domains(name):
    w = words(name); core = [x for x in w if x not in SOFT] or w[:1]
    c = []
    for parts in (w, core, w[:2], core + w[len(core):len(core) + 1]):
        if parts:
            c += [''.join(parts), '-'.join(parts)]
    if len(w) > 1: c.append(w[0] + ''.join(x[0] for x in w[1:]))  # e.g. kennedywilson -> kw? keep initial-ish variant last
    out = []
    for s in c:
        for tld in ('.com', '.co'):
            d = s + tld
            if d not in out and len(s) > 2: out.append(d)
    return out[:10]


def ai_blocked(base):
    c, eff, body = curl(base + '/robots.txt', 10)
    if not c.startswith('2') or '<html' in body[:500].lower(): return False
    rp = urllib.robotparser.RobotFileParser(); rp.parse(body.splitlines())
    return any(not rp.can_fetch(ua, base + '/') for ua in AI_UA)


TRY = json.loads(sys.argv[sys.argv.index('--try') + 1]) if '--try' in sys.argv else {}
if TRY: ONLY = set(TRY)


def check(f):
    name = f['firm_name']; core = [x for x in words(name) if x not in SOFT] or words(name)[:1]
    res = {'firm_id': f['firm_id'], 'firm_name': name, 'hq_city': f.get('hq_city'), 'candidates': []}
    for d in (TRY.get(name) or domains(name)):
        base = 'https://www.' + d
        c, eff, body = curl(base)
        if not c.startswith('2'):
            base = 'https://' + d; c, eff, body = curl(base)
        if not c.startswith('2') or len(body) < 500: continue
        if re.search(r'Just a moment|Access denied|Checking your (request|browser)|cf-chl', body[:4000], re.I):
            res['candidates'].append({'domain': d, 'status': 'BLOCKED'}); continue
        title = ' '.join(' '.join(' '.join(t).split()) for t in re.findall(r'<title[^>]*>(.*?)</title>|og:site_name"\s+content="([^"]+)"', body, re.I | re.S))
        text = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', body, flags=re.S | re.I)))
        if PARKED.search(text[:3000]) or PARKED.search(title) or re.search(r"\bfor sale\b", title, re.I): continue
        tl = title.lower(); hit = all(x in tl for x in core) or all(x in text.lower()[:20000] for x in words(name))
        if not hit: continue
        if ai_blocked(eff.split('/', 3)[0] + '//' + eff.split('/', 3)[2]):
            res['candidates'].append({'domain': d, 'status': 'ROBOTS-AI-DISALLOW'}); continue
        addrs = [f'{a.group(0)[-120:]}' for a in ADDR.finditer(text)][:3]
        if not addrs:
            for p in ('/contact', '/contact-us', '/about'):
                c2, e2, b2 = curl(eff.rstrip('/') + p)
                if c2.startswith('2'):
                    t2 = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', b2)); addrs = [a.group(0)[-120:] for a in ADDR.finditer(t2)][:3]
                    if addrs: break
        res['candidates'].append({'domain': d, 'url': eff, 'status': 'OK', 'title': title[:120], 'addresses': addrs,
                                  'title_match': all(x in tl for x in core)})
        break
    return res


EXTRA = sys.argv[sys.argv.index('--extra') + 1] if '--extra' in sys.argv else None
if EXTRA:
    firms = [{'firm_id': '', 'firm_name': l.strip()} for l in open(EXTRA) if l.strip()]
else:
    firms = [f for f in hcg.load('firms') if ((f['firm_name'] in ONLY) if ONLY else (hcg.is_local(f, code) and not f.get('website')))]
with cf.ThreadPoolExecutor(8) as ex:
    out = list(ex.map(check, firms))
p = wdir(code) + ('/site_candidates_extra.json' if EXTRA else '/site_candidates_try.json' if TRY else '/site_candidates.json'); json.dump(out, open(p, 'w'), indent=1)
ok = [r for r in out if any(c['status'] == 'OK' for c in r['candidates'])]
print(f'firms {len(out)} | found {len(ok)} | blocked/robots {sum(1 for r in out if any(c["status"] != "OK" for c in r["candidates"]))} -> {p}')
