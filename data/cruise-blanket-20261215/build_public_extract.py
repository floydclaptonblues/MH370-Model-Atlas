#!/usr/bin/env python3
"""Public extract of the cruise blanket solve of 15 December 2026.

Input (private archive, not in this repository): the table of solutions written by the blanket run on the flight
engine's weather fields. Output (this folder): the solutions with public column names, summary tables and one figure.
The route-family, checks and limits are described on cruise-blanket.html.

Usage: build_public_extract.py <private solutions table (.pkl)> <atlas repository root>
"""
import sys, os, json, math
import numpy as np, pandas as pd
SRC, ROOT = sys.argv[1], sys.argv[2]
OUT = os.path.join(ROOT, "data", "cruise-blanket-20261215"); os.makedirs(OUT, exist_ok=True)
r = pd.read_pickle(SRC)

# where the cruise track, continued on its great circle, meets the reference 7th arc used on the Atlas maps
RING = (0.5327, 64.3347, 44.4701)       # centre latitude, centre longitude, angular radius of the circle fitted to the published 40,000 ft arc
def dest(la, lo, brg, dk):
    p, l, bb, x = np.radians(la), np.radians(lo), np.radians(brg), dk / 6371.0
    p2 = np.arcsin(np.sin(p) * np.cos(x) + np.cos(p) * np.sin(x) * np.cos(bb))
    return np.degrees(p2), np.degrees(l + np.arctan2(np.sin(bb) * np.sin(x) * np.cos(p), np.cos(x) - np.sin(p) * np.sin(p2)))
def ang(la, lo):
    p1, p2, dl = np.radians(la), math.radians(RING[0]), np.radians(RING[1] - lo)
    return np.degrees(np.arccos(np.sin(p1) * np.sin(p2) + np.cos(p1) * np.cos(p2) * np.cos(dl)))
lo_ = np.zeros(len(r)); hi_ = np.full(len(r), 900.0)
for _ in range(45):
    mid = (lo_ + hi_) / 2; la, lo = dest(r.lat0011.values, r.lon0011.values, r.trk0011.values, mid); ins = ang(la, lo) < RING[2]
    lo_ = np.where(ins, mid, lo_); hi_ = np.where(ins, hi_, mid)
r["km_0011_to_arc7"] = (lo_ + hi_) / 2; r["lat_arc7"], r["lon_arc7"] = dest(r.lat0011.values, r.lon0011.values, r.trk0011.values, r.km_0011_to_arc7.values)
r["fuel_event_utc_s_after_midnight"] = np.where(np.isfinite(r.t_event), r.t_event + (19 * 3600 + 41 * 60 + 3) - 86400, np.nan)
r["fuel_event_s_before_001929"] = np.where(np.isfinite(r.t_event), 16706.0 - r.t_event, np.nan)

pub = r.rename(columns={"la0": "latitude_1941", "lo0": "longitude_1941", "b0": "course_before_first_turn_deg", "M": "Mach", "lev0": "incoming_level_ft",
    "lev1": "cruise_level_ft", "p0": "incoming_pressure_hPa", "p1": "cruise_pressure_hPa", "d1": "first_turn_deg", "t3": "second_turn_start_s_after_194103",
    "d2": "second_turn_deg", "lat2041": "latitude_2041", "lon2041": "longitude_2041", "lat2141": "latitude_2141", "lon2141": "longitude_2141",
    "lat0011": "latitude_0011", "lon0011": "longitude_0011", "trk0011": "true_track_0011_deg", "h0011": "height_0011_m", "lat_band": "latitude_half_width_of_43us_band_deg",
    "fuel0": "fuel_1941_kg", "engine_fuel0011": "engine_fuel_above_reserve_0011_kg", "lat_event": "latitude_fuel_event", "lon_event": "longitude_fuel_event",
    "lift_margin_CL": "lift_margin_CL", "level_tested": "cruise_level_run_by_engine", "speed_fitted": "speed_within_engine_runs", "start_upstream": "start_within_published_1941_range_for_speed",
    "turns_tested": "turns_within_engine_search_ranges", "lat_arc7": "latitude_track_meets_reference_arc7", "lon_arc7": "longitude_track_meets_reference_arc7"})
cols = ["latitude_1941", "longitude_1941", "course_before_first_turn_deg", "Mach", "incoming_level_ft", "cruise_level_ft", "incoming_pressure_hPa", "cruise_pressure_hPa",
        "first_turn_deg", "second_turn_start_s_after_194103", "second_turn_deg", "latitude_2041", "longitude_2041", "latitude_2141", "longitude_2141", "latitude_0011", "longitude_0011",
        "true_track_0011_deg", "height_0011_m", "latitude_half_width_of_43us_band_deg", "fuel_1941_kg", "engine_fuel_above_reserve_0011_kg", "fuel_event_utc_s_after_midnight",
        "fuel_event_s_before_001929", "latitude_fuel_event", "longitude_fuel_event", "lift_margin_CL", "status", "cruise_level_run_by_engine", "speed_within_engine_runs",
        "start_within_published_1941_range_for_speed", "turns_within_engine_search_ranges", "latitude_track_meets_reference_arc7", "longitude_track_meets_reference_arc7", "km_0011_to_arc7"]
