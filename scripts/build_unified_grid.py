#!/usr/bin/env python3
"""Compile the unified flight grid from tables already saved in this repository.

Import only: nothing is integrated, fitted or interpolated. Every experiment keeps its own
outcome wording and its own rule. A value that an experiment did not save is left empty and
the cell is placed in a labelled "not saved" lane; it is never filled in from another experiment.
"""
import csv, json, collections, os, sys
csv.field_size_limit(10**9)
R = lambda p: list(csv.DictReader(open(p, encoding='utf-8')))
OUT = 'data/unified-grid'

EXP = {
 'CAT108': dict(name='108-arrival cruise catalogue', date='16 November 2026', article='flight-lab.html#cruise-production-108', method='methods.html#cruise-production-method',
   rule='Accepted flight: a flight from this arrival and level that meets the timing bands at 20:41, 21:41 and 00:11 UTC with engine fuel at 00:11, found in a completed two-sided first-turn search. "No accepted flight" describes the searched range only.',
   source='data/cruise-production-108/sources/PROD_CONFIGURATIONS.csv', engine='full flight engine'),
 'CAT7677': dict(name='Mach 0.76 and 0.77 cruise run', date='10 December 2026', article='mach076-077.html', method='methods.html#cruise-production-method',
   rule='Same runner and acceptance rule as the 108-arrival catalogue, applied to eight further arrivals.',
   source='data/cruise-production-108/sources-mach-076-077/PROD_CONFIGURATIONS.csv', engine='full flight engine'),
 'LEGACY': dict(name='Earlier terminal catalogue (full-population campaign)', date='October–November 2026', article='flight-lab.html', method='methods.html#terminal-responses-method',
   rule='A planned grid of 22 arrivals by 23 speeds by climb start. A cell is "compatible" when a returned flight has a terminal response compatible with the final transmissions under that campaign\'s treatments. Most planned cells were not computed and are shown as such.',
   source='flight-lab/assets/data.js', engine='full flight engine'),
 'LOWN': dict(name='Northern closing run, Mach 0.590–0.625', date='3 November 2026', article='experiments.html', method='experiments.html',
   rule='25 selected combinations of speed and climb start for the descending arrival. "Compatible": a returned flight with a terminal response compatible with the final transmissions. "Outside the response studied": the flight still has engine fuel after the final transmissions, so the modelled response does not apply; such a flight is not shown to be impossible.',
   source='data/low-speed-northern/NORTHERN_CLOSING_CONFIGURATION_RESULTS.csv', engine='full flight engine'),
 'LOW65': dict(name='Below Mach 0.65 run, Mach 0.630–0.650', date='November 2026', article='experiments.html', method='experiments.html',
   rule='28 selected combinations of speed and climb start for two arrivals, with the same outcome classes as the northern closing run.',
   source='data/low-speed-northern/BELOW_MACH065_CONFIGURATION_RESULTS.csv', engine='full flight engine'),
 'LRC': dict(name='LRC cruise-climb pilot', date='22 November 2026', article='lrc-cruise-climb.html', method='methods.html#lrc-cruise-climb-method',
   rule='Six imposed arrival states by four cruise schedules, each searched on both sides of the first turn. Accepted flight: within the timing bands at 20:41, 21:41 and 00:11 UTC. A negative outcome applies to the searched turn ranges only.',
   source='data/lrc-cruise-climb-pilot/pilot_config_sides.csv', engine='full flight engine'),
 'T042': dict(name='Starting Mach 0.80–0.84 (TASK042), 523 saved trials', date='21 November 2026', article='mach080-084.html', method='methods.html#mach080-084-method',
   rule='523 unique saved search trials. "Eligible": the trial met that experiment\'s original model-support and fuel-window conditions. Trials are optimiser samples, not accepted flights; fit acceptance was not certified in that experiment.',
   source='data/task042-mach080-084/TRIALS_523.csv', engine='full flight engine'),
}
MARKS = {'A':'Compatible or accepted under that experiment\'s own rule','O':'Tested, outside the response studied','I':'Tested, incomplete or only at an end of the searched range','N':'Tested, none accepted under that experiment\'s rule','U':'Planned, not computed'}
PRI = 'AOINU'
rows = []      # one per configuration or trial
def add(**k): rows.append(k)

