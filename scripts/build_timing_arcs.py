#!/usr/bin/env python3
"""Timing arcs of the ten handshakes, computed the way the flight engine tests a position.

Reads only files in this repository:
  data/events_canon.json   canonical timing value of each handshake
  data/satstate.json       published satellite position and velocity (Inmarsat Table 4)
  data/arc7.json           published reference 7th arc (for comparison only)

Writes:
  data/rings.json                      the ten rings drawn on the Reference map and Canonical data pages
  data/timing-arcs/MH370_timing_arcs.csv          coordinates of every line
  data/timing-arcs/MH370_timing_arcs_line_index.csv
  data/timing-arcs/MH370_timing_arcs.kml
  data/timing-arcs/README.txt

Convention (Ashton et al., "The Search for MH370", J. Navigation 2014, section 3.2):
  aircraft-satellite two-way time = timing value - bias - 2 * (satellite to Perth) / c
with bias -495,679 microseconds, the satellite's position interpolated to the second of the
transmission, the WGS84 ellipsoid, and a stated aircraft altitude. A line is the set of points where
the predicted and logged times agree. Nothing is fitted.

Usage: python3 scripts/build_timing_arcs.py        (run from the repository root)
"""
import json, os, datetime as dt
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data"); OUT = os.path.join(D, "timing-arcs"); os.makedirs(OUT, exist_ok=True)
A_E = 6378137.0; F_E = 1 / 298.257223563; E2 = F_E * (2 - F_E); C_L = 299792458.0; R_MEAN = 6371008.8
BIAS = -495679.0                                        # microseconds, Ashton et al. section 3.2
PERTH = np.array([-2368.8e3, 4881.1e3, -3342.0e3])      # Perth ground station, Earth-centred Earth-fixed, m
NOM_ALT = 35788122.0                                    # nominal satellite height above the equator, m (DSTG, ch. 5)
T_NOM_DSTG = 499962.0                                   # nominal round-trip delay, microseconds (DSTG, ch. 5)
FT = 0.3048
ALTS = [(0.0, 0, "sea level"), (10000.0, 32808, "10,000 m"), (12192.0, 40000, "40,000 ft")]
BRG = np.arange(0.0, 360.25, 0.5)

def unit(la, lo):
    la, lo = np.radians(la), np.radians(lo)
    return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)

def ecef(la, lo, h):
    p, l = np.radians(la), np.radians(lo); n = A_E / np.sqrt(1 - E2 * np.sin(p) ** 2)
    return np.stack([(n + h) * np.cos(p) * np.cos(l), (n + h) * np.cos(p) * np.sin(l), (n * (1 - E2) + h) * np.sin(p)], -1)

def dest(la, lo, b, th):
    p, l, bb, a = np.radians(la), np.radians(lo), np.radians(b), np.radians(th)
    p2 = np.arcsin(np.sin(p) * np.cos(a) + np.cos(p) * np.sin(a) * np.cos(bb))
    return np.degrees(p2), np.degrees(l + np.arctan2(np.sin(bb) * np.sin(a) * np.cos(p), np.cos(a) - np.sin(p) * np.sin(p2)))

_sat = json.load(open(os.path.join(D, "satstate.json"))); _T0 = dt.datetime(2014, 3, 7)
_ts = np.array([(dt.datetime.strptime(s["t"], "%Y-%m-%d %H:%M") - _T0).total_seconds() for s in _sat])
_X = np.array([[s["x"], s["y"], s["z"]] for s in _sat]) * 1000.0
_V = np.array([[s["vx"], s["vy"], s["vz"]] for s in _sat]) * 1000.0

def satpos(t):
    """Cubic Hermite interpolation of the tabulated positions, using the tabulated velocities."""
    i = int(np.clip(np.searchsorted(_ts, t) - 1, 0, len(_ts) - 2)); h = _ts[i + 1] - _ts[i]; u = (t - _ts[i]) / h
    return ((2 * u**3 - 3 * u**2 + 1) * _X[i] + (u**3 - 2 * u**2 + u) * h * _V[i]
            + (-2 * u**3 + 3 * u**2) * _X[i + 1] + (u**3 - u**2) * h * _V[i + 1])

NOMSAT = (A_E + NOM_ALT) * unit(0.0, 64.5)

