#!/usr/bin/env python3
"""HCG Firm Database - metro-agnostic store for target firms, people and signals (engine v3: multi-metro).

Store: db/firms.json, db/people.json, db/signals.json, db/sources.json
Rules carried from v1: public sources only, no LinkedIn, no contact details (no emails/phones/home
addresses), nothing written to the CRM, every firm needs a source URL that was opened.

CLI:
  hcg.py firm   '<json or list>'   upsert firm (match on name/alias); new firm needs source_url + metro + presence
                                   (legacy keys slc_presence/slc_locations are read as metro SLC)
  hcg.py person '<json or list>'   upsert person (match on firm_id + name)
  hcg.py signal '<json or list>'   add signal (dedupe on firm_id + type + date + source_url)
  hcg.py src    '<json>'           log a source run
  hcg.py stats [METRO]
Firm presence lives in firm['metros'] = {CODE: {presence, locations, local_team}}; metro configs in metros/CODE.json.
"""
import json, sys, os, re, datetime
from collections import Counter

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'db')
TODAY = datetime.date.today().isoformat()

FIRM_FIELDS = [
    'firm_id', 'firm_name', 'aliases', 'website', 'parent_company',
    'hq_city', 'hq_state', 'hq_metro', 'metros',
    'business_model', 'primary_asset_class', 'asset_classes', 'multifamily_focus', 'strategy', 'capital_source',
    'size_units', 'size_aum', 'size_band', 'size_source',
    'functions_seen', 'on_hanley_list', 'v1_id', 'v1_tier', 'added_in',
    'verification', 'source_url', 'other_sources', 'found_by', 'notes', 'last_checked']
PERSON_FIELDS = ['person_id', 'firm_id', 'person_name', 'title', 'function', 'seniority',
                 'office', 'source_url', 'notes', 'last_checked']
SIGNAL_FIELDS = ['signal_id', 'firm_id', 'signal_type', 'date', 'headline', 'amount',
                 'source_url', 'found_by', 'last_checked']

# ---- controlled vocabularies -------------------------------------------------
BUSINESS_MODELS = ['Owner-Operator', 'Developer', 'Fund Manager / PE', 'Syndicator',
                   'Non-traded REIT / DST', 'Public REIT', 'Lender / Debt Fund', 'Family Office',
                   'Institutional Investor', 'Property Manager', 'Homebuilder', 'Public / Nonprofit']
ASSET_CLASSES = ['Multifamily', 'Affordable housing', 'Student housing', 'Senior housing', 'SFR / BTR',
                 'Manufactured housing', 'For-sale residential', 'Office', 'Industrial', 'Retail',
                 'Hospitality', 'Mixed-use', 'Medical office', 'Self-storage', 'Data center',
                 'Land / Master-planned', 'Net lease', 'RE debt', 'Diversified']
PRESENCE = ['HQ', 'Office', 'Portfolio only', 'None']
FUNCTIONS = ['C-suite', 'Asset Management', 'Acquisitions', 'Capital Markets / IR',
             'Finance / Accounting', 'Development', 'Portfolio / Fund Mgmt', 'Other']
SENIORITY = ['Founder / Principal', 'C-suite', 'Head / EVP-SVP', 'VP / Director', 'Manager / Associate',
             'Analyst', 'Other']
# Primary asset class (one value per firm, for a clean filter dropdown). Affordable housing rolls up to Multifamily.
PRIMARY_ASSET = ['Multifamily', 'Student housing', 'Senior housing', 'SFR / BTR', 'Manufactured housing', 'For-sale residential',
                 'Industrial', 'Office', 'Medical office', 'Retail', 'Hospitality', 'Mixed-use', 'Self-storage', 'Data center',
                 'Land / Master-planned', 'Net lease', 'RE debt', 'Diversified']
ASSET_TABS = {'Multifamily': {'Multifamily', 'Affordable housing', 'Student housing', 'Senior housing', 'SFR / BTR', 'Manufactured housing'},
              'Industrial': {'Industrial', 'Data center', 'Self-storage'},
              'Office & Medical': {'Office', 'Medical office'},
              'Retail & Hospitality': {'Retail', 'Hospitality', 'Net lease'}}