# 1. cruise catalogue (both runs)
cat = json.load(open('data/cruise-production-108/catalogue.json'))
arr = {a['id']: a for a in cat['arrivals']}
for c in cat['configurations']:
    a = arr[c['arrival']]; e = 'CAT108' if c['run'] == 'CRUISE_LEVEL_PRODUCTION_108' else 'CAT7677'
    add(exp=e, id=c['id'], group=c['arrival'], mach=c['mach'], level_ft=c['levelFt'], level_kind='pressure altitude',
        lat1941=a['latitude1941'], lon1941=a['longitude1941'], climb='U' if c['kind'] == 'UNCHANGED_LEVEL_CONTROL' else 'C',
        climb_text='unchanged level' if c['kind'] == 'UNCHANGED_LEVEL_CONTROL' else 'climb to this level',
        outcome=c['summary'], mark='A' if c['summary'] == 'ACCEPTED_FLIGHT_FOUND' else 'N')
assert sum(r['exp'] == 'CAT108' for r in rows) == 424 and sum(r['exp'] == 'CAT7677' for r in rows) == 24

# 2. earlier terminal catalogue
s = open('flight-lab/assets/data.js').read(); leg = json.loads(s[s.index('{'):s.rindex('}')+1])
larr = {a['index']: a for a in leg['arrivals']}
LMARK = {'compatible':'A','stillPowered':'O','terminalIncomplete':'I','policyStop':'N','policyAndEarlyFuel':'N','earlyFuel':'N','timingMiss':'N','uncomputed':'U'}
for c in leg['configurations']:
    a = larr[c['arrival']]; lab = leg['statusLabels'][c['status']]
    if c['status'] == 'uncomputed' and c['evidence'] != 'none': lab += ' (' + leg['evidenceLabels'][c['evidence']] + ')'
    add(exp='LEGACY', id=c['cellId'], group='arrival %d' % c['arrival'], mach=c['mach'], level_ft=round(a['heightM']/0.3048), level_kind='geometric height at 19:41',
        lat1941=None, lon1941=None, climb='U' if c['noClimb'] else 'C', climb_text='no climb' if c['noClimb'] else 'climb starting %d s after 19:41:03' % round(c['climbSeconds']),
        outcome=lab, mark=LMARK[c['status']])
assert sum(r['exp'] == 'LEGACY' for r in rows) == 5750

# 3. the two low-speed runs (tables copied from the pinned source commits; see data/low-speed-northern/README.md)
LO = {'COMPATIBLE_RETURNED_FLIGHT':('A','Compatible returned flight'),'OUTSIDE_RESPONSE_FAMILY:FUEL_EVENT_AFTER_FINAL_TRANSMISSIONS':('O','Engine fuel remains after the final transmissions; outside the response studied'),'NO_COMPATIBLE_RESPONSE_IN_COMPLETED_MAP':('N','No compatible response in the completed map')}
for e, f, n in (('LOWN','NORTHERN_CLOSING_CONFIGURATION_RESULTS.csv',25), ('LOW65','BELOW_MACH065_CONFIGURATION_RESULTS.csv',28)):
    t = R('data/low-speed-northern/' + f); assert len(t) == n
    for c in t:
        ai = int(c['configuration'][1:3]); a = larr[ai]; nc = c['climb_start_s'] == 'no climb'
        add(exp=e, id=c['configuration'], group='arrival %d' % ai, mach=float(c['target_Mach']), level_ft=round(a['heightM']/0.3048), level_kind='geometric height at 19:41',
            lat1941=None, lon1941=None, climb='U' if nc else 'C', climb_text='no climb' if nc else 'climb starting %d s after 19:41:03' % round(float(c['climb_start_s'])),
            outcome=LO[c['outcome']][1], mark=LO[c['outcome']][0])

