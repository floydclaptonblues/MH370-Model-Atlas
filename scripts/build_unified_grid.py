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
 'CONT74': dict(name='Two-turn continuation of 74 arrivals', date='25–27 November 2026', article='runs.html#continuation-74', method='methods.html#cruise-production-method',
   rule='Accepted flight: meets the timing bands at 20:41, 21:41 and 00:11 UTC with model support and engine fuel at 00:11, in a two-sided first-turn search from one of 74 selected arrivals. The 22:41 measurement was not used. "None accepted" describes the searched range only.',
   source='data/continuation-74/CONFIGURATIONS_280.csv', engine='full flight engine'),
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
 'BLANKET': dict(name='Cruise blanket solve (fast model), 21,788 timing solutions', date='15 December 2026', article='cruise-blanket.html', method='cruise-blanket.html',
   rule='Fast-model timing solutions for one route family: timing at 20:41, 21:41 and 00:11 only; frequency and the 22:41 measurement are not used. "Accepted": engine fuel above the reserve at 00:11 and inside the lift limit. "Possible": within 80 kg of the fuel reserve or 0.003 of the lift limit, the fast model\'s resolution. These are fast-model results, not flight-engine results.',
   source='data/cruise-blanket-20261215/blanket_solutions.csv.gz', engine='fast model'),
 'CROSS': dict(name='19:41 crossing table, 765 arrival states', date='December 2026', article='crossing-and-endings.html', method='crossing-and-endings.html',
   rule='Arrival states on the 19:41 ring at five speeds. These are starting states for later experiments. They are not tested flights and carry no outcome.',
   source='data/crossing-1941/priority_102_arrivals.csv', engine='full flight engine'),
 'T042': dict(name='Starting Mach 0.80–0.84 (TASK042), 523 saved trials', date='21 November 2026', article='mach080-084.html', method='methods.html#mach080-084-method',
   rule='523 unique saved search trials. "Eligible": the trial met that experiment\'s original model-support and fuel-window conditions. Trials are optimiser samples, not accepted flights; fit acceptance was not certified in that experiment.',
   source='data/task042-mach080-084/TRIALS_523.csv', engine='full flight engine'),
}
MARKS = {'A':'Flight engine: compatible or accepted under that experiment\'s own rule','a':'Fast model: accepted','O':'Flight engine: tested, outside the response studied','I':'Flight engine: tested, incomplete or only at an end of the searched range','p':'Fast model: possible, within the fast model\'s resolution','N':'Flight engine: tested, none accepted under that experiment\'s rule','n':'Fast model: fuel ends before 00:11, or beyond the lift limit','S':'Starting state at 19:41, not a tested flight','U':'Planned, not computed'}
PRI = 'AaOIpNnSU'
FUEL = {'B':'Fuel ends before the required powered time (00:11, or that experiment\'s fuel window)','W':'Fuel ends between 00:11 and the final transmissions (or inside that experiment\'s fuel window)','P':'Fuel ends after the final transmissions or window, or the record ends still powered','X':'Not recorded, or not reached'}
Q2241 = {'M':'Meets the 22:41 timing','O':'Outside the 22:41 timing band','E':'Flight ended before 22:41','N':'Not compared, or not on the public record'}
Q41 = {'WITHIN_43_US':'M','OUTSIDE_43_US':'O','STOPPED_BEFORE_EPOCH':'E'}
ISA = lambda hpa: round(145366.45*(1-(hpa/1013.25)**0.190284))
rows = []      # one per configuration or trial
def add(**k): rows.append(k)