def seconds(stamp):
    return (dt.datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ") - _T0).total_seconds()

def measured(t, value, dus=0.0):
    """Two-way aircraft-satellite time implied by the logged value, microseconds."""
    return value + dus - BIAS - 2e6 * np.linalg.norm(satpos(t) - PERTH) / C_L

def line(t, value, h, dus=0.0, sat="table", earth="wgs84"):
    """Latitude, longitude and angular radius at every bearing from the point under the satellite."""
    m = measured(t, value, dus); s = satpos(t) if sat == "table" else NOMSAT; r = np.linalg.norm(s)
    sla = np.degrees(np.arcsin(s[2] / r)); slo = np.degrees(np.arctan2(s[1], s[0]))
    def two(th):
        la, lo = dest(sla, slo, BRG, th)
        p = ecef(la, lo, np.full(len(BRG), h)) if earth == "wgs84" else (R_MEAN + h) * unit(la, lo)
        return 2e6 * np.linalg.norm(p - s, axis=-1) / C_L
    lo_ = np.full(len(BRG), 1.0); hi_ = np.full(len(BRG), 85.0)
    for _ in range(60):
        mid = (lo_ + hi_) / 2; f = two(mid) - m; lo_ = np.where(f < 0, mid, lo_); hi_ = np.where(f < 0, hi_, mid)
    th = (lo_ + hi_) / 2; la, lo = dest(sla, slo, BRG, th)
    assert np.abs(two(th) - m).max() < 1e-6
    return la, lo, th, sla, slo

def angdist(la1, lo1, la2, lo2):
    return np.degrees(np.arccos(np.clip(np.sum(unit(la1, lo1) * unit(la2, lo2), -1), -1, 1)))

def bearing(la1, lo1, la2, lo2):
    p1, p2, dl = np.radians(la1), np.radians(la2), np.radians(np.asarray(lo2) - lo1)
    return np.degrees(np.arctan2(np.sin(dl) * np.cos(p2), np.cos(p1) * np.sin(p2) - np.sin(p1) * np.cos(p2) * np.cos(dl))) % 360

def miss_km(la, lo, th, sla, slo):
    """Signed distance of points from a line given by its radii th(bearing); positive = farther from the satellite."""
    b = bearing(sla, slo, la, lo); return (angdist(sla, slo, la, lo) - np.interp(b, BRG, th)) * np.pi / 180 * R_MEAN / 1000

# ---------------------------------------------------------------- transmissions
ev = json.load(open(os.path.join(D, "events_canon.json")))
TX = sorted([(seconds(r["timestamp_utc"]), r["timestamp_utc"], float(r["canonical_bto_us"]), r["channel"])
             for r in ev if r["included_for_bto"] == "True" and r["canonical_bto_us"]])
assert len(TX) == 10
ARCNO = {"18:25:27": 1, "19:41:03": 2, "20:41:05": 3, "21:41:27": 4, "22:41:22": 5, "00:11:00": 6, "00:19:29": 7}
def hms(stamp): return stamp[11:19]
def lid_prefix(stamp, k):
    n = ARCNO.get(hms(stamp)); return ("A%d" % n if n else "P%d" % (k + 1)) + "_" + hms(stamp).replace(":", "")

rows = []; index = []
def add(lid, arc, time, method, alt_ft, variant, la, lo, brg=None):
    index.append(dict(line_id=lid, arc=arc, time_utc=time, method=method, aircraft_altitude_ft=alt_ft, variant=variant, points=len(la)))
    for i in range(len(la)):
        rows.append((lid, arc, time, alt_ft, i, ("%.1f" % brg[i]) if brg is not None else "", "%.5f" % la[i], "%.5f" % lo[i]))

M_ENG = "Flight-engine geometry (Inmarsat's published convention): WGS84 ellipsoid, satellite position from the published state table"
rings = []; store = {}
for k, (t, stamp, value, chan) in enumerate(TX):
    for h, ft, nm in ALTS:
        la, lo, th, sla, slo = line(t, value, h); store[(hms(stamp), ft)] = (la, lo, th, sla, slo)
        add("%s_%dft" % (lid_prefix(stamp, k), ft), ARCNO.get(hms(stamp), ""), hms(stamp), M_ENG, ft, "timing value as logged, after channel correction", la, lo, BRG)
    la, lo, th, sla, slo = store[(hms(stamp), 40000)]
    rings.append({"t": stamp, "hm": hms(stamp)[:5], "day": "7 Mar" if stamp[8:10] == "07" else "8 Mar", "bto": value,
                  "theta": round(float(th.mean()), 4), "clat": round(float(sla), 4), "clon": round(float(slo), 4),
                  "th": [round(float(x), 4) for x in th]})

t7, s7, v7 = [(t, s, v) for t, s, v, _ in TX if hms(s) == "00:19:29"][0]
for dus in (20.0, 40.0):
    la, lo, th, sla, slo = line(t7, v7, 12192.0, dus=dus); store[("plus%d" % int(dus), 40000)] = (la, lo, th, sla, slo)
    add("B7_001929_40000ft_plus%dus" % dus, 7, "00:19:29", M_ENG, 40000, "timing value lengthened by %d microseconds" % dus, la, lo, BRG)
la, lo, th, sla, slo = line(t7, v7, 12192.0, sat="nominal")
add("C7_001929_40000ft_nominal_satellite", 7, "00:19:29", "Comparison only, not the engine: satellite drawn at its nominal position (0 N, 64.5 E, 35,788.122 km above the equator)", 40000, "timing value as logged", la, lo, BRG)
la, lo, th, sla, slo = line(t7, v7, 12192.0, earth="sphere")
add("C7_001929_40000ft_spherical_earth", 7, "00:19:29", "Comparison only, not the engine: spherical Earth of radius 6371.0 km", 40000, "timing value as logged", la, lo, BRG)
arc7 = json.load(open(os.path.join(D, "arc7.json"))); pub = np.array(arc7["lonlat"])
add("E7_published_reference_arc", 7, "00:19", "Published reference 7th arc as held by the Atlas (data/arc7.json; captioned as 40,000 ft above sea level)", 40000, "as published", pub[:, 1], pub[:, 0])

# ---------------------------------------------------------------- checks
la7, lo7, th7, sla7, slo7 = store[("00:19:29", 40000)]
d = miss_km(pub[:, 1], pub[:, 0], th7, sla7, slo7)
la20, lo20, th20, _, _ = store[("plus20", 40000)]; d20 = miss_km(pub[:, 1], pub[:, 0], th20, sla7, slo7)
la0, lo0, th0, _, _ = store[("00:19:29", 0)]
tnom = 2e6 / C_L * (NOM_ALT + np.linalg.norm(NOMSAT - PERTH))
# sensitivity near 35 S on the 7th arc and near 6.6 N on the first
def shift_km(key_a, key_b):
    a, b = store[key_a], store[key_b]; return float(np.mean((a[2] - b[2])) * np.pi / 180 * R_MEAN / 1000)
la1, lo1, th1, sla1, slo1 = store[("16:42:32", 0)]
KLIA = (2.7456, 101.7099)
checks = {
    "published_arc_minus_engine_line_40000ft_km": {"mean": round(float(d.mean()), 2), "sd": round(float(d.std()), 2), "min": round(float(d.min()), 2), "max": round(float(d.max()), 2),
        "note": "positive: the published reference arc lies farther from the satellite than the line computed here"},
    "published_arc_minus_line_with_20us_added_km": {"mean": round(float(d20.mean()), 2), "max_abs": round(float(np.abs(d20).max()), 2)},
    "sea_level_to_40000ft_shift_km": {"arc1_18:25:27": round(shift_km(("18:25:27", 40000), ("18:25:27", 0)), 1), "arc7_00:19:29": round(shift_km(("00:19:29", 40000), ("00:19:29", 0)), 1),
        "note": "mean over the whole ring"},
    "nominal_delay_from_perth_vector_us": round(float(tnom), 1), "nominal_delay_dstg_us": T_NOM_DSTG,
    "dstg_nominal_delay_minus_channel_term_us": 499962 - 4283, "dstg_note": "equal in magnitude to the bias used here; the signs in the book's printed equation do not establish that the two calibrations are the same",
    "ring_16:42:32_sea_level_distance_from_kuala_lumpur_airport_km": round(float(miss_km(np.array([KLIA[0]]), np.array([KLIA[1]]), th1, sla1, slo1)[0]), 1),
}
# the rings previously published here (circles on a sphere, bias calibrated on the published 7th arc), for the record
old = None
try:
    prev = json.load(open(os.path.join(D, "rings.json")))
    if "th" not in prev["rings"][0]:
        old = {}
        for g in prev["rings"]:
            ola, olo = dest(g["clat"], g["clon"], BRG, g["theta"]); k = (g["t"][11:19], 40000)
            dd = miss_km(ola, olo, store[k][2], store[k][3], store[k][4]); old[g["t"][11:19]] = [round(float(dd.mean()), 1), round(float(dd.min()), 1), round(float(dd.max()), 1)]
        json.dump({"what": "previous rings (circle on a sphere about the point under the satellite, 40,000 ft, bias -495,858.41 us) minus the lines computed here at 40,000 ft, km: mean, min, max over the ring",
                   "rings": old}, open(os.path.join(OUT, "previous_rings_offset.json"), "w"), indent=1)
except FileNotFoundError:
    pass

json.dump({"method": "Flight-engine geometry, which is Inmarsat's published convention: two-way aircraft-satellite time = timing value - bias - 2 x (satellite to Perth)/c; "
                     "satellite position interpolated to the second of each transmission from the published state table; WGS84 ellipsoid. Nothing is fitted.",
           "bias_us": BIAS, "aircraft_alt_ft": 40000, "earth": "WGS84",
           "station": {"ecef_km": [-2368.8, 4881.1, -3342.0], "status": "Perth ground station; with the nominal satellite position it reproduces the DSTG nominal delay of 499,962 microseconds"},
           "geometry": "each ring: centre (clat, clon) is the point under the satellite (geocentric latitude); th is the angular radius in degrees at bearings 0 to 360 in steps of 0.5; theta is the mean of th",
           "checks": checks, "rings": rings}, open(os.path.join(D, "rings.json"), "w"), separators=(",", ":"))

# ---------------------------------------------------------------- coordinate files
with open(os.path.join(OUT, "MH370_timing_arcs.csv"), "w") as f:
    f.write("line_id,arc,time_utc,aircraft_altitude_ft,point,bearing_from_point_under_satellite_deg,latitude_deg,longitude_deg\n")
    for r in rows: f.write(",".join(str(x) for x in r) + "\n")
with open(os.path.join(OUT, "MH370_timing_arcs_line_index.csv"), "w") as f:
    f.write("line_id,arc,time_utc,method,aircraft_altitude_ft,variant,points\n")
    for r in index: f.write('%s,%s,%s,"%s",%s,"%s",%d\n' % (r["line_id"], r["arc"], r["time_utc"], r["method"], r["aircraft_altitude_ft"], r["variant"], r["points"]))
COL = {0: "ff00a5ff", 32808: "ffffaa00", 40000: "ff00d7ff"}
def folder(name, ids):
    s = ["<Folder><name>%s</name>" % name]
    for r in index:
        if r["line_id"] not in ids: continue
        pts = [x for x in rows if x[0] == r["line_id"]]; col = COL.get(r["aircraft_altitude_ft"], "ffffffff") if r["line_id"][0] in "AP" else {"B": "ff7f7fff", "C": "ffff7fff", "E": "ff0000ff"}[r["line_id"][0]]
        s.append("<Placemark><name>%s</name><description>%s. %s. Aircraft altitude %s ft.</description><Style><LineStyle><color>%s</color><width>2</width></LineStyle></Style>"
                 "<LineString><tessellate>1</tessellate><coordinates>%s</coordinates></LineString></Placemark>"
                 % (r["line_id"], r["method"].replace("&", "and"), r["variant"], format(r["aircraft_altitude_ft"], ","), col, " ".join("%s,%s,0" % (p[7], p[6]) for p in pts)))
    s.append("</Folder>"); return s
ids = [r["line_id"] for r in index]
k = ['<?xml version="1.0" encoding="UTF-8"?>', '<kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>MH370 timing arcs (Model Atlas)</name>',
     "<description>Lines of constant satellite timing for each handshake. Not flight paths and not impact locations. See README.txt.</description>"]
k += folder("A. Arcs 1 to 7, flight-engine geometry", [i for i in ids if i[0] == "A"])
k += folder("P. Three handshakes before the diversion", [i for i in ids if i[0] == "P"])
k += folder("B. 7th arc with longer timing", [i for i in ids if i[0] == "B"])
k += folder("C. 7th arc, simplified conventions (comparison only)", [i for i in ids if i[0] == "C"])
k += folder("E. Published reference 7th arc", [i for i in ids if i[0] == "E"])
k.append("</Document></kml>"); open(os.path.join(OUT, "MH370_timing_arcs.kml"), "w").write("\n".join(k) + "\n")

c = checks
open(os.path.join(OUT, "README.txt"), "w").write("""MH370 timing arcs
MH370 Model Atlas

FILES
  MH370_timing_arcs.csv              coordinates, one row per point
  MH370_timing_arcs_line_index.csv   what each line_id is
  MH370_timing_arcs.kml              the same lines for Google Earth, in five folders
  Built by scripts/build_timing_arcs.py in the Atlas repository, from files in that repository only.

WHAT A LINE IS
  A handshake's timing value gives the distance between the aircraft and the satellite. A line is
  the set of points consistent with that distance for a stated aircraft altitude. It is not a
  flight path and not an impact location. Each line is a closed ring around the point under the
  satellite, sampled every half degree of bearing (721 points).

HOW THE LINES ARE COMPUTED
  Inmarsat's published relation (Ashton et al., "The Search for MH370", Journal of Navigation, 2014):
      aircraft-satellite two-way time = timing value - bias - 2 x (satellite to Perth) / c
  with bias -495,679 microseconds; the satellite's position interpolated to the second of the
  transmission from the published state table (Table 4), using its tabulated velocities; the Perth
  ground station at (-2368.8, 4881.1, -3342.0) km, Earth-centred Earth-fixed; and the WGS84
  ellipsoid, with altitude measured above it. A line is where the predicted and logged times
  agree. Nothing is fitted. This is the calculation the Atlas flight engine applies to each
  modelled aircraft position; the engine accepts a position within 43 microseconds.

THE SETS
  A  Arcs 1 to 7 (18:25:27, 19:41:03, 20:41:05, 21:41:27, 22:41:22, 00:11:00, 00:19:29), each at
     sea level, 10,000 m and 40,000 ft. The 22:41 line is drawn from the published value; that
     measurement is withheld from the fitting of flights in this project and used only as a check.
  P  The three handshakes before the diversion (16:42:32, 16:55:53, 17:07:19), same altitudes.
  B  The 7th arc at 40,000 ft with the timing lengthened by 20 and by 40 microseconds.
  C  The 7th arc at 40,000 ft under two simplifications, for comparison only: the satellite drawn
     at its nominal position, and a spherical Earth. The engine uses neither.
  E  The published reference 7th arc held by the Atlas, captioned as 40,000 ft.

CHECKS
  Published reference arc against the line computed here at 40,000 ft: %.1f km farther from the
    satellite on average (%.1f to %.1f km along its 200 points). Adding 20 microseconds to the
    timing brings the computed line onto it (within %.2f km).
  Altitude: sea level to 40,000 ft moves the first arc by %.1f km and the 7th arc by %.1f km.
  Perth vector: with the nominal satellite position stated in the DSTG book it gives a nominal
    round-trip delay of %.1f microseconds; the book states 499,962.
  The DSTG book's nominal delay and channel term (499,962 and 4,283) differ by 495,679 microseconds,
    the magnitude of Inmarsat's bias. The signs in the book's printed equation do not establish
    that the two calibrations are the same. The lines here use Inmarsat's bias directly.
  The 16:42:32 line at sea level passes %.1f km from Kuala Lumpur International Airport, where
    the aircraft had just taken off. A consistency check, not a calibration.

LIMITS
  Timing only. The lines say nothing about frequency (Doppler), speed, fuel or where along a
  line the aircraft was. The log-on requests at 18:25:27 and 00:19:29 include Inmarsat's fixed
  4,600 microsecond correction. Transmissions at 18:25:34 and 00:19:37 are not drawn.

SOURCES
  Ashton, Shuster Bruce, Colledge and Dickinson, "The Search for MH370", Journal of Navigation, 2014.
  Davey, Gordon, Holland, Rutten and Williams, "Bayesian Methods in the Search for MH370", Springer, 2016.
""" % (c["published_arc_minus_engine_line_40000ft_km"]["mean"], c["published_arc_minus_engine_line_40000ft_km"]["min"], c["published_arc_minus_engine_line_40000ft_km"]["max"],
       c["published_arc_minus_line_with_20us_added_km"]["max_abs"], c["sea_level_to_40000ft_shift_km"]["arc1_18:25:27"], c["sea_level_to_40000ft_shift_km"]["arc7_00:19:29"],
       c["nominal_delay_from_perth_vector_us"], abs(c["ring_16:42:32_sea_level_distance_from_kuala_lumpur_airport_km"])))

print("lines", len(index), "points", len(rows))
for kk, vv in checks.items(): print(" ", kk, vv)
if old: print("  previous rings minus new lines at 40,000 ft, km (mean, min, max):", old)