SIGNAL_TYPES = ['Capital raise', 'Growth', 'Leadership change', 'M&A', 'Hiring', 'New project', 'Exit / Sale']

MDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'metros')


def metro_configs():
    out = {}
    if os.path.isdir(MDIR):
        for fn in sorted(os.listdir(MDIR)):
            if fn.endswith('.json') and not fn.startswith('_') and '_' not in fn[:-5]:
                c = json.load(open(os.path.join(MDIR, fn)))
                c['_cities'] = {x.lower() for x in c.get('cities', [])}
                out[c['code']] = c
    return out


METROS = metro_configs()


def presence_metro(city, state):
    """HQ metro code from HQ city/state using the metro configs; otherwise the state code (or STATE-other)."""
    c = re.sub(r'\s*\(.*\)', '', (city or '').lower()).strip(); st = (state or '').upper()
    for code, m in METROS.items():
        if m.get('state') == st and (c in m['_cities'] or (not c and m.get('blank_city_in_state_counts_as_metro'))):
            return code
    if any(m.get('state') == st for m in METROS.values()): return st + '-other'
    return st


def presence(f, metro):
    return (f.get('metros') or {}).get(metro, {}).get('presence', 'None')


def is_local(f, metro):
    return presence(f, metro) in ('HQ', 'Office')


def city_region(city, metro):
    """Sub-region for a city in a metro whose config has 'regions' (e.g. LA); '' if the metro has none or the city is unknown."""
    m = METROS.get(metro) or {}
    c = re.sub(r'\s*\(.*\)', '', (city or '').lower()).strip()
    for reg, cs in (m.get('regions') or {}).items():
        if c in {x.lower() for x in cs}: return reg
    return ''


def zip_region(z, metro):
    """Region for a 5-digit ZIP using metros/METRO.json zip_regions; LA-city 900xx ZIPs not listed fall to region_default."""
    m = METROS.get(metro) or {}; z = (z or '')[:5]
    for reg, zs in (m.get('zip_regions') or {}).items():
        if z in zs: return reg
    return m.get('region_default', '') if z.startswith('900') and m.get('zip_regions') else ''


def region(f, metro):
    """Sub-region of a firm's local presence: stored firm['metros'][metro]['region'] wins (manual override, e.g. Century City ->
    Westside); else, for an HQ in the metro's core_city with no ZIP, region_unconfirmed if the config has one; else the HQ city if HQ is in the metro; else the first listed location; else the metro's region_default for local firms."""
    m = METROS.get(metro) or {}
    if not m.get('regions'): return ''
    d = (f.get('metros') or {}).get(metro, {})
    if d.get('region'): return d['region']
    if (m.get('region_unconfirmed') and f.get('hq_metro') == metro and d.get('presence') == 'HQ' and not d.get('hq_zip')
            and (f.get('hq_city') or '').strip().lower() == (m.get('core_city') or '').lower()):
        return m['region_unconfirmed']  # core city with no address found: don't guess the neighborhood
    if f.get('hq_metro') == metro:
        r = city_region(f.get('hq_city'), metro)
        if r: return r
    for loc in splitset(d.get('locations')):
        r = city_region(loc.split(',')[0], metro)
        if r: return r
    return m.get('region_default', '') if d.get('presence') in ('HQ', 'Office') else ''


def norm_rec(rec):
    """Accept legacy SLC keys (slc_presence, slc_locations) and flat keys (metro, presence, locations, local_team)."""
    rec = dict(rec)
    if 'slc_presence' in rec or 'slc_locations' in rec:
        rec.setdefault('metro', 'SLC')
        if 'slc_presence' in rec: rec['presence'] = rec.pop('slc_presence')
        if 'slc_locations' in rec: rec['locations'] = rec.pop('slc_locations')
    m = rec.pop('metro', None); pr = rec.pop('presence', None); loc = rec.pop('locations', None); lt = rec.pop('local_team', None)
    rg = rec.pop('region', None)
    if m:
        d = {'region': rg} if rg else {}
        if pr: d['presence'] = pr; d['local_team'] = lt or ('Yes' if pr in ('HQ', 'Office') else 'No')
        if loc: d['locations'] = loc
        rec['metros'] = {m: d}
    return rec