# 4. LRC pilot: 24 configurations from 48 side outcomes
LARR = {1:(0.67,25661),2:(0.75,25661),3:(0.67,27830),4:(0.75,27830),5:(0.75,29987),6:(0.78,29987)}   # REPORT.md arrival table; levels are the catalogue's 365.1, 331.7, 300.9 hPa
POL = {'OWN':('U','own Mach, unchanged level'),'LRC':('U','LRC, unchanged level'),'STEP':('C','LRC step climb'),'CC':('CC','LRC continuous climb')}
sides = collections.defaultdict(list)
for x in R('data/lrc-cruise-climb-pilot/pilot_config_sides.csv'): sides[x['config']].append(x['ending'])
assert len(sides) == 24
for cfg, en in sorted(sides.items()):
    ai = int(cfg[1]); pol = cfg.split('_')[1]; m, lv = LARR[ai]
    mk = 'A' if 'ACCEPTED_FLIGHT_FOUND' in en else 'I' if 'ACCEPTED_FLIGHT_ONLY_ON_AN_END_OF_THE_SEARCHED_RANGE' in en else 'N'
    add(exp='LRC', id=cfg, group='arrival %d' % ai, mach=m, level_ft=lv, level_kind='pressure altitude at 19:41 (level changes under climbing schedules)', lat1941=None, lon1941=None,
        climb=POL[pol][0], climb_text=POL[pol][1], outcome='left: %s; right: %s' % tuple(x.replace('_',' ').lower() for x in en), mark=mk)

# 5. TASK042 trials
t = R('data/task042-mach080-084/TRIALS_523.csv'); assert len(t) == 523
for c in t:
    el = c['original_eligible'] == 'True'; rs = c['original_reasons']
    mk = 'A' if el else 'O' if rs.startswith('LOSS_AFTER_WINDOW_OR_UNRESOLVED') else 'N'
    add(exp='T042', id=c['id'][:12], group=c['label'].split(':')[0].rsplit('_M',1)[0].replace('_',' '), mach=float(c['starting_mach']), level_ft=None, level_kind='not saved in the trial table',
        lat1941=None, lon1941=None, climb='NR', climb_text='not recorded in the trial table',
        outcome='eligible under the original conditions' if el else 'not eligible: ' + rs.replace('_',' ').lower() + ' (' + c['original_resource_status'].replace('_',' ').lower() + ')', mark=mk)