# 1. cruise catalogue (both runs)
cat = json.load(open('data/cruise-production-108/catalogue.json'))
arr = {a['id']: a for a in cat['arrivals']}
CONT = {'FUEL_EXHAUSTION_BETWEEN_0011_00_AND_0019_37':'W','FUEL_EXHAUSTION_AFTER_0019_37':'P','POWERED_TO_0040_CERTIFIED':'P'}
cfuel = collections.defaultdict(set)
for f in cat['flights']: cfuel[f['configId']].add(CONT[f['continuation']])
q2241 = collections.defaultdict(set)
for x in R('data/check-2241-266/sources/STAGE_B_RESULTS.csv'): q2241[x['flight_id'].split('.F')[0]].add('M' if x['timing_status'] == 'MEETS_THE_2241_TIMING' else 'O')
s7 = {(x['configuration'], x['side'], x['solution_index']): x for x in R('data/cruise-production-108/sources-mach-076-077/PROD_SOLUTIONS.csv')}
for x in R('data/cruise-mach-076-077/flights_27.csv'):   # the page's criterion is 43 microseconds
    cfg = x['flight'].split('#')[0]
    if x['timing_residual_2241_us']: q2241[cfg].add('M' if abs(float(x['timing_residual_2241_us'])) <= 43 else 'O')
for c in cat['configurations']:
    a = arr[c['arrival']]; e = 'CAT108' if c['run'] == 'CRUISE_LEVEL_PRODUCTION_108' else 'CAT7677'
    fz = cfuel.get(c['id'])
    if not fz:
        tc = [c[s_]['trialCounts'] for s_ in ('left','right')]
        fz = {'B'} if sum(t['total'] for t in tc) > 0 and sum(t['withEngineFuel'] for t in tc) == 0 else {'X'}
    add(exp=e, id=c['id'], group=c['arrival'], mach=c['mach'], level_ft=c['levelFt'], level_kind='pressure altitude',
        lat1941=a['latitude1941'], lon1941=a['longitude1941'], climb='U' if c['kind'] == 'UNCHANGED_LEVEL_CONTROL' else 'C',
        climb_text='unchanged level' if c['kind'] == 'UNCHANGED_LEVEL_CONTROL' else 'climb to this level',
        outcome=c['summary'], mark='A' if c['summary'] == 'ACCEPTED_FLIGHT_FOUND' else 'N', fuel=''.join(sorted(fz)), q=''.join(sorted(q2241.get(c['id'], {'N'}))))
assert sum(r['exp'] == 'CAT108' for r in rows) == 424 and sum(r['exp'] == 'CAT7677' for r in rows) == 24

# 1b. two-turn continuation of 74 arrivals (cleared extract; the 22:41 comparison of these flights is not in the extract)
c74f = R('data/continuation-74/ACCEPTED_FLIGHTS_89.csv'); c74fuel = collections.defaultdict(set)
c74q = {x['flight_uid']: Q41[x['timing_status']] for x in R('data/check-2241-saved-20261224/CONTINUATION_2241_89.csv')}; assert len(c74q) == 89
c74cq = collections.defaultdict(set)
for x in c74f: c74cq[x['configuration']].add(c74q[x['flight_uid']])
for x in c74f: c74fuel[x['configuration']].add(CONT[x['continuation']])
for x in R('data/continuation-74/CONFIGURATIONS_280.csv'):
    en = (x['ending_left'], x['ending_right']); fz = set(c74fuel.get(x['configuration'], set()))
    if not fz: fz = {'B'} if any(s.startswith('FUEL_EXHAUSTED_BEFORE') for s in en) and not any(s.startswith('ACCEPTED') for s in en) else {'X'}
    same = abs(float(x['level_pressure_hPa']) - float(x['incoming_pressure_hPa'])) < 0.01
    add(exp='CONT74', id=x['configuration'], group=x['arrival'], mach=float(x['Mach_1941']), level_ft=ISA(float(x['level_pressure_hPa'])), level_kind='pressure altitude',
        lat1941=float(x['latitude_1941']), lon1941=float(x['longitude_1941']), climb='U' if same else 'C', climb_text='unchanged level' if same else 'climb to this level',
        outcome='left: %s; right: %s' % tuple(s.replace('_', ' ').lower() for s in en),
        mark='A' if x['outcome'] == 'accepted flight found' else 'I' if any(s == 'ACCEPTED_FLIGHT_ONLY_ON_AN_END_OF_THE_SEARCHED_RANGE' for s in en) else 'N', fuel=''.join(sorted(fz)), q=''.join(sorted(c74cq.get(x['configuration'], {'N'}))))
