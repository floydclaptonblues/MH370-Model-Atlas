#!/usr/bin/env python3
"""Build the Atlas Finder index from material already published in this repository.

Sources: the research register, the built pages (titles, headings and the text under them), the unified
flight grid's experiment records and per-speed counts, the cruise blanket's table by speed, and the
reference answers. Nothing is fetched, nothing private is read, and no scientific record is written here:
every research field is copied from the register or the grid. Rebuild with:  python3 scripts/build_finder_index.py
"""
import json, re, glob, html, csv, collections, os
OUT = 'data/finder'
clean = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
recs = []
def add(**k): recs.append(k)
PUBLIC = 'https://github.com/floydclaptonblues/MH370ATLASPUBLICREPO'

# --- 1. research register -------------------------------------------------------------------------------
reg = json.load(open('data/research-register.json'))
titles = {e['id']: e['title'] for e in reg['entries']}
def klass(e):
    st = e.get('execution_status', '')
    if st == 'not_run': return 'Not run'
    if st != 'completed_scope' or e['category'] == 'Stopped or replaced work': return 'Historical or inactive'
    if 'fast model' in e.get('execution', '').lower(): return 'Fast-model result'
    if e['category'] == 'Measurement checks': return 'Numerical or measurement check'
    if e['category'] == 'Saved-output analyses': return 'Saved-output analysis'
    if e['category'].startswith('Drift'): return 'Drift-model result'
    return 'Full flight-engine result'
def label(u):
    if u.startswith(PUBLIC): return 'Source: ' + u.rsplit('/', 1)[-1]
    if u.startswith('data/'): return 'Data: ' + u.rsplit('/', 1)[-1]
    if u.endswith('.html') or '.html#' in u: return 'Result page'
    return 'Source'
for e in reg['entries']:
    add(t='exp', id=e['id'], title=e['title'], kind=klass(e), cat=e['category'], url='runs.html#' + e['id'],
        q=e['question'], res=e['outcome'], pop=e['population'], rule=e['acceptance_rule'], lim=e['limits'],
        links=[[label(u), u] for u in e.get('evidence', [])][:4],
        x=' '.join([e.get('varied', ''), e.get('execution', ''), e.get('numerical_checks', ''), e.get('run_id') or '', ' '.join(titles.get(s, '') for s in e.get('successor', []))]))
for i, e in enumerate(reg['earlier_experiments'], 1):
    add(t='exp', id='earlier-%d' % i, title=e['run_id'].replace('_', ' ').title(), kind='Earlier experiment (historical record)', cat='Earlier experiments', url='runs.html#earlier-%d' % i,
        q=e['description'], res=e['outcome'], pop='', rule='', lim=e.get('limits', ''), links=[[label(u), u] for u in e.get('evidence', [])][:3], x=e['run_id'])

# --- 2. unified grid: experiment records and what each did at every speed ----------------------------------
s = open('data/unified-grid/grid.js').read(); grid = json.loads(s[s.index('{'):s.rindex('}') + 1]); M = grid['meta']
speeds = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
for r in csv.DictReader(open('data/unified-grid/UNIFIED_INDEX.csv', encoding='utf-8')):
    speeds[r['experiment']]['%.3f' % float(r['mach'])][r['mark']] += 1
for r in csv.DictReader(open('data/cruise-blanket-20261215/by_speed.csv')):
    k = '%.3f' % float(r['Mach'])
for c in grid['cells']:
    if c['e'] == 'BLANKET':
        for key, n in c['k'].items(): speeds['BLANKET']['%.3f' % c['m']][key[0]] += n
machtab = {}
for e, E in M['experiments'].items():
    sp = {k: dict(v) for k, v in sorted(speeds[e].items())}
    machtab[e] = dict(name=E['name'], engine=E['engine'], rule=E['rule'], url=E['article'], method=E['method'], source=E['source'], date=E['date'], speeds=sp)
    tot = collections.Counter()
    for v in sp.values(): tot.update(v)
    ks = sorted(sp)
    add(t='grid', id='grid-' + e, title=E['name'], kind='Fast-model result' if E['engine'] == 'fast model' else ('Starting states (no outcome)' if e == 'CROSS' else 'Full flight-engine result'),
        cat='Unified flight grid', url='flight-grid.html', q='This experiment as placed on the unified flight grid, Mach %s to %s.' % (ks[0], ks[-1]),
        res='; '.join('%s × %s' % (format(tot[m], ','), M['marks'][m].lower()) for m in M['pri'] if tot[m] and m not in 'SU') or 'No flights computed in this record.',
        pop=('%s computed rows' % format(sum(v for m, v in tot.items() if m not in 'SU'), ',')) + (('; separately, %s starting states at 19:41 (not flown tests)' % format(tot['S'], ',')) if tot['S'] else '') + (('; separately, %s planned and not computed' % format(tot['U'], ',')) if tot['U'] else '') + '. %d speeds.' % len(ks),
        rule=E['rule'], lim='Each experiment keeps its own rule; a mark means what that rule says, not a common standard. Counts are not probabilities.',
        links=[['Original result', E['article']], ['Method', E['method']], ['Source table', E['source']]], x=' '.join('Mach ' + k for k in ks))

