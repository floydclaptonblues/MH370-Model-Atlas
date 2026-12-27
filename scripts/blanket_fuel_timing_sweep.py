#!/usr/bin/env python3
"""Fuel-exhaustion time against satellite timing in the cruise blanket, and what is the same in every flight that fits both.

Reads only files already published in this repository. Runs no flight. Changes no setting of any model.
    python3 scripts/blanket_fuel_timing_sweep.py            write the tables
    python3 scripts/blanket_fuel_timing_sweep.py --check    recompute and compare with the committed tables

Method (the windows were fixed before the counts were made, 25 December 2026):
  1. Rows of blanket_solutions.csv.gz with a recorded fuel-exhaustion time within 30 s, 60 s and 150 s of 00:17:30 UTC.
     00:17:30 is the ATSB's estimate for the second engine, inferred from the 00:19:29 log-on; it is not a recording.
  2. Timing at 20:41, 21:41 and 00:11 is met by every blanket row by construction. The 22:41 comparison is read from
     data/check-2241-saved-20261224/BLANKET_2241_9963.csv (inside or outside 43 microseconds).
  3. 00:19:29: each flight keeps the ground speed it had between 00:11:00 and fuel exhaustion and continues along its
     00:11 track for 509 s. Its distance from the 7th arc is measured twice: from the published arc for 40,000 ft (the
     circle of 44.4701 degrees about 0.5327 N, 64.3347 E in the blanket README), and from the same circle redrawn for the
     flight's own height at 00:11, keeping the distance to the satellite the same. No slowing or descent after fuel
     exhaustion is modelled. 8.5 km on the ground is used as the equivalent of 43 microseconds (approximate).
  4. Invariants: for the flights that are accepted, run out of fuel within 150 s of 00:17:30 and are inside the 22:41
     band, the full range of each quantity. A quantity is listed as "the same in every flight" when its full range is
     within 3 per cent either side of its median (3 degrees for angles, half a degree for positions). That threshold was chosen after the spreads had
     been seen; the ranges are given so a reader can apply another.
  5. Exact burn (added 27 December 2026, method stated before computing): a route is one 19:41 latitude, one level
     before 19:41 and one cruise level. On each route the blanket holds flights at Mach numbers 0.005 apart. Where two
     neighbouring flights run out of fuel either side of 00:17:30, the Mach number that gives exactly 00:17:30 is found
     by straight-line interpolation between them, and the other quantities likewise. These are interpolated values, not
     computed flights. Calibrated airspeed is found from the Mach number and the cruise pressure by the standard
     relation for compressible flow (sea-level pressure 1013.25 hPa, sea-level speed of sound 661.4786 kn).
Distances are great-circle distances on a sphere of radius 6371.0088 km, the same sphere as the published arc circle.
Counts follow the density of the blanket's grid. They are not probabilities.
"""
import csv, gzip, json, os, sys
import numpy as np, pyproj

SRC = 'data/cruise-blanket-20261215/blanket_solutions.csv.gz'
Q41 = 'data/check-2241-saved-20261224/BLANKET_2241_9963.csv'
OUT = 'data/cruise-blanket-20261215/fuel-timing-sweep'
T0, T11, T7 = 17 * 60 + 30, 11 * 60, 19 * 60 + 29
CEN, TH40, RE, RS, H40 = (64.3347, 0.5327), 44.4701, 6371.0088, 42164.0, 12.192
BAND_KM = 8.5
g = pyproj.Geod(a=RE * 1000, b=RE * 1000)

rows = list(csv.DictReader(gzip.open(SRC, 'rt')))
q41 = {int(x['public_csv_data_row']): x['arc5_timing_status'] for x in csv.DictReader(open(Q41))}
N = len(rows)
F = lambda c: np.array([float(x[c]) if x[c] else np.nan for x in rows])
status = np.array([x['status'] for x in rows])
in41 = np.array([q41.get(i + 1) == 'WITHIN_43_US' for i in range(N)])
out41 = np.array([q41.get(i + 1) == 'OUTSIDE_43_US' for i in range(N)])
t = F('fuel_event_utc_s_after_midnight')
la0, lo0, trk, h = F('latitude_0011'), F('longitude_0011'), F('true_track_0011_deg'), F('height_0011_m') / 1000
laf, lof = F('latitude_fuel_event'), F('longitude_fuel_event')
la7 = F('latitude_track_meets_reference_arc7')
has = np.isfinite(t) & np.isfinite(la7) & (t > T11 + 40)