# ---- store -------------------------------------------------------------------
def load(n):
    p = os.path.join(D, n + '.json')
    return json.load(open(p)) if os.path.exists(p) else []


def save(n, rows):
    os.makedirs(D, exist_ok=True)
    p = os.path.join(D, n + '.json'); tmp = p + '.tmp'
    json.dump(rows, open(tmp, 'w'), indent=1, ensure_ascii=False); os.replace(tmp, p)


def norm(s):
    s = (s or '').lower().replace('&', ' and ')
    s = re.sub(r'[^a-z0-9 ]', ' ', s)
    s = re.sub(r'\b(llc|l l c|inc|lp|l p|co|corp|corporation|company|companies|the|group|ltd)\b', ' ', s)
    return ' '.join(s.split())


def splitset(s): return [x.strip() for x in (s or '').split(';') if x.strip()]


def merge_list(a, b):
    out = splitset(a)
    for x in splitset(b):
        if x not in out: out.append(x)
    return '; '.join(out)


def find_firm(rows, rec):
    nm = norm(rec.get('firm_name'))
    if rec.get('firm_id'):
        for r in rows:
            if r['firm_id'] == rec['firm_id']: return r
    for r in rows:
        if nm and norm(r['firm_name']) == nm: return r
    keys = {nm} | {norm(a) for a in splitset(rec.get('aliases'))}; keys.discard('')
    for r in rows:
        rk = {norm(r['firm_name'])} | {norm(a) for a in splitset(r.get('aliases'))}
        if keys & rk: return r
    return None


def hcg_norm_eq(a, b):
    return norm(a) == norm(b)


def check_vocab(rec):
    bad = []
    for k, vocab in (('business_model', BUSINESS_MODELS), ('asset_classes', ASSET_CLASSES)):
        for v in splitset(rec.get(k)):
            if v not in vocab: bad.append(f'{k}={v}')
    for code, d in (rec.get('metros') or {}).items():
        if d.get('presence') and d['presence'] not in PRESENCE: bad.append(f'presence[{code}]=' + d['presence'])
        if METROS and code not in METROS: bad.append(f'unknown metro {code} (add metros/{code}.json)')
    if bad: raise SystemExit('Vocab error: ' + ', '.join(bad))


def upsert_firm(rec, rows=None, quiet=False):
    own = rows is None
    rows = load('firms') if own else rows
    rec = norm_rec(rec)
    check_vocab(rec)
    r = find_firm(rows, rec)
    if r is None:
        if not rec.get('source_url') or not any(d.get('presence') for d in (rec.get('metros') or {}).values()):
            print('SKIP (new firm needs source_url and metro + presence): ' + rec.get('firm_name', '?')); return None
        n = max([int(x['firm_id'].split('-')[1]) for x in rows] or [0]) + 1
        r = {f: '' for f in FIRM_FIELDS}; r['firm_id'] = f'HCG-{n:04d}'; r['metros'] = {}
        r['verification'] = 'Partial'; r['added_in'] = 'v2'
        rows.append(r); new = True
    else:
        new = False
    if not new and rec.get('firm_name') and hcg_norm_eq(r['firm_name'], rec['firm_name']) is False:
        r['aliases'] = merge_list(r.get('aliases'), rec['firm_name'])  # alias match: keep existing name
    for k, v in rec.items():
        if k == 'firm_id' or (k == 'firm_name' and not new): continue
        if k == '_override': continue
        if k == 'metros':
            cur = r.setdefault('metros', {}) or {}
            r['metros'] = cur
            for code, d in v.items():
                old = cur.setdefault(code, {})
                for kk, vv in d.items():
                    if not vv: continue
                    if kk in ('presence', 'local_team') and old.get(kk) and old[kk] != vv and not rec.get('_override'):
                        continue  # never silently change presence of an existing firm; pass _override to do so
                    old[kk] = merge_list(old.get(kk), vv) if kk == 'locations' else vv
            continue
        if not new and k in ('hq_city', 'hq_state') and r.get(k) and not rec.get('_override'):
            continue  # never silently change HQ of an existing firm; pass _override to do so
        if k in ('found_by', 'other_sources', 'aliases', 'business_model', 'asset_classes', 'functions_seen'):
            r[k] = merge_list(r.get(k), v)
        elif k == 'notes' and r.get('notes') and v and v not in r['notes']:
            r['notes'] = r['notes'] + ' | ' + v
        elif v not in (None, ''):
            if k == 'source_url' and r.get('source_url') and r['source_url'] != v:
                r['other_sources'] = merge_list(r.get('other_sources'), v); continue
            r[k] = v
    if not r.get('hq_metro'): r['hq_metro'] = presence_metro(r.get('hq_city'), r.get('hq_state'))
    r['last_checked'] = TODAY
    if own: save('firms', rows)
    if not quiet: print(('NEW ' if new else 'UPD ') + r['firm_id'] + ' ' + r['firm_name'])
    return r


