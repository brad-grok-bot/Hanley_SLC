"""Shared helpers for the metro pipeline. Work files (downloads, corpora, renders) go to $HCG_WORK or <repo>/work (gitignored)."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import hcg  # noqa: E402
WORK = os.environ.get('HCG_WORK', os.path.join(ROOT, 'work'))
SEC_UA = 'research-client contact@example.com'  # generic UA for sec.gov; never put the user's email here
BROWSER_UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36'


def metro(code):
    p = os.path.join(ROOT, 'metros', code + '.json')
    if not os.path.exists(p): raise SystemExit(f'No metro config {p}: copy metros/_TEMPLATE.json first')
    return json.load(open(p))


def wdir(code, *parts):
    d = os.path.join(WORK, code, *parts); os.makedirs(d, exist_ok=True); return d


AI_UA = ['ClaudeBot', 'Claude-User', 'Claude-SearchBot', 'anthropic-ai', 'GPTBot', 'ChatGPT-User', 'CCBot']


def ai_disallowed(url):
    """True if the site's robots.txt disallows any AI agent from '/'. Such sites are skipped and logged, never fetched."""
    import subprocess, urllib.robotparser, urllib.parse
    u = urllib.parse.urlsplit(url); base = f'{u.scheme or "https"}://{u.netloc}'
    r = subprocess.run(['curl', '-sL', '-m', '10', '-A', BROWSER_UA, '-o', '-', '-w', '\n%{http_code}', base + '/robots.txt'],
                       capture_output=True, text=True, errors='ignore').stdout
    body, _, c = r.rpartition('\n')
    if not c.startswith('2') or '<html' in body[:500].lower(): return False
    rp = urllib.robotparser.RobotFileParser(); rp.parse(body.splitlines())
    return any(not rp.can_fetch(ua, base + '/') for ua in AI_UA)