def ang(lo, la):
    return np.degrees(g.inv(lo, la, np.full(len(lo), CEN[0]), np.full(len(lo), CEN[1]))[2] / (RE * 1000))

def along_track_km(lo, la, brg, theta):
    """Distance along the great circle through (lo, la) on bearing brg to the circle of angular radius theta."""
    lo, la, brg, d = lo.copy(), la.copy(), brg.copy(), np.zeros(len(lo))
    for _ in range(60):
        a = ang(lo, la)
        need = (theta - a) * np.pi / 180 * RE
        lo2, la2, _b = g.fwd(lo, la, brg, np.full(len(lo), 1000.0))
        rate = (ang(lo2, la2) - a) * np.pi / 180 * RE
        mv = need / rate
        lo, la, back = g.fwd(lo, la, brg, mv * 1000)
        brg = (back + 180) % 360
        d += mv
        if np.abs(need).max() < 1e-5:
            break
    return d

rho = np.sqrt(RS**2 + (RE + H40)**2 - 2 * RS * (RE + H40) * np.cos(np.radians(TH40)))
M = np.where(has)[0]
gs = np.full(N, np.nan); d40 = np.full(N, np.nan); dh = np.full(N, np.nan)
gs[M] = g.inv(lo0[M], la0[M], lof[M], laf[M])[2] / 1000 / (t[M] - T11)                      # km/s
d40[M] = along_track_km(lo0[M], la0[M], trk[M], np.full(len(M), TH40))
thh = np.degrees(np.arccos((RS**2 + (RE + h[M])**2 - rho**2) / (2 * RS * (RE + h[M]))))
dh[M] = along_track_km(lo0[M], la0[M], trk[M], thh)
assert np.nanmax(np.abs(d40[M] - F('km_0011_to_arc7')[M])) < 0.05, 'published arc distance not reproduced'
off40 = gs * (T7 - T11) - d40          # km past (+) or short (-) of the 40,000 ft arc at 00:19:29
offh = gs * (T7 - T11) - dh            # the same, against the arc at the flight's own height
kn = lambda kms: kms * 1000 / 0.5144

os.makedirs(OUT, exist_ok=True)
files = {}
def table(name, header, body):
    files[name] = '\n'.join([','.join(header)] + [','.join(str(v) for v in r) for r in body]) + '\n'

# 1 and 2 and 3: the sweep
sw = []
for w in (30, 60, 150):
    m = has & (np.abs(t - T0) <= w)
    sw.append([w, int(m.sum()), int((m & (status == 'accepted')).sum()), int((m & in41).sum()), int((m & out41).sum()),
               f'{np.median(off40[m]):.1f}', f'{off40[m].min():.1f}', f'{off40[m].max():.1f}', int((m & (np.abs(off40) <= BAND_KM)).sum()),
               f'{np.median(offh[m]):.1f}', f'{offh[m].min():.1f}', f'{offh[m].max():.1f}', int((m & (np.abs(offh) <= BAND_KM)).sum()),
               f'{F("Mach")[m].min():.3f}', f'{F("Mach")[m].max():.3f}', f'{la7[m].max():.2f}', f'{la7[m].min():.2f}'])
table('SWEEP_BY_WINDOW.csv', ['window_s_either_side_of_001730', 'flights', 'status_accepted', 'inside_2241_band', 'outside_2241_band',
      'km_from_40000ft_arc_at_001929_median', 'min', 'max', 'within_8.5km_of_40000ft_arc',
      'km_from_arc_at_own_height_at_001929_median', 'min_own', 'max_own', 'within_8.5km_of_arc_at_own_height',
      'Mach_min', 'Mach_max', 'arc7_crossing_latitude_north_end', 'arc7_crossing_latitude_south_end'], sw)

