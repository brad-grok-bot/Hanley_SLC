#!/usr/bin/env python3
"""fetch.py URL [URL...] [--links] [--max N] [--grep PATTERN]
Fetches each page (cached in scratchpad), prints visible text (truncated) and optionally links.
"""
import sys, os, hashlib, re, subprocess
from bs4 import BeautifulSoup
CACHE = os.environ.get('HCG_CACHE', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work', '_cache'))
os.makedirs(CACHE, exist_ok=True)
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
args = sys.argv[1:]
links = '--links' in args; args = [a for a in args if a != '--links']
mx = 6000; grep = None
if '--max' in args: i = args.index('--max'); mx = int(args[i+1]); del args[i:i+2]
if '--grep' in args: i = args.index('--grep'); grep = args[i+1]; del args[i:i+2]
for url in args:
    fn = os.path.join(CACHE, hashlib.md5(url.encode()).hexdigest() + '.html')
    if not os.path.exists(fn) or os.path.getsize(fn) < 500:
        r = subprocess.run(['curl', '-sL', '-m', '40', '-A', UA, '-o', fn, '-w', '%{http_code}', url], capture_output=True, text=True)
        code = r.stdout
    else: code = 'cached'
    print(f'===== {url} [{code}]')
    try: html = open(fn, encoding='utf-8', errors='ignore').read()
    except Exception as e: print('ERR', e); continue
    soup = BeautifulSoup(html, 'html.parser')
    for t in soup(['script', 'style', 'noscript', 'svg', 'header', 'footer', 'nav', 'form']): t.decompose()
    title = soup.title.get_text(strip=True) if soup.title else ''
    print('TITLE:', title)
    text = re.sub(r'\n\s*\n+', '\n', soup.get_text('\n'))
    text = '\n'.join(l.strip() for l in text.splitlines() if l.strip())
    if grep:
        lines = text.splitlines()
        for i, l in enumerate(lines):
            if re.search(grep, l, re.I): print('  >', ' '.join(lines[max(0,i-1):i+2])[:400])
    else:
        print(text[:mx])
    if links:
        soup2 = BeautifulSoup(html, 'html.parser'); seen = set()
        for a in soup2.find_all('a', href=True):
            h = a['href']; t = a.get_text(' ', strip=True)
            if h not in seen and t: seen.add(h); print('  LINK', t[:90], '|', h)