assert sum(r['exp'] == 'CONT74' for r in rows) == 280 and sum(r['exp'] == 'CONT74' and r['mark'] == 'A' for r in rows) == 65

# 2. earlier terminal catalogue
s = open('flight-lab/assets/data.js').read(); leg = json.loads(s[s.index('{'):s.rindex('}')+1])
larr = {a['index']: a for a in leg['arrivals']}
L41 = {x['arrival_id']: x for x in R('data/unified-grid/EARLIER_CATALOGUE_ARRIVALS_1941.csv')}; assert all(a['id'] in L41 for a in leg['arrivals'])
LFUEL = {'UNCOMPUTED':'X','NOT_REACHED_OR_NOT_EXTENDED':'X','FUEL_AFTER_FINAL_TRANSMISSIONS_OUTSIDE_RESPONSE_FAMILY':'P','FUEL_EVENT_WITHIN_RESPONSE_FAMILY':'W','FUEL_BEFORE_REQUIRED_POWERED_EPOCH':'B'}
def lpos(ai):
    x = L41[larr[ai]['id']]; return float(x['latitude']), float(x['longitude']), ISA(float(x['pressure_hPa']))
LMARK = {'compatible':'A','stillPowered':'O','terminalIncomplete':'I','policyStop':'N','policyAndEarlyFuel':'N','earlyFuel':'N','timingMiss':'N','uncomputed':'U'}
for c in leg['configurations']:
    a = larr[c['arrival']]; lab = leg['statusLabels'][c['status']]
    if c['status'] == 'uncomputed' and c['evidence'] != 'none': lab += ' (' + leg['evidenceLabels'][c['evidence']] + ')'
    la_, lo_, lv_ = lpos(c['arrival'])
    add(exp='LEGACY', id=c['cellId'], group='arrival %d' % c['arrival'], mach=c['mach'], level_ft=lv_, level_kind='pressure altitude at 19:41 (from the saved pressure, standard atmosphere)',
        fuel=LFUEL[leg['dimensionSets'][c['dimensionSet']]['fuel']], q='N', lat1941=la_, lon1941=lo_, climb='U' if c['noClimb'] else 'C', climb_text='no climb' if c['noClimb'] else 'climb starting %d s after 19:41:03' % round(c['climbSeconds']),
        outcome=lab, mark=LMARK[c['status']])
assert sum(r['exp'] == 'LEGACY' for r in rows) == 5750

# 3. the two low-speed runs (tables copied from the pinned source commits; see data/low-speed-northern/README.md)
LO = {'COMPATIBLE_RETURNED_FLIGHT':('A','Compatible returned flight'),'OUTSIDE_RESPONSE_FAMILY:FUEL_EVENT_AFTER_FINAL_TRANSMISSIONS':('O','Engine fuel remains after the final transmissions; outside the response studied'),'NO_COMPATIBLE_RESPONSE_IN_COMPLETED_MAP':('N','No compatible response in the completed map')}
for e, f, n in (('LOWN','NORTHERN_CLOSING_CONFIGURATION_RESULTS.csv',25), ('LOW65','BELOW_MACH065_CONFIGURATION_RESULTS.csv',28)):
    t = R('data/low-speed-northern/' + f); assert len(t) == n
    n19 = collections.defaultdict(set)
    for x in R('data/check-2241-northern19/northern19_2241_comparison.csv'): n19[x['configuration_id']].add('M' if x['timing_status'] == 'MEETS_THE_2241_TIMING' else 'O')
    for c in t:
        ai = int(c['configuration'][1:3]); a = larr[ai]; nc = c['climb_start_s'] == 'no climb'; la_, lo_, lv_ = lpos(ai)
        fz = 'P' if LO[c['outcome']][0] == 'O' else ('W' if float(c['fuel_exhaustion_minus_0019_29_s']) <= 0 else 'P')
        add(exp=e, id=c['configuration'], group='arrival %d' % ai, mach=float(c['target_Mach']), level_ft=lv_, level_kind='pressure altitude at 19:41 (from the saved pressure, standard atmosphere)',
            fuel=fz, q=''.join(sorted(n19.get(c['configuration'], {'N'}))) if e == 'LOWN' else 'N', lat1941=la_, lon1941=lo_, climb='U' if nc else 'C', climb_text='no climb' if nc else 'climb starting %d s after 19:41:03' % round(float(c['climb_start_s'])),
            outcome=LO[c['outcome']][1], mark=LO[c['outcome']][0])