o = pub[cols].copy()
for c in o.columns:
    if o[c].dtype.kind == "f": o[c] = o[c].round(1 if c.endswith("_kg") or c.endswith("_m") or c.endswith("_s_after_194103") or "fuel_event" in c and "itude" not in c else 4)
o = o.sort_values(["Mach", "cruise_pressure_hPa", "incoming_pressure_hPa", "latitude_1941"]).reset_index(drop=True)
o.to_csv(os.path.join(OUT, "blanket_solutions.csv.gz"), index=False, compression={"method": "gzip", "mtime": 0})

ok = r[r.status.isin(["accepted", "possible"])]; acc = r[r.status == "accepted"]
def rng(q, c): return [round(float(-q[c].max()), 2), round(float(-q[c].min()), 2)]      # degrees south, north end then south end
def block(q): return {"solutions": int(len(q)), "latitude_0011_S": rng(q, "lat0011"), "longitude_0011_E": [round(float(q.lon0011.min()), 2), round(float(q.lon0011.max()), 2)],
                      "latitude_track_meets_reference_arc7_S": rng(q, "lat_arc7")}
def gap(q, c):
    s = np.sort(q[c].values); d = np.diff(s); return round(float(d.max()), 3), round(float(-s[np.argmax(d)]), 2)
summ = {"cases_on_the_grid": 21953, "timing_solutions": int(len(r)), "status": {k: int(v) for k, v in r.status.value_counts().items()},
        "accepted": {"whole_grid": block(acc), "starts_within_published_1941_range_for_speed": block(acc[acc.start_upstream])},
        "accepted_or_possible": {"whole_grid": block(ok), "starts_within_published_1941_range_for_speed": block(ok[ok.start_upstream])}}