# ---- people classification -----------------------------------------------------
def primary_asset(f):
    """Stored value wins (manual override); else rule: multifamily-primary firms -> Multifamily, otherwise the first listed class."""
    if f.get('primary_asset_class'): return f['primary_asset_class']
    ac = splitset(f.get('asset_classes'))
    if not ac: return ''
    mf = [a for a in ac if a in ('Multifamily', 'Affordable housing')]
    if mf and (f.get('multifamily_focus') == 'Primary' or ac[0] in ('Multifamily', 'Affordable housing')): return 'Multifamily'
    first = ac[0]
    return 'Multifamily' if first == 'Affordable housing' else first


def manages_only(f):
    """Third-party property manager that does not invest, develop or lend."""
    bm = splitset(f.get('business_model'))
    return 'Property Manager' in bm and not (set(bm) - {'Property Manager', 'Public / Nonprofit'})


# People: business-development contact tiers (Hanley, Dec 2026: owners and COOs are the core; Head of AM and CFO are key)
CUT_TITLES = re.compile(r'legal|counsel|compliance|people officer|human|talent|culture|marketing|brand|communications|'
                        r'technology|information officer|digital|\bcto\b|construction|design|engineer|sustainab|impact officer|'
                        r'administrative|diversity|visioning', re.I)


def contact_type(title):
    t = (title or '').lower()
    if CUT_TITLES.search(t) and not re.search(r'chief executive|\bceo\b|chief operating|\bcoo\b|founder|owner|managing partner', t): return 'Cut'
    if re.search(r'founder|owner|principal|managing partner|managing member|chairman|chief executive|\bceo\b|chief operating|\bcoo\b|'
                 r'executive officer \(sec form d\)', t) or re.search(r'(^|[,&/] ?)president\b', t) and 'vice' not in t:
        return 'BD core'
    if re.search(r'chief financial|\bcfo\b|chief investment|\bcio\b|asset manag|portfolio manag|acquisition', t) and \
       re.search(r'chief|\bc[fi]o\b|head|director|vice president|\bvp\b|svp|evp|managing director|partner|president', t):
        return 'Key'
    return 'Other'


def classify_title(t):
    s = (t or '').lower()
    if re.search(r'\b(ceo|cfo|coo|cio|cto|chief|president)\b', s) and not re.search(r'vice president|vp', s):
        func = 'C-suite'
    elif re.search(r'asset manag|portfolio manag|asset & portfolio|asset and portfolio', s):
        func = 'Asset Management'
    elif re.search(r'investment manag', s):
        func = 'Portfolio / Fund Mgmt'
    elif re.search(r'acquisition|investments?\b|transaction|deal', s):
        func = 'Acquisitions'
    elif re.search(r'capital markets|investor relations|capital raising|fundrais|\bir\b|capital formation|equity', s):
        func = 'Capital Markets / IR'
    elif re.search(r'financ|accounting|controller|fp&a|treasur|tax', s):
        func = 'Finance / Accounting'
    elif re.search(r'develop|construction', s):
        func = 'Development'
    elif re.search(r'fund manag|portfolio', s):
        func = 'Portfolio / Fund Mgmt'
    elif re.search(r'founder|principal|managing partner|owner|managing member', s):
        func = 'C-suite'
    else:
        func = 'Other'
    if re.search(r'founder|managing partner|managing member|owner|^principal|chairman', s): sen = 'Founder / Principal'
    elif re.search(r'\b(ceo|cfo|coo|cio|chief)\b', s) or (re.search(r'\bpresident\b', s) and not re.search(r'vice', s)): sen = 'C-suite'
    elif re.search(r'\b(evp|svp)\b|executive vice|senior vice|head of|managing director|partner', s): sen = 'Head / EVP-SVP'
    elif re.search(r'vice president|\bvp\b|director', s): sen = 'VP / Director'
    elif re.search(r'analyst', s): sen = 'Analyst'
    elif re.search(r'manager|associate|officer', s): sen = 'Manager / Associate'
    else: sen = 'Other'
    return func, sen