P = has & (np.abs(t - T0) <= 150) & (status == 'accepted') & in41
W = has & (np.abs(t - T0) <= 150)
lat_rows = []
for b in range(-38, -29):
    k = (np.floor(la7) == b)
    lat_rows.append([f'{-b - 1} to {-b} S', int((W & k).sum()), int((P & k).sum()),
                     f'{F("Mach")[P & k].min():.3f}' if (P & k).any() else '', f'{F("Mach")[P & k].max():.3f}' if (P & k).any() else ''])
table('BY_LATITUDE_150S.csv', ['arc7_crossing_latitude_band', 'flights_fuel_within_150s', 'of_those_accepted_and_inside_2241_band', 'Mach_min', 'Mach_max'], lat_rows[::-1])

fl = [[i + 1, rows[i]['Mach'], rows[i]['cruise_level_ft'], rows[i]['latitude_1941'], f'{t[i]:.1f}', q41.get(i + 1, ''), rows[i]['latitude_track_meets_reference_arc7'],
       rows[i]['longitude_track_meets_reference_arc7'], f'{kn(gs[i]):.1f}', f'{off40[i]:.2f}', f'{offh[i]:.2f}'] for i in np.where(W)[0]]
table('FUEL_TIMED_FLIGHTS_150S.csv', ['blanket_csv_data_row', 'Mach', 'cruise_level_ft', 'latitude_1941', 'fuel_exhaustion_s_after_midnight', 'timing_2241',
      'arc7_crossing_latitude', 'arc7_crossing_longitude', 'ground_speed_0011_to_fuel_exhaustion_kn', 'km_from_40000ft_arc_at_001929', 'km_from_arc_at_own_height_at_001929'], fl)

# 4: invariants
def km(a, b, c, d): return g.inv(F(b), F(a), F(d), F(c))[2] / 1000
az = g.inv(np.full(N, CEN[0]), np.full(N, CEN[1]), lo0, la0)[1]
angle = ((trk - (az + 180) % 360 + 180) % 360) - 180
Q = [
 ('Speed away from the satellite after 00:11', 'kn', kn(gs) * np.cos(np.radians(angle)), 'pct', 'Timing'),
 ('Distance along track from the 00:11 position to the 7th arc (40,000 ft)', 'km', d40, 'pct', 'Timing'),
 ('Ground speed needed from 00:11 to reach that arc at 00:19:29', 'kn', kn(d40 / (T7 - T11)), 'pct', 'Timing'),
 ('Angle between the 00:11 track and the direction straight away from the satellite', 'deg', angle, 'deg', 'Timing and speed together'),
 ('Fuel burned from 19:41 to 00:11', 'kg', F('fuel_1941_kg') - F('engine_fuel_above_reserve_0011_kg'), 'pct', 'Fuel time'),
 ('Engine fuel above the reserve at 00:11', 'kg', F('engine_fuel_above_reserve_0011_kg'), 'pct', ''),
 ('Ground speed from 00:11 to fuel exhaustion', 'kn', kn(gs), 'pct', ''),
 ('Average ground speed 20:41 to 21:41 (straight line between positions)', 'kn', kn(km('latitude_2041', 'longitude_2041', 'latitude_2141', 'longitude_2141') / 3622), 'pct', ''),
 ('Average ground speed 21:41 to 00:11 (straight line between positions)', 'kn', kn(km('latitude_2141', 'longitude_2141', 'latitude_0011', 'longitude_0011') / 8973), 'pct', ''),
 ('Cruise Mach number', '', F('Mach'), 'pct', ''),
 ('Cruise level', 'ft', F('cruise_level_ft'), 'pct', ''),
 ('True track at 00:11', 'deg', trk, 'deg', ''),
 ('Latitude at 19:41', 'deg', F('latitude_1941'), 'pos', ''),
 ('Latitude at 20:41', 'deg', F('latitude_2041'), 'pos', ''),
 ('Latitude at 21:41', 'deg', F('latitude_2141'), 'pos', ''),
 ('Latitude at 00:11', 'deg', la0, 'pos', ''),
 ('Longitude at 00:11', 'deg', lo0, 'pos', ''),
 ('Latitude where the track meets the 7th arc', 'deg', la7, 'pos', ''),
 ('Longitude where the track meets the 7th arc', 'deg', F('longitude_track_meets_reference_arc7'), 'pos', ''),
]
inv = []
for name, unit, v, kind, why in Q:
    x = v[P]; med = np.median(x); lo, hi = x.min(), x.max()
    if kind == 'pct':
        half = max(hi - med, med - lo) / abs(med) * 100; same = half <= 3.0; spread = f'{half:.1f} per cent either side of the median'
    else:
        half = max(hi - med, med - lo); same = half <= (3.0 if kind == 'deg' else 0.5); spread = f'{half:.1f} degrees either side of the median'
    a = v[np.isfinite(v)]
    d = 3 if unit == '' else 2
    inv.append([name, unit, f'{lo:.{d}f}', f'{med:.{d}f}', f'{hi:.{d}f}', spread, 'same in every flight' if same else 'varies', why,
                f'{np.nanmin(a):.2f}', f'{np.nanmax(a):.2f}'])
