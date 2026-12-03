"""Builds the claim tables from RECOVERY_GLIDE_002 exported rows only. No model is rerun.
Estimate rule (unmodelled, stated before computing): each computed glide endpoint is moved back
along the great circle toward that descent's own 00:19:29 position to 75% of its distance, standing
in for the windmilling-engine drag the model omits. Arc offset = signed distance to the surface
00:19:29 ring polyline (arc7_surface_ring.csv); + = outside (away from the satellite)."""
import csv, math, sys, statistics
SRC = sys.argv[1]; OUT = sys.argv[2]
R = 6371.0088
def to_v(la, lo):
    la, lo = math.radians(la), math.radians(lo); return (math.cos(la)*math.cos(lo), math.cos(la)*math.sin(lo), math.sin(la))
def to_ll(v):
    return math.degrees(math.asin(v[2])), math.degrees(math.atan2(v[1], v[0]))
def gc_km(a, b, c, d):
    p1, p2 = math.radians(a), math.radians(c); dp, dl = p2-p1, math.radians(d-b)
    return 2*R*math.asin(math.sqrt(math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2))
def slerp(a, b, f):
    va, vb = to_v(*a), to_v(*b); om = math.acos(max(-1, min(1, sum(x*y for x, y in zip(va, vb)))))
    s = math.sin(om); w1, w2 = math.sin((1-f)*om)/s, math.sin(f*om)/s
    return to_ll(tuple(w1*x + w2*y for x, y in zip(va, vb)))
ring = [(float(r['latitude_deg']), float(r['longitude_deg'])) for r in csv.DictReader(open(f'{SRC}/arc7_surface_ring.csv'))]
SUB = (0.0, 64.5)   # nominal satellite sub-point, for the side test
def arc_offset(la, lo):
    best = min(range(len(ring)-1), key=lambda i: min(gc_km(la, lo, *ring[i]), gc_km(la, lo, *ring[i+1])))
    # local flat projection around the point
    k = 111.32; c = math.cos(math.radians(la))
    P = (0, 0); A = ((ring[best][1]-lo)*k*c, (ring[best][0]-la)*k); B = ((ring[best+1][1]-lo)*k*c, (ring[best+1][0]-la)*k)
    dx, dy = B[0]-A[0], B[1]-A[1]; t = max(0, min(1, ((P[0]-A[0])*dx + (P[1]-A[1])*dy)/(dx*dx+dy*dy)))
    d = math.hypot(A[0]+t*dx, A[1]+t*dy)
    foot = (la + (A[1]+t*dy)/k, lo + (A[0]+t*dx)/(k*c))
    return d if gc_km(la, lo, *SUB) > gc_km(*foot, *SUB) else -d
pos29 = {(r['flight_id'], r['label']): (float(r['lat_001929']), float(r['lon_001929'])) for r in csv.DictReader(open(f'{SRC}/uncontrolled_arc_offsets.csv'))}
rows = [r for r in csv.DictReader(open(f'{SRC}/recovery_runs.csv')) if r['run'] == 'A' and r['status'] == 'GLIDE_SURFACE_CONTACT' and r['law'] == 'E-']
out = []
for r in sorted(rows, key=lambda r: (r['flight_id'], r['label'])):
    s = pos29[(r['flight_id'], r['label'])]; e = (float(r['contact_lat']), float(r['contact_lon']))
    est = slerp(s, e, 0.75)
    out.append(dict(flight_id=r['flight_id'], configuration=r['label'], law=r['law'], drag_increment=r['delta_cd'], bank_deg=r['bank_deg'],
                    recovery_start_after_001937_s=r['delay_s'], record_id=r['record_id'],
                    lat_001929=s[0], lon_001929=s[1], computed_contact_lat=e[0], computed_contact_lon=e[1], computed_contact_UTC=r['contact_UTC'],
                    computed_distance_from_001929_km=float(r['distance_from_001929_km']), computed_arc_offset_km_model=float(r['arc_offset_km']),
                    computed_arc_offset_km_ring=arc_offset(*e), final_track_deg=float(r['final_track_deg']),
                    estimate_lat=est[0], estimate_lon=est[1], estimate_distance_from_001929_km=gc_km(*s, *est), estimate_arc_offset_km_ring=arc_offset(*est)))
with open(f'{OUT}/glide_endpoints_E-minus_35.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
m = lambda k: statistics.mean(o[k] for o in out); rg = lambda k: (min(o[k] for o in out), max(o[k] for o in out))
print('n', len(out), 'recovery starts', sorted({o['recovery_start_after_001937_s'] for o in out}))
print('computed: lat %.3f–%.3f lon %.3f–%.3f centre %.3f, %.3f' % (*rg('computed_contact_lat'), *rg('computed_contact_lon'), m('computed_contact_lat'), m('computed_contact_lon')))
print('computed arc offset model %.1f–%.1f  ring-polyline %.1f–%.1f  (max |diff| %.2f km)' % (*rg('computed_arc_offset_km_model'), *rg('computed_arc_offset_km_ring'), max(abs(o['computed_arc_offset_km_model']-o['computed_arc_offset_km_ring']) for o in out)))
print('estimate: lat %.3f–%.3f lon %.3f–%.3f centre %.3f, %.3f  arc offset %.1f–%.1f km  dist %.0f–%.0f km' % (*rg('estimate_lat'), *rg('estimate_lon'), m('estimate_lat'), m('estimate_lon'), *rg('estimate_arc_offset_km_ring'), *rg('estimate_distance_from_001929_km')))