u = ok[ok.start_upstream]
summ["largest_gap_between_neighbouring_solutions_deg"] = {"latitude_0011": gap(u, "lat0011")[0], "at_S": gap(u, "lat0011")[1], "latitude_on_reference_arc7": gap(u, "lat_arc7")[0]}
# sensitivities, accepted or possible, engine-run levels
q = ok[ok.level_tested & ok.speed_fitted]
A = np.column_stack([np.ones(len(q)), q.la0, q.M, q.p1 / 100.0]); co = np.linalg.lstsq(A, q.lat0011.values, rcond=None)[0]
summ["sensitivity_of_latitude_0011"] = {"deg_per_deg_of_start_latitude_on_1941_arc": round(float(co[1]), 2), "deg_south_per_0.01_Mach": round(float(-co[2] / 100), 2)}
summ["latitude_half_width_of_43us_band_deg"] = {"median": round(float(ok.lat_band.median()), 3), "p95": round(float(ok.lat_band.quantile(0.95)), 3)}
summ["turns"] = {"first_turn_deg": [round(float(r.d1.min()), 1), round(float(r.d1.max()), 1)], "second_turn_deg": [round(float(r.d2.min()), 1), round(float(r.d2.max()), 1)],
                 "second_turn_start_utc": ["%02d:%02d" % divmod(int((r.t3.min() + 70863) // 60), 60), "%02d:%02d" % divmod(int((r.t3.max() + 70863) // 60), 60)],
                 "accepted_or_possible_first_turn_deg": [round(float(ok.d1.min()), 1), round(float(ok.d1.max()), 1)], "accepted_or_possible_second_turn_deg": [round(float(ok.d2.min()), 1), round(float(ok.d2.max()), 1)]}
e = u[np.isfinite(u.t_event) & (u.t_event < 16706)]
summ["fuel_event_before_001929_among_published_range_starts"] = {"solutions": int(len(e)), "of": int(len(u)), "seconds_before_001929": [round(float((16706 - e.t_event).min())), round(float((16706 - e.t_event).max()))]}
hq = u.copy(); k = np.polyfit(-hq.lat0011, hq.h0011 / 1000.0, 1); summ["height_0011_km"] = {"min": round(float(u.h0011.min() / 1000), 2), "max": round(float(u.h0011.max() / 1000), 2), "km_per_deg_south": round(float(k[0]), 2)}
# by speed, starts within the published range
rows = []
for M, g in u.groupby(u.M.round(3)):
    a = g[g.status == "accepted"]
    rows.append(dict(Mach=M, accepted=int(len(a)), possible=int((g.status == "possible").sum()), latitude_0011_north_S=round(float(-g.lat0011.max()), 2), latitude_0011_south_S=round(float(-g.lat0011.min()), 2),
        longitude_0011_west_E=round(float(g.lon0011.min()), 2), longitude_0011_east_E=round(float(g.lon0011.max()), 2), cruise_level_low_ft=int(g.lev1.min()), cruise_level_high_ft=int(g.lev1.max()),
        arc7_north_S=round(float(-g.lat_arc7.max()), 2), arc7_south_S=round(float(-g.lat_arc7.min()), 2), speed_within_engine_runs=bool(g.speed_fitted.iloc[0])))
by = pd.DataFrame(rows); by.to_csv(os.path.join(OUT, "by_speed.csv"), index=False)
# the 293 catalogue flights against the band at their speed
cat = json.load(open(os.path.join(ROOT, "data", "cruise-production-108", "catalogue.json")))["flights"]
inside = 0; worst = 0.0; C = []
for f in cat:
    g = ok[np.abs(ok.M - f["mach"]) < 0.0026]; la = f["position0011"]["latitude"]; lo, hi = g.lat0011.min(), g.lat0011.max(); C.append((f["mach"], la, f["position0011"]["longitude"]))
    if lo - 1e-9 <= la <= hi + 1e-9: inside += 1
    else: worst = max(worst, min(abs(la - lo), abs(la - hi)))
summ["catalogue_flights_inside_the_band_at_their_speed"] = {"inside": inside, "of": len(cat), "largest_excess_deg": round(worst, 3)}
json.dump(summ, open(os.path.join(OUT, "SUMMARY.json"), "w"), indent=1)
print(json.dumps(summ, indent=1)); print(by.to_string(index=False))

# ---------------------------------------------------------------- figure
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
arc = np.array(json.load(open(os.path.join(ROOT, "data", "arc7.json")))["lonlat"]); C = np.array(C)
fig, ax = plt.subplots(1, 2, figsize=(13.6, 6.6), dpi=170, gridspec_kw={"width_ratios": [1.02, 1]}); INK = "#1f2933"; MUT = "#52606d"
a = ax[0]
def band(q, col, lab):
    g = q.groupby(q.M.round(3)).lat0011.agg(["min", "max"]); a.fill_between(g.index, -g["max"], -g["min"], color=col, lw=0, label=lab)
band(ok, "#dbe7f6", "Every start on the grid (2.5°S to 1.5°N on the 19:41 arc)"); band(u, "#9dbfe8", "Starts inside the published 19:41 arrival range for the speed")
a.scatter(C[:, 0], -C[:, 1], s=26, facecolor="white", edgecolor=INK, lw=1.1, zorder=5, label="Flights computed by the flight engine (catalogue, %d)" % len(C))
for x0, x1 in ((0.655, 0.67), (0.78, 0.805)): a.axvspan(x0, x1, color="#eceff1", zorder=0)
a.text(0.6625, 37.25, "outside the\nengine's runs", ha="center", va="bottom", fontsize=8, color=MUT); a.text(0.7925, 28.3, "outside the\nengine's runs", ha="center", va="top", fontsize=8, color=MUT)
a.set_xlim(0.655, 0.805); a.set_ylim(37.6, 27.8); a.set_xlabel("Cruise Mach number, held from 19:41 UTC", color=MUT); a.set_ylabel("Latitude at 00:11 UTC (°S)", color=MUT)
a.set_title("Where each speed puts the model aircraft at 00:11", loc="left", fontsize=12, color=INK); a.grid(color="#d9dee3", lw=0.7); a.set_axisbelow(True)
a.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), frameon=False, fontsize=9, ncol=1)
b = ax[1]; b.set_facecolor("#f3f6f9")
b.plot(arc[:, 0], arc[:, 1], color=INK, lw=1.6, zorder=2); 
sc = b.scatter(u.lon0011, u.lat0011, c=u.M, s=5, cmap="Blues", vmin=0.62, vmax=0.80, zorder=3, lw=0)
b.scatter(C[:, 2], C[:, 1], s=22, facecolor="white", edgecolor=INK, lw=1.0, zorder=5)
b.set_xlim(88, 99.5); b.set_ylim(-38.6, -27.6); b.set_xlabel("Longitude (°E)", color=MUT); b.set_ylabel("Latitude (°)", color=MUT)
b.set_title("Positions at 00:11, still airborne, beside the published 7th arc", loc="left", fontsize=12, color=INK); b.grid(color="white", lw=0.9); b.set_axisbelow(True)
i = np.argmin(np.abs(arc[:, 1] + 33.0) + 100 * (arc[:, 0] < 80)); b.annotate("published 7th arc\n(40,000 ft)", (arc[i, 0], arc[i, 1]), xytext=(14, -10), textcoords="offset points", fontsize=9, color=INK)
b.text(0.03, 0.04, "Coloured dots: blanket solve, starts inside the published range\nOpen circles: flights computed by the flight engine", transform=b.transAxes, fontsize=9, color=INK, va="bottom",
       bbox=dict(boxstyle="round,pad=0.4", fc="white", ec="#c5ced6"))
cb = fig.colorbar(sc, ax=b, fraction=0.045, pad=0.03); cb.set_label("Cruise Mach number", color=MUT); cb.outline.set_visible(False)
for x in ax:
    for s in x.spines.values(): s.set_color("#c5ced6")
    x.tick_params(colors=MUT)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "blanket_overview.png"), facecolor="white"); print("figure written")