table('INVARIANTS.csv', ['quantity', 'unit', 'lowest', 'median', 'highest', 'spread', 'verdict', 'fixed_by', 'lowest_in_all_blanket_rows_with_the_quantity', 'highest_in_all_blanket_rows_with_the_quantity'],
      [[f'"{r[0]}"'] + r[1:5] + [f'"{r[5]}"'] + r[6:] for r in inv])

# 5: exact burn
import collections
def cas(M, p):
    qc = p * ((1 + 0.2 * M * M) ** 3.5 - 1)
    return 661.4786 * np.sqrt(5 * ((qc / 1013.25 + 1) ** (2 / 7) - 1))
routes = collections.defaultdict(list)
for i, x in enumerate(rows):
    routes[(x['latitude_1941'], x['incoming_level_ft'], x['cruise_level_ft'])].append(i)
def exact(T):
    out = []
    for k, idx in routes.items():
        idx = sorted(idx, key=lambda i: float(rows[i]['Mach']))
        for i, j in zip(idx, idx[1:]):
            A, B = rows[i], rows[j]
            if not (np.isfinite(t[i]) and np.isfinite(t[j]) and np.isfinite(la7[i]) and np.isfinite(la7[j])): continue
            if abs(float(B['Mach']) - float(A['Mach'])) > 0.0051 or t[i] == t[j] or (t[i] - T) * (t[j] - T) > 0: continue
            w = (T - t[i]) / (t[j] - t[i]); f = lambda c: float(A[c]) + w * (float(B[c]) - float(A[c]))
            m = f('Mach')
            out.append(dict(lat0=k[0], inc=k[1], lvl=k[2], p=float(A['cruise_pressure_hPa']), M=m, cas=float(cas(m, float(A['cruise_pressure_hPa']))),
                            lat7=f('latitude_track_meets_reference_arc7'), lon7=f('longitude_track_meets_reference_arc7'), fuel=f('fuel_1941_kg'),
                            acc=A['status'] == 'accepted' and B['status'] == 'accepted', q=bool(in41[i] and in41[j]), step=abs(t[j] - t[i]), rows=(i + 1, j + 1)))
            break
    return out
EX = exact(T0)
table('EXACT_BURN_ROUTES.csv', ['latitude_1941', 'level_before_1941_ft', 'cruise_level_ft', 'cruise_pressure_hPa', 'exact_burn_Mach_interpolated', 'calibrated_airspeed_kn',
      'arc7_crossing_latitude_interpolated', 'arc7_crossing_longitude_interpolated', 'fuel_1941_kg', 'both_neighbours_accepted', 'both_neighbours_inside_2241_band',
      'lower_Mach_blanket_row', 'higher_Mach_blanket_row'],
      [[e['lat0'], e['inc'], e['lvl'], f"{e['p']:.1f}", f"{e['M']:.4f}", f"{e['cas']:.1f}", f"{e['lat7']:.3f}", f"{e['lon7']:.3f}", f"{e['fuel']:.0f}", int(e['acc']), int(e['q']), e['rows'][0], e['rows'][1]] for e in EX])
lv_rows = []
for lv in sorted({float(e['lvl']) for e in EX}):
    s_ = [e for e in EX if float(e['lvl']) == lv]
    lv_rows.append([f'{lv:.0f}', len(s_), f"{min(e['M'] for e in s_):.3f}", f"{max(e['M'] for e in s_):.3f}", f"{min(e['cas'] for e in s_):.0f}", f"{max(e['cas'] for e in s_):.0f}",
                    f"{max(e['lat7'] for e in s_):.1f}", f"{min(e['lat7'] for e in s_):.1f}"])