# 4. LRC pilot: 24 configurations from 48 side outcomes
LARR = {1:(0.67,25661),2:(0.75,25661),3:(0.67,27830),4:(0.75,27830),5:(0.75,29987),6:(0.78,29987)}   # REPORT.md arrival table; levels are the catalogue's 365.1, 331.7, 300.9 hPa
POL = {'OWN':('U','own Mach, unchanged level'),'LRC':('U','LRC, unchanged level'),'STEP':('C','LRC step climb'),'CC':('CC','LRC continuous climb')}
sides = collections.defaultdict(list)
for x in R('data/lrc-cruise-climb-pilot/pilot_config_sides.csv'): sides[x['config']].append(x['ending'])
assert len(sides) == 24
lq = collections.defaultdict(set); lf = collections.defaultdict(set)
for x in R('data/lrc-cruise-climb-assessment/ASSESSMENT_42_ROWS.csv'): lq[x['group']].add('M' if x['timing_status'] == 'MEETS_THE_2241_TIMING' else 'O')
def lrc_fuel(x):   # fuel event after 00:19:37 UTC, or no event in the record: after the final transmissions
    t = x['event_utc'][11:19]
    return 'W' if x['continuation_ending'] == 'FUEL_EVENT' and t and '00:11:00' <= t <= '00:19:37' else 'P'
for x in R('data/lrc-cruise-climb-pilot/pilot_accepted_flights.csv'): lf[x['configuration']].add(lrc_fuel(x))
for cfg, en in sorted(sides.items()):
    ai = int(cfg[1]); pol = cfg.split('_')[1]; m, lv = LARR[ai]
    fz = set(lf.get(cfg, set()))
    if any(x.startswith('FUEL_EXHAUSTED_BEFORE') for x in en): fz.add('B')
    if not fz: fz = {'X'}
    mk = 'A' if 'ACCEPTED_FLIGHT_FOUND' in en else 'I' if 'ACCEPTED_FLIGHT_ONLY_ON_AN_END_OF_THE_SEARCHED_RANGE' in en else 'N'
    add(exp='LRC', id=cfg, group='arrival %d' % ai, mach=m, level_ft=lv, level_kind='pressure altitude at 19:41 (level changes under climbing schedules)', lat1941=None, lon1941=None,
        fuel=''.join(sorted(fz)), q=''.join(sorted(lq.get(cfg, {'N'}))), climb=POL[pol][0], climb_text=POL[pol][1], outcome='left: %s; right: %s' % tuple(x.replace('_',' ').lower() for x in en), mark=mk)

# 5. TASK042 trials
t = R('data/task042-mach080-084/TRIALS_523.csv'); assert len(t) == 523
t42q = {x['id']: Q41[x['arc5_timing']] for x in R('data/check-2241-saved-20261224/TASK042_2241_523.csv')}; assert len(t42q) == 523
for c in t:
    el = c['original_eligible'] == 'True'; rs = c['original_reasons']
    mk = 'A' if el else 'O' if rs.startswith('LOSS_AFTER_WINDOW_OR_UNRESOLVED') else 'N'
    add(exp='T042', id=c['id'][:12], group=c['label'].split(':')[0].rsplit('_M',1)[0].replace('_',' '), mach=float(c['starting_mach']), level_ft=None, level_kind='not saved in the trial table',
        fuel='W' if el else 'P' if mk == 'O' else 'B', q=t42q[c['id']], lat1941=None, lon1941=None, climb='NR', climb_text='not recorded in the trial table',
        outcome='eligible under the original conditions' if el else 'not eligible: ' + rs.replace('_',' ').lower() + ' (' + c['original_resource_status'].replace('_',' ').lower() + ')', mark=mk)