# index CSV
os.makedirs(OUT, exist_ok=True)
with open(OUT + '/UNIFIED_INDEX.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['experiment','experiment_name','id','arrival_or_group','mach','level_ft','level_kind','latitude_1941','longitude_1941','position_1941','climb_policy','original_outcome','mark','mark_meaning','article','source'])
    for r in rows:
        E_ = EXP[r['exp']]
        w.writerow([r['exp'],E_['name'],r['id'],r['group'],r['mach'],'' if r['level_ft'] is None else r['level_ft'],r['level_kind'],'' if r['lat1941'] is None else round(r['lat1941'],4),'' if r['lon1941'] is None else round(r['lon1941'],4),
                    'saved' if r['lat1941'] is not None else 'not saved in the public table',r['climb_text'],r['outcome'],r['mark'],MARKS[r['mark']],E_['article'],E_['source']])

# cells: one mark per (experiment, arrival or group, speed, level)
cells = collections.OrderedDict()
for r in rows:
    k = (r['exp'], r['group'], r['mach'], r['level_ft'])
    c = cells.setdefault(k, dict(e=r['exp'], g=r['group'], m=r['mach'], y=r['level_ft'], yk=r['level_kind'], la=r['lat1941'], lo=r['lon1941'], n=collections.Counter(), cp=set(), cfg=[]))
    c['n'][r['mark']] += 1; c['cp'].add(r['climb']); c['cfg'].append([r['id'], r['climb_text'], r['mark'], r['outcome'], r['climb']])
# sub-lanes for cells without a saved 19:41 position
lanes = []
for e in ('LEGACY','LOWN','LOW65','LRC','T042'):
    for g in sorted({c['g'] for c in cells.values() if c['e'] == e}, key=lambda s: (len(s), s)):
        lanes.append((e, g))
merged = {}
for e, g in lanes:   # the two low-speed runs use the earlier catalogue's arrivals: share its lanes
    merged[(e, g)] = ('LEGACY', g) if e in ('LOWN','LOW65') else (e, g)
order = []; [order.append(v) for v in merged.values() if v not in order]
clist = []
for k, c in cells.items():
    ln = None if c['la'] is not None else order.index(merged[(c['e'], c['g'])])
    clist.append(dict(e=c['e'], g=c['g'], m=c['m'], y=c['y'], yk=c['yk'], la=None if c['la'] is None else round(c['la'],4), lo=None if c['lo'] is None else round(c['lo'],4), ln=ln,
                      n={m: c['n'][m] for m in PRI if c['n'][m]}, cp=sorted(c['cp']), cfg=c['cfg']))
cid = {(c['e'], c['g'], c['m'], c['y']): i for i, c in enumerate(clist)}

# positions for the linked map; each point carries the index of its cell
pts = {'t0011': [], 'tfuel': [], 't001937': []}
cfgcell = {}
for r in rows: cfgcell[(r['exp'], r['id'])] = cid[(r['exp'], r['group'], r['mach'], r['level_ft'])]
catcfg = {c['id']: ('CAT108' if c['run'] == 'CRUISE_LEVEL_PRODUCTION_108' else 'CAT7677') for c in cat['configurations']}
fl2cfg = {}
for f in cat['flights']:
    ci = cfgcell[(catcfg[f['configId']], f['configId'])]; fl2cfg[f['id']] = ci
    p = f.get('position0011')
    if p: pts['t0011'].append([round(p['latitude'],3), round(p['longitude'],3), ci])
    x = f.get('exhaustion') or {}
    if x.get('position'): pts['tfuel'].append([round(x['position']['latitude'],3), round(x['position']['longitude'],3), ci])
resp = R('data/terminal-responses-266/sources/RESPONSES.csv'); miss = 0
for x in resp:
    if x['latitude_at_0019_37'] and x['longitude_at_0019_37']:
        ci = fl2cfg.get(x['flight_id'])
        if ci is None: miss += 1; continue
        pts['t001937'].append([round(float(x['latitude_at_0019_37']),3), round(float(x['longitude_at_0019_37']),3), ci])
for f in leg['flights']:
    ci = cfgcell.get(('LEGACY', f['configId'].split('|')[1]))
    if ci is not None and f.get('latAt0011') is not None: pts['t0011'].append([round(f['latAt0011'],3), round(f['lonAt0011'],3), ci])
for p in leg['points']:
    ci = cfgcell.get(('LEGACY', p['configId'].split('|')[1]))
    if ci is not None and p.get('lat') is not None and p['experiment'] == 'FPC': pts['t001937'].append([round(p['lat'],3), round(p['lon'],3), ci])
for x in R('data/combined-endings/northern_closing_001937.csv'):
    ci = cfgcell.get(('LOWN', x['parent_id'].split('#')[0]))
    if ci is not None: pts['t001937'].append([round(float(x['latitude_deg']),3), round(float(x['longitude_deg']),3), ci])
for x in R('data/lrc-cruise-climb-pilot/pilot_accepted_flights.csv'):
    ci = cfgcell.get(('LRC', x['configuration']))
    if ci is not None and x['event_lat']: pts['tfuel'].append([round(float(x['event_lat']),3), round(float(x['event_lon']),3), ci])
rings = {r['t'][11:16]: r for r in json.load(open('data/rings.json'))['rings']}
summary = collections.OrderedDict()
for r in rows: summary.setdefault(r['exp'], collections.Counter())[r['mark']] += 1
meta = dict(experiments=EXP, marks=MARKS, lanes=[list(x) for x in order], counts={e: dict(v) for e, v in summary.items()}, rows=len(rows), cells=len(clist),
            mapCounts={k: len(v) for k, v in pts.items()}, responsesWithoutFlight=miss, rings={k: [rings[k]['clat'], rings[k]['clon'], rings[k]['theta']] for k in ('00:11','00:19')})

open(OUT + '/grid.js', 'w').write('window.MH370_GRID=' + json.dumps(dict(meta=meta, cells=clist, pts=pts), separators=(',', ':')) + ';')
with open(OUT + '/COVERAGE.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['experiment','name','rows','accepted_or_compatible','outside_response_studied','incomplete','none_accepted','not_computed','speed_min','speed_max','level_axis','position_1941_axis'])
    for e, v in summary.items():
        ms = [r['mach'] for r in rows if r['exp'] == e]; r0 = next(r for r in rows if r['exp'] == e)
        w.writerow([e, EXP[e]['name'], sum(v.values()), v['A'], v['O'], v['I'], v['N'], v['U'], min(ms), max(ms), r0['level_kind'], 'saved' if r0['lat1941'] is not None else 'not saved in the public table'])
print('rows', len(rows), 'cells', len(clist), {e: dict(v) for e, v in summary.items()}, meta['mapCounts'], 'responses without a catalogue flight', miss, 'lanes', len(order))