# --- 3. pages and their sections ---------------------------------------------------------------------------
s = open('common.js').read(); groups = re.findall(r'\["([^"]+)",\[(.*?)\]\]', s[s.index('MH.groups=['):s.index('MH.sections=[]')], flags=re.S)
pagegroup = {}
for g, body in groups:
    for h, l in re.findall(r'\["([^"]+\.html)","([^"]+)"\]', body): pagegroup[h] = (g, l)
orient = dict(re.findall(r'"([a-z0-9-]+\.html)":"((?:[^"\\]|\\.)*)"', s[s.index('MH.orient={'):s.index('};', s.index('MH.orient={'))])) if 'MH.orient={' in s else {}
SKIP = {'mewtwo-assessment.html', 'claude_assessment.html', 'second_estimate.html'}       # opened from Ryan's assessment by design; not listed
npages = nsec = 0
for f in sorted(glob.glob('*.html')):
    if f in SKIP: continue
    h = open(f, encoding='utf-8', errors='replace').read(); b = h[h.find('<body'):]
    b = re.sub(r'<script.*?</script>|<style.*?</style>|<nav.*?</nav>|<select.*?</select>|<noscript.*?</noscript>', ' ', b, flags=re.S)
    m = re.search(r'<h1[^>]*>(.*?)</h1>', b, flags=re.S); tt = re.search(r'<title>(.*?)</title>', h, flags=re.S)
    title = pagegroup.get(f, (None, None))[1] or (clean(re.sub(r'<span.*?</span>', '', m.group(1), flags=re.S)) if m else clean(tt.group(1)).split(' — ')[0])
    h1 = clean(re.sub(r'<span.*?</span>', '', m.group(1), flags=re.S)) if m else title
    after = b[m.end():] if m else b
    lead = orient.get(f, '').replace('\\"', '"') or clean(after)[:320]
    archived = 'Archived chapter page' in after[:600] or pagegroup.get(f, ('',))[0] == 'Archive'
    add(t='page', id=f, title=title, kind='Archived page (historical record)' if archived else 'Page', cat=pagegroup.get(f, ('Not in the menu', ''))[0], url=f, q=lead, res='', pop='', rule='', lim='', links=[], x=h1 + ' ' + clean(after)[:1500]); npages += 1
    for hm in re.finditer(r'<(h2|h3)([^>]*)>(.*?)</\1>', b, flags=re.S):
        idm = re.search(r'id="([^"]+)"', hm.group(2))
        if not idm:        # use the id of the enclosing element when the heading itself has none
            pre = b[max(0, hm.start() - 400):hm.start()]; ids = re.findall(r'<(?:section|div|article|aside|details)[^>]*id="([^"]+)"[^>]*>\s*(?:<summary[^>]*>)?\s*$', pre, flags=re.S)
            if not ids: continue
            sid = ids[-1]
        else: sid = idm.group(1)
        st = clean(re.sub(r'<span.*?</span>', '', hm.group(3), flags=re.S))
        if len(st) < 4: continue
        nxt = re.search(r'<h[123][ >]', b[hm.end():]); body = clean(b[hm.end():hm.end() + (nxt.start() if nxt else 1800)])
        if len(body) < 40: continue
        add(t='sec', id=f + '#' + sid, title=st, kind='Section of ' + title, cat='Archived' if archived else pagegroup.get(f, ('', ''))[0], url=f + '#' + sid, q=body[:300], res='', pop='', rule='', lim='', links=[], x=body[:1200]); nsec += 1

# --- 4. reference answers ------------------------------------------------------------------------------------
ref = json.load(open(OUT + '/reference_answers.json'))['answers']
for a in ref:
    add(t='ref', id='ref-' + a['id'], title=a['q'], kind=a['kind'], cat='Reference answer', url='', q=a['a'], res='', pop='', rule='', lim=a.get('source_note') or '',
        links=[[x[0], x[1]] for x in a['sources']], related=a['related'], keys=[k.lower() for k in a['keys']] + [a['q'].lower().rstrip('?')], x=' '.join(a['keys']))

# --- checks and output ---------------------------------------------------------------------------------------
bad = [r['url'] for r in recs if r['url'] and not os.path.exists(r['url'].split('#')[0])]
assert not bad, bad
anch = 0
for r in recs:
    if '#' in r['url']:
        f, a = r['url'].split('#', 1); assert re.search(r'id="%s"' % re.escape(a), open(f, encoding='utf-8', errors='replace').read()), r['url']; anch += 1
for r in recs:
    for lab, u in r.get('links', []) + [[x[1], x[0]] for x in r.get('related', [])]:
        if not u.startswith('http'): assert os.path.exists(u.split('#')[0]), (r['id'], u)
meta = dict(built='23 December 2026', pages=npages, sections=nsec, research=sum(r['t'] == 'exp' for r in recs), grid=sum(r['t'] == 'grid' for r in recs), reference=len(ref), records=len(recs), marks=M['marks'], pri=M['pri'])
os.makedirs(OUT, exist_ok=True)
open(OUT + '/index.js', 'w', encoding='utf-8').write('window.MH370_FINDER=' + json.dumps(dict(meta=meta, recs=recs, mach=machtab), separators=(',', ':'), ensure_ascii=False) + ';')
print(meta, 'local links and', anch, 'anchors verified;', os.path.getsize(OUT + '/index.js'), 'bytes')