# 6. 19:41 crossing table: starting states
for x in R('data/crossing-1941/priority_102_arrivals.csv'):
    add(exp='CROSS', id=x['representative'][:12], group='family ' + x['family'], mach=float(x['mach_1941']), level_ft=round(float(x['geometric_height_m'])/0.3048), level_kind='geometric height at 19:41',
        fuel='X', q='N', lat1941=float(x['latitude']), lon1941=float(x['longitude']), climb='NR', climb_text='not applicable (starting state)', outcome='starting state; no outcome', mark='S')
# 7. cruise blanket solve (fast model): aggregated by start, speed and cruise level; rows stay in the published table
import gzip
BST = {'accepted':'a','possible':'p','fuel ends before 00:11':'n','beyond the lift limit':'n'}
blanket = collections.OrderedDict(); bpts = {'t0011': [], 'tfuel': [], 'thorizon': []}; nb = 0
bq = {int(x['public_csv_data_row']): (Q41[x['arc5_timing_status']], x['status']) for x in R('data/check-2241-saved-20261224/BLANKET_2241_9963.csv')}; assert len(bq) == 9963; nbq = 0
with gzip.open('data/cruise-blanket-20261215/blanket_solutions.csv.gz', 'rt') as fh:
    for x in csv.DictReader(fh):
        nb += 1; mk = BST[x['status']]; cl = 'U' if x['incoming_level_ft'] == x['cruise_level_ft'] else 'C'
        fe = x['fuel_event_s_before_001929']
        fz = 'B' if x['status'] == 'fuel ends before 00:11' else ('P' if fe == '' else ('W' if float(fe) >= 0 else 'P'))
        import math
        lb = math.floor(float(x['latitude_1941'])*2 + 1e-9)/2          # display bin: half a degree of 19:41 latitude, stated on the page
        k = (float(x['Mach']), int(x['cruise_level_ft']), lb)
        b = blanket.setdefault(k, dict(k=collections.Counter(), st=collections.Counter(), inc=set()))
        qc = 'N'
        if nb in bq: assert bq[nb][1] == x['status'], nb; qc = bq[nb][0]; nbq += 1
        b['k'][mk + '|' + cl + '|' + fz + '|' + qc] += 1; b['st'][x['status']] += 1; b['inc'].add(int(x['incoming_level_ft']))
        bcode = (mk, cl, fz, qc)
        bpts['t0011'].append((round(float(x['latitude_0011']),2), round(float(x['longitude_0011']),2), k, bcode))
        # the source fills this position column for every row; without a recorded event time it is the state at the end of the
        # modelled cruise with engine fuel remaining, not a fuel-exhaustion position (corrected 23 Dec 2026)
        if x['latitude_fuel_event']: bpts['tfuel' if x['fuel_event_utc_s_after_midnight'] else 'thorizon'].append((round(float(x['latitude_fuel_event']),2), round(float(x['longitude_fuel_event']),2), k, bcode))
