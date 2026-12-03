"""Daily mandi prices for mandi.niveshsahayak.in/prices/ (gov-data, 3 Dec 2026).
Source: "Current Daily Price of Various Commodities from Various Markets (Mandi)", Agmarknet, published on data.gov.in
under the Government Open Data License - India (credit the source). API resource 9ef84268-d588-465a-a308-a864a43d0070.
Usage:
  NS_DATAGOV_KEY=<owner's own key> python -X utf8 scripts/fetch_mandi.py <out folder>     (daily job; the key is a secret, never in a file)
  python -X utf8 scripts/fetch_mandi.py <out folder> --csv <file downloaded from data.gov.in>   (by hand, or for tests)
Writes <out>/index.json ({date, fetched, states: [[slug, name, rows]]}) and <out>/<state slug>.json (rows:
[market, district, commodity, variety, grade, arrival date, min, max, modal] in Rs per quintal). Only the newest arrival
date of each state is kept. Designed & Developed by: Nivesh Sahayak (https://www.niveshsahayak.in/)"""
import csv, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
RES = '9ef84268-d588-465a-a308-a864a43d0070'
def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
def num(x):
    try: return float(str(x).replace(',', ''))
    except ValueError: return None
def from_api(key):
    out, off = [], 0
    while True:
        q = urllib.parse.urlencode({'api-key': key, 'format': 'json', 'limit': 1000, 'offset': off})
        j = None
        for t in range(5):   # data.gov.in sometimes answers 502/503 for a moment (3 Dec 2026): wait and ask again
            try:
                with urllib.request.urlopen(urllib.request.Request('https://api.data.gov.in/resource/%s?%s' % (RES, q), headers={'User-Agent': 'Mozilla/5.0 (compatible; mandi-prices)', 'Accept': 'application/json'}), timeout=90) as r: j = json.load(r)   # the gateway turns Python's default client name away with 502
                break
            except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
                if t == 4 or (getattr(e, 'code', 0) and e.code < 500): raise
                time.sleep(10 * (t + 1))
        recs = j.get('records') or []
        out += [{'State': x.get('state'), 'District': x.get('district'), 'Market': x.get('market'), 'Commodity': x.get('commodity'), 'Variety': x.get('variety'),
                 'Grade': x.get('grade'), 'Arrival_Date': x.get('arrival_date'), 'Min': x.get('min_price'), 'Max': x.get('max_price'), 'Modal': x.get('modal_price')} for x in recs]
        off += len(recs)
        if not recs or off >= int(j.get('total') or 0): break
        time.sleep(1)
    return out
def from_csv(p):
    rows = []
    for x in csv.DictReader(open(p, encoding='utf-8-sig', newline='')):
        rows.append({'State': x['State'], 'District': x['District'], 'Market': x['Market'], 'Commodity': x['Commodity'], 'Variety': x['Variety'], 'Grade': x['Grade'],
                     'Arrival_Date': x['Arrival_Date'], 'Min': x.get('Min_x0020_Price') or x.get('Min_Price'), 'Max': x.get('Max_x0020_Price') or x.get('Max_Price'), 'Modal': x.get('Modal_x0020_Price') or x.get('Modal_Price')})
    return rows
def iso(d):
    m = re.match(r'(\d{2})/(\d{2})/(\d{4})$', d or ''); return '%s-%s-%s' % (m.group(3), m.group(2), m.group(1)) if m else ''
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
rows = from_csv(sys.argv[sys.argv.index('--csv') + 1]) if '--csv' in sys.argv else from_api(os.environ['NS_DATAGOV_KEY'])
by = {}
for x in rows:
    d = iso(x['Arrival_Date']); lo, hi, mo = num(x['Min']), num(x['Max']), num(x['Modal'])
    if not (x['State'] and d and mo): continue
    by.setdefault(x['State'].strip(), []).append([x['Market'].strip(), x['District'].strip(), x['Commodity'].strip(), (x['Variety'] or '').strip(), (x['Grade'] or '').strip(), d, lo, hi, mo])
idx = []
for st, L in sorted(by.items()):
    newest = max(r[5] for r in L); L = sorted([r for r in L if r[5] == newest], key=lambda r: (r[2], r[0]))
    json.dump({'state': st, 'date': newest, 'rows': L}, open(os.path.join(out, slug(st) + '.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
    idx.append([slug(st), st, len(L), newest])
json.dump({'fetched': time.strftime('%Y-%m-%d'), 'date': max(x[3] for x in idx) if idx else '', 'states': idx}, open(os.path.join(out, 'index.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
print(len(idx), 'states,', sum(x[2] for x in idx), 'rows')