table('EXACT_BURN_BY_LEVEL.csv', ['cruise_level_ft', 'routes', 'exact_burn_Mach_min', 'exact_burn_Mach_max', 'calibrated_airspeed_kn_min', 'calibrated_airspeed_kn_max',
      'arc7_crossing_latitude_north_end', 'arc7_crossing_latitude_south_end'], lv_rows)
cx = np.array([e['cas'] for e in EX]); allcas = cas(F('Mach'), F('cruise_pressure_hPa'))
hrs = (T0 + 86400 - (19 * 3600 + 41 * 60 + 3)) / 3600
exact_summary = dict(routes=len(routes), routes_with_exact_burn=len(EX), both_neighbours_accepted=int(sum(e['acc'] for e in EX)), both_inside_2241_band=int(sum(e['q'] for e in EX)),
    calibrated_airspeed_kn=[round(float(cx.min())), round(float(np.median(cx))), round(float(cx.max()))],
    calibrated_airspeed_all_blanket_rows_kn=[round(float(np.nanmin(allcas))), round(float(np.nanmax(allcas)))],
    Mach=[round(min(e['M'] for e in EX), 3), round(max(e['M'] for e in EX), 3)],
    arc7_latitude=[round(max(e['lat7'] for e in EX), 1), round(min(e['lat7'] for e in EX), 1)],
    seconds_of_fuel_time_per_Mach_step=[round(min(e['step'] for e in EX)), round(float(np.median([e['step'] for e in EX]))), round(max(e['step'] for e in EX))],
    mean_fuel_flow_kg_per_h=[round(min(e['fuel'] for e in EX) / hrs, -1), round(max(e['fuel'] for e in EX) / hrs, -1)],
    median_airspeed_if_target_150s_earlier_kn=round(float(np.median([e['cas'] for e in exact(T0 - 150)]))),
    median_airspeed_if_target_150s_later_kn=round(float(np.median([e['cas'] for e in exact(T0 + 150)]))))
D60 = {(e['lat0'], e['inc'], e['lvl']): e for e in exact(T0 + 60)}
sh = [abs(D60[k]['lat7'] - e['lat7']) for e in EX for k in [(e['lat0'], e['inc'], e['lvl'])] if k in D60]
exact_summary['latitude_shift_deg_per_60s_of_fuel_time'] = [round(min(sh), 2), round(float(np.median(sh)), 2), round(max(sh), 2)]

summary = dict(flights_in_invariant_set=int(P.sum()), flights_fuel_within_150s=int(W.sum()), slant_range_km=round(float(rho), 2),
               arc_shift_at_own_height_km=[round(float(((thh - TH40) * np.pi / 180 * RE).min()), 2), round(float(((thh - TH40) * np.pi / 180 * RE).max()), 2)],
               extra_ground_speed_needed_kn_150s=[round(float(kn(-offh[W] / (T7 - T11)).min()), 1), round(float(np.median(kn(-offh[W] / (T7 - T11)))), 1), round(float(kn(-offh[W] / (T7 - T11)).max()), 1)],
               own_ground_speed_kn_150s=[round(float(kn(gs[W]).min())), round(float(kn(gs[W]).max()))],
               height_at_0011_km_150s=[round(float(h[W].min()), 2), round(float(h[W].max()), 2)])
summary['exact_burn'] = exact_summary
files['SUMMARY.json'] = json.dumps(summary, indent=1) + '\n'

if '--check' in sys.argv:
    bad = [n for n, c in files.items() if not os.path.exists(f'{OUT}/{n}') or open(f'{OUT}/{n}').read() != c]
    print('FAIL: ' + ', '.join(bad) if bad else f'OK: {len(files)} tables reproduce from the published blanket and 22:41 files')
    sys.exit(1 if bad else 0)
for n, c in files.items():
    open(f'{OUT}/{n}', 'w').write(c)
print(open(f'{OUT}/SWEEP_BY_WINDOW.csv').read()); print(open(f'{OUT}/BY_LATITUDE_150S.csv').read()); print(files['SUMMARY.json'])
for r in inv: print(' | '.join(r[:8]))