assert nb == 21788 and nbq == 9963
# index CSV: every flight-engine row and starting state; the blanket solve's 21,788 rows stay in its own published table
os.makedirs(OUT, exist_ok=True)
with open(OUT + '/UNIFIED_INDEX.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['experiment','experiment_name','id','arrival_or_group','mach','level_ft','level_kind','latitude_1941','longitude_1941','position_1941','climb_policy','original_outcome','mark','mark_meaning','fuel_class','timing_2241','article','source'])
    for r in rows:
        E_ = EXP[r['exp']]
        w.writerow([r['exp'],E_['name'],r['id'],r['group'],r['mach'],'' if r['level_ft'] is None else r['level_ft'],r['level_kind'],'' if r['lat1941'] is None else round(r['lat1941'],4),'' if r['lon1941'] is None else round(r['lon1941'],4),
                    'saved' if r['lat1941'] is not None else 'not saved in the public table',r['climb_text'],r['outcome'],r['mark'],MARKS[r['mark']],
                    '; '.join(FUEL[c] for c in r['fuel']),'; '.join(Q2241[c] for c in r['q']),E_['article'],E_['source']])

# cells: one mark per (experiment, arrival or group, speed, level)
cells = collections.OrderedDict()
for r in rows:
    k = (r['exp'], r['group'], r['mach'], r['level_ft'], r['id'] if r['exp'] == 'CROSS' else '')
    c = cells.setdefault(k, dict(e=r['exp'], g=r['group'], m=r['mach'], y=r['level_ft'], yk=r['level_kind'], la=r['lat1941'], lo=r['lon1941'], k=collections.Counter(), cfg=[]))
    for fz in r['fuel']:
        for q in r['q']: c['k'][r['mark'] + '|' + r['climb'] + '|' + fz + '|' + q] += 1
    c['cfg'].append([r['id'], r['climb_text'], r['mark'], r['outcome'], r['climb'], r['fuel'], r['q']])
TXT = []; TI = {}
def tix(s):
    if s not in TI: TI[s] = len(TXT); TXT.append(s)
    return TI[s]
YK = []
order = []
for e in ('LRC','T042'):
    for g in sorted({c['g'] for c in cells.values() if c['e'] == e}): order.append((e, g))
clist = []
for k, c in cells.items():
    ln = None if c['la'] is not None else order.index((c['e'], c['g']))
    clist.append(dict(e=c['e'], g=c['g'], m=c['m'], y=c['y'], yk=c['yk'], la=None if c['la'] is None else round(c['la'],4), lo=None if c['lo'] is None else round(c['lo'],4), ln=ln, k=dict(c['k']), cfg=[[x[0], tix(x[1]), x[2], tix(x[3]), x[4], x[5], x[6]] for x in c['cfg']]))
cid = {k: i for i, k in enumerate(cells.keys())}
bid = {}
for k, b in blanket.items():
    bid[k] = len(clist)
    clist.append(dict(e='BLANKET', g='starts from %.1f° to %.1f° latitude on the 19:41 arc' % (k[2], k[2]+0.5), m=k[0], y=k[1], yk='cruise level, pressure altitude', la=k[2]+0.25, lo=None, ln=None,
                      k=dict(b['k']), st=dict(b['st']), inc=sorted(b['inc'])))

# positions for the linked map. Each point carries the index of its cell and a code for that one flight
# (outcome mark and climb policy of its row; fuel class and 22:41 class of the flight itself), so the map filters flight by flight.
pts = {'t0011': [], 'tfuel': [], 'thorizon': [], 't001937': []}
PC = []; PCI = {}
def pc(mark, climb, fuel, q):
    s = mark + '|' + climb + '|' + fuel + '|' + q
    if s not in PCI: PCI[s] = len(PC); PC.append(s)
    return PCI[s]
cfgcell = {}; rowinfo = {}
for r in rows:
    cfgcell[(r['exp'], r['id'])] = cid[(r['exp'], r['group'], r['mach'], r['level_ft'], r['id'] if r['exp'] == 'CROSS' else '')]; rowinfo[(r['exp'], r['id'])] = r
catcfg = {c['id']: ('CAT108' if c['run'] == 'CRUISE_LEVEL_PRODUCTION_108' else 'CAT7677') for c in cat['configurations']}
fq = {x['flight_id']: ('M' if x['timing_status'] == 'MEETS_THE_2241_TIMING' else 'O') for x in R('data/check-2241-266/sources/STAGE_B_RESULTS.csv')}
fl = {}
for f in cat['flights']:
    e = catcfg[f['configId']]; r = rowinfo[(e, f['configId'])]; ci = cfgcell[(e, f['configId'])]
    q = fq.get(f['id']) or (r['q'] if len(r['q']) == 1 else 'N')
    code = pc(r['mark'], r['climb'], CONT[f['continuation']], q); fl[f['id']] = (ci, code)
    p = f.get('position0011')
    if p: pts['t0011'].append([round(p['latitude'],3), round(p['longitude'],3), ci, code])
    x = f.get('exhaustion') or {}
    if x.get('position'): pts['tfuel'].append([round(x['position']['latitude'],3), round(x['position']['longitude'],3), ci, code])
resp = R('data/terminal-responses-266/sources/RESPONSES.csv'); miss = 0
for x in resp:
    if x['latitude_at_0019_37'] and x['longitude_at_0019_37']:
        if x['flight_id'] not in fl: miss += 1; continue
        ci, code = fl[x['flight_id']]
        pts['t001937'].append([round(float(x['latitude_at_0019_37']),3), round(float(x['longitude_at_0019_37']),3), ci, code])
LFC = {'FUEL_EVENT_COMPATIBLE_WITH_FAMILY':'W','FUEL_EVENT_AFTER_FINAL_TRANSMISSIONS':'P','':'X'}
lfl = {}
for f in leg['flights']:
    k = ('LEGACY', f['configId'].split('|')[1])
    if k not in cfgcell: continue
    r = rowinfo[k]; code = pc(r['mark'], r['climb'], LFC[f.get('fuelClass') or ''], 'N'); lfl[f['id']] = (cfgcell[k], code)
    if f.get('latAt0011') is not None: pts['t0011'].append([round(f['latAt0011'],3), round(f['lonAt0011'],3), cfgcell[k], code])
for p in leg['points']:
    if p.get('lat') is None or p['experiment'] != 'FPC': continue
    k = ('LEGACY', p['configId'].split('|')[1])
    if k not in cfgcell: continue
    ci, code = lfl.get(p['flightId'], (cfgcell[k], pc(rowinfo[k]['mark'], rowinfo[k]['climb'], rowinfo[k]['fuel'][0], 'N')))
    pts['t001937'].append([round(p['lat'],3), round(p['lon'],3), ci, code])
nq = {x['flight_id']: ('M' if x['timing_status'] == 'MEETS_THE_2241_TIMING' else 'O') for x in R('data/check-2241-northern19/northern19_2241_comparison.csv')}
for x in R('data/combined-endings/northern_closing_001937.csv'):
    k = ('LOWN', x['parent_id'].split('#')[0])
    if k in cfgcell:
        r = rowinfo[k]; pts['t001937'].append([round(float(x['latitude_deg']),3), round(float(x['longitude_deg']),3), cfgcell[k], pc(r['mark'], r['climb'], r['fuel'][0], nq.get(x['parent_id'], 'N'))])
aq = {x['flight_id']: ('M' if x['timing_status'] == 'MEETS_THE_2241_TIMING' else 'O') for x in R('data/lrc-cruise-climb-assessment/ASSESSMENT_42_ROWS.csv')}
for x in R('data/lrc-cruise-climb-pilot/pilot_accepted_flights.csv'):
    k = ('LRC', x['configuration'])
    if k in cfgcell and x['event_lat']:
        r = rowinfo[k]; fid = '%s:%s:r%s:i%s' % (x['configuration'], x['side'], x['round'], x['index'])
        pts['tfuel'].append([round(float(x['event_lat']),3), round(float(x['event_lon']),3), cfgcell[k], pc(r['mark'], r['climb'], lrc_fuel(x), aq.get(fid, 'N'))])
# continuation flights and their end states; Tier 2 end states on the parents' existing cells.
# A shared response map is drawn once, on its representative flight.
c74code = {}
for x in c74f:
    k = ('CONT74', x['configuration']); r = rowinfo[k]; code = pc(r['mark'], r['climb'], CONT[x['continuation']], c74q[x['flight_uid']]); c74code[x['flight_uid']] = (cfgcell[k], code)
    pts['t0011'].append([round(float(x['latitude_0011']),3), round(float(x['longitude_0011']),3), cfgcell[k], code])
    if x['continuation'].startswith('FUEL_EXHAUSTION') and x['latitude_at_exhaustion']:   # a recorded event only
        pts['tfuel'].append([round(float(x['latitude_at_exhaustion']),3), round(float(x['longitude_at_exhaustion']),3), cfgcell[k], code])
n74 = 0
for x in R('data/continuation-74/END_STATES_001937.csv'):
    ci, code = c74code[x['representative_uid']]; pts['t001937'].append([round(float(x['latitude_001937']),3), round(float(x['longitude_001937']),3), ci, code]); n74 += 1
bysrc = {}
for f in cat['flights']:
    for s_ in f['sourceRows']: bysrc['%s#%s#%s' % (f['configId'], s_['side'], s_['index'])] = f['id']
lrccode = {}
for x in R('data/lrc-cruise-climb-pilot/pilot_accepted_flights.csv'):
    k = ('LRC', x['configuration'])
    if k in cfgcell:
        r = rowinfo[k]; fid = '%s:%s:r%s:i%s' % (x['configuration'], x['side'], x['round'], x['index'])
        lrccode['%s#%s#r%s#%s' % (x['configuration'], x['side'], x['round'], x['index'])] = (cfgcell[k], pc(r['mark'], r['climb'], lrc_fuel(x), aq.get(fid, 'N')))
nt2 = 0; t2miss = 0
for x in R('data/tier2-final-transmissions/END_STATES_001937.csv'):
    u = x['representative_uid']; hit_ = fl.get(bysrc.get(u)) or lrccode.get(u)
    if not hit_: t2miss += 1; continue
    pts['t001937'].append([round(float(x['latitude_001937']),3), round(float(x['longitude_001937']),3), hit_[0], hit_[1]]); nt2 += 1
assert t2miss == 0 and n74 == 1608 and nt2 == 5925, (t2miss, n74, nt2)
for t in ('t0011', 'tfuel', 'thorizon'):
    for la, lo, k, code in bpts[t]: pts[t].append([la, lo, bid[k], pc(*code)])
rings = {r['t'][11:16]: r for r in json.load(open('data/rings.json'))['rings']}
summary = collections.OrderedDict()
for r in rows: summary.setdefault(r['exp'], collections.Counter())[r['mark']] += 1
bs = collections.Counter()
for b in blanket.values():
    for kk, n in b['k'].items(): bs[kk[0]] += n
summary['BLANKET'] = bs
ordered = collections.OrderedDict((e, summary[e]) for e in EXP)
lats = [c['la'] for c in clist if c['la'] is not None]
meta = dict(txt=TXT, pc=PC, experiments=EXP, marks=MARKS, pri=PRI, fuel=FUEL, q2241=Q2241, lanes=[list(x) for x in order], counts={e: dict(v) for e, v in ordered.items()},
            rows=sum(sum(v.values()) for v in ordered.values()), cells=len(clist), latRange=[min(lats), max(lats)],
            mapCounts={k: len(v) for k, v in pts.items()}, responsesWithoutFlight=miss, rings={k: [rings[k]['clat'], rings[k]['clon'], rings[k]['theta']] for k in ('00:11','00:19')})
open(OUT + '/grid.js', 'w').write('window.MH370_GRID=' + json.dumps(dict(meta=meta, cells=clist, pts=pts), separators=(',', ':')) + ';')
with open(OUT + '/COVERAGE.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['experiment','name','engine','rows'] + [MARKS[m] for m in PRI] + ['speed_min','speed_max','level_axis','position_1941_axis'])
    for e, v in ordered.items():
        cs = [c for c in clist if c['e'] == e]; ms = [c['m'] for c in cs]
        w.writerow([e, EXP[e]['name'], EXP[e]['engine'], sum(v.values())] + [v[m] for m in PRI] + [min(ms), max(ms), cs[0]['yk'], 'saved' if cs[0]['la'] is not None else 'not saved in the public table'])
print('rows', meta['rows'], 'cells', len(clist), {e: dict(v) for e, v in ordered.items()}, meta['mapCounts'], 'unmatched responses', miss, 'lanes', len(order), 'lat', meta['latRange'])