def upsert_person(rec, rows=None, quiet=False):
    own = rows is None
    rows = load('people') if own else rows
    for bad in ('email', 'phone', 'linkedin', 'address'):
        if any(bad in k.lower() for k in rec): raise SystemExit('Contact fields not allowed: ' + bad)
    if 'linkedin.com' in (rec.get('source_url') or ''): raise SystemExit('LinkedIn not allowed as a source')
    f, s = classify_title(rec.get('title'))
    rec.setdefault('function', f); rec.setdefault('seniority', s)
    for r in rows:
        if r['firm_id'] == rec['firm_id'] and norm(r['person_name']) == norm(rec['person_name']):
            for k, v in rec.items():
                if v not in (None, ''): r[k] = v
            r['last_checked'] = TODAY
            if own: save('people', rows)
            return r
    n = max([int(x['person_id'].split('-')[1]) for x in rows] or [0]) + 1
    r = {k: '' for k in PERSON_FIELDS}; r.update(rec); r['person_id'] = f'P-{n:05d}'; r['last_checked'] = rec.get('last_checked') or TODAY
    rows.append(r)
    if own: save('people', rows)
    if not quiet: print('NEW', r['person_id'], r['person_name'], '|', r['title'])
    return r


def add_signal(rec, rows=None, quiet=False):
    own = rows is None
    rows = load('signals') if own else rows
    if rec.get('signal_type') not in SIGNAL_TYPES: raise SystemExit('bad signal_type ' + str(rec.get('signal_type')))
    if not rec.get('source_url'): raise SystemExit('signal needs source_url')
    for r in rows:
        if (r['firm_id'], r['signal_type'], r['date'], r['source_url']) == (rec['firm_id'], rec['signal_type'], rec.get('date', ''), rec['source_url']):
            return r
    n = max([int(x['signal_id'].split('-')[1]) for x in rows] or [0]) + 1
    r = {k: '' for k in SIGNAL_FIELDS}; r.update(rec); r['signal_id'] = f'S-{n:05d}'; r['last_checked'] = TODAY
    rows.append(r)
    if own: save('signals', rows)
    if not quiet: print('NEW', r['signal_id'], r['firm_id'], r['signal_type'], r['date'], r['headline'][:80])
    return r


def stats(metro=None):
    f = load('firms'); p = load('people'); s = load('signals')
    for code in ([metro] if metro else sorted({c for x in f for c in (x.get('metros') or {})})):
        print('firms', code, sum(1 for x in f if presence(x, code) != 'None'), dict(Counter(presence(x, code) for x in f if presence(x, code) != 'None')))
    print('firms total', len(f))
    print('added_in', dict(Counter(x['added_in'] for x in f)))
    print('people', len(p), dict(Counter(x['function'] for x in p)))
    print('signals', len(s), dict(Counter(x['signal_type'] for x in s)))


def main():
    cmd = sys.argv[1]
    if cmd == 'stats': return stats(sys.argv[2] if len(sys.argv) > 2 else None)
    data = json.loads(sys.argv[2])
    if isinstance(data, dict): data = [data]
    if cmd == 'src':
        rows = load('sources')
        for d in data: d.setdefault('date', TODAY); rows.append(d)
        save('sources', rows); print('logged', len(data)); return
    fn = {'firm': (upsert_firm, 'firms'), 'person': (upsert_person, 'people'), 'signal': (add_signal, 'signals')}[cmd]
    rows = load(fn[1])
    for d in data: fn[0](d, rows)
    save(fn[1], rows)


if __name__ == '__main__':
    main()
