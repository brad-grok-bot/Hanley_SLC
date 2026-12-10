#!/usr/bin/env python3
"""HCG Firm Database (v2) - metro-agnostic store for target firms, people and signals.

Store: db/firms.json, db/people.json, db/signals.json, db/sources.json
Rules carried from v1: public sources only, no LinkedIn, no contact details (no emails/phones/home
addresses), nothing written to the CRM, every firm needs a source URL that was opened.

CLI:
  hcg.py firm   '<json or list>'   upsert firm (match on name/alias); new firm needs source_url + slc_presence
  hcg.py person '<json or list>'   upsert person (match on firm_id + name)
  hcg.py signal '<json or list>'   add signal (dedupe on firm_id + type + date + source_url)
  hcg.py src    '<json>'           log a source run
  hcg.py stats
"""
import json, sys, os, re, datetime
from collections import Counter

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'db')
TODAY = datetime.date.today().isoformat()

FIRM_FIELDS = [
    'firm_id', 'firm_name', 'aliases', 'website', 'parent_company',
    'hq_city', 'hq_state', 'hq_metro',
    'slc_presence', 'slc_locations', 'local_team',
    'business_model', 'asset_classes', 'multifamily_focus', 'strategy', 'capital_source',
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
SIGNAL_TYPES = ['Capital raise', 'Growth', 'Leadership change', 'M&A', 'Hiring', 'New project', 'Exit / Sale']

SLC_CITIES = set(x.lower() for x in '''Salt Lake City;South Salt Lake;West Valley City;West Jordan;South Jordan;Sandy;Draper;
Murray;Midvale;Holladay;Millcreek;Cottonwood Heights;Taylorsville;Riverton;Herriman;Bluffdale;Kearns;Magna;Alta;
Provo;Orem;Lehi;American Fork;Pleasant Grove;Lindon;Springville;Spanish Fork;Vineyard;Saratoga Springs;Eagle Mountain;
Highland;Alpine;Cedar Hills;Payson;Mapleton;Lindon;Centerville;Bountiful;Farmington;Kaysville;Layton;Clearfield;
Woods Cross;North Salt Lake;Syracuse;Ogden;Roy;Riverdale;South Ogden;Park City;Heber City;Kamas;Coalville'''.replace('\n', '').split(';'))


def presence_metro(city, state):
    c = (city or '').lower()
    c = re.sub(r'\s*\(.*\)', '', c).strip()
    if (state or '').upper() != 'UT':
        return (state or '').upper() or ''
    return 'SLC' if (c in SLC_CITIES or not c) else 'UT-other'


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
    if rec.get('slc_presence') and rec['slc_presence'] not in PRESENCE: bad.append('slc_presence=' + rec['slc_presence'])
    if bad: raise SystemExit('Vocab error: ' + ', '.join(bad))


def upsert_firm(rec, rows=None, quiet=False):
    own = rows is None
    rows = load('firms') if own else rows
    check_vocab(rec)
    r = find_firm(rows, rec)
    if r is None:
        if not rec.get('source_url') or not rec.get('slc_presence'):
            print('SKIP (new firm needs source_url and slc_presence): ' + rec.get('firm_name', '?')); return None
        n = max([int(x['firm_id'].split('-')[1]) for x in rows] or [0]) + 1
        r = {f: '' for f in FIRM_FIELDS}; r['firm_id'] = f'HCG-{n:04d}'
        r['verification'] = 'Partial'; r['added_in'] = 'v2'
        rows.append(r); new = True
    else:
        new = False
    if not new and rec.get('firm_name') and hcg_norm_eq(r['firm_name'], rec['firm_name']) is False:
        r['aliases'] = merge_list(r.get('aliases'), rec['firm_name'])  # alias match: keep existing name
    for k, v in rec.items():
        if k == 'firm_id' or (k == 'firm_name' and not new): continue
        if not new and k in ('slc_presence', 'hq_city', 'hq_state') and r.get(k) and not rec.get('_override'):
            continue  # never silently change presence/HQ of an existing firm; pass _override to do so
        if k == '_override': continue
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


def stats():
    f = load('firms'); p = load('people'); s = load('signals')
    print('firms', len(f), dict(Counter(x['slc_presence'] for x in f)))
    print('added_in', dict(Counter(x['added_in'] for x in f)))
    print('people', len(p), dict(Counter(x['function'] for x in p)))
    print('signals', len(s), dict(Counter(x['signal_type'] for x in s)))


def main():
    cmd = sys.argv[1]
    if cmd == 'stats': return stats()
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
