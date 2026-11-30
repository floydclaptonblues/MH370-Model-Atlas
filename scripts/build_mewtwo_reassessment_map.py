#!/usr/bin/env python3
"""Plot the revised assessment from frozen saved records, without simulations.

GA geometry is a partial simplified display subset. Ocean Infinity footprints
are not inferred from ship tracks or a band. Source IDs, URLs and hashes are in
data/mewtwo-reassessment-20261130. SVG text remains searchable.

    python3 scripts/build_mewtwo_reassessment_map.py --png /tmp/map-qa.png

Dependencies: Python 3, numpy and matplotlib.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, PathPatch
from matplotlib.path import Path as PlotPath
from matplotlib.ticker import FuncFormatter, MultipleLocator

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/mewtwo-reassessment-20261130"
R_KM = 6371.0088
CHOSEN = (96.0, -33.46)
WITHDRAWN = (93.3, -34.8)
PURPLE, AMBER, TEAL = "#6B3D8D", "#B77811", "#176A77"
INK, GRAY = "#172D38", "#747E84"
COVER, COVER_EDGE = "#CADAE1", "#9AB3BE"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sphere_point(lon, lat, bearing, distance):
    p, l, b = map(math.radians, (lat, lon, bearing))
    d = distance / R_KM
    p2 = math.asin(math.sin(p)*math.cos(d) + math.cos(p)*math.sin(d)*math.cos(b))
    l2 = l + math.atan2(math.sin(b)*math.sin(d)*math.cos(p), math.cos(d)-math.sin(p)*math.sin(p2))
    return math.degrees(l2), math.degrees(p2)


def circle(lon, lat, radius):
    return np.array([sphere_point(lon, lat, b, radius) for b in np.linspace(0, 360, 361)])


def local_xy(lon, lat, origin):
    """Display transformation, not a trajectory model."""
    k = math.pi*R_KM/180
    return ((lon-origin[0])*k*math.cos(math.radians(origin[1])), (lat-origin[1])*k)


def add_polygon(ax, rings):
    verts, codes = [], []
    for ring in rings:
        if len(ring) < 4:
            continue
        verts.extend([p[:2] for p in ring])
        codes.extend([PlotPath.MOVETO] + [PlotPath.LINETO]*(len(ring)-2) + [PlotPath.CLOSEPOLY])
    if verts:
        ax.add_patch(PathPatch(PlotPath(verts, codes), facecolor=COVER,
                               edgecolor=COVER_EDGE, lw=.45, alpha=.8, zorder=1))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--png", type=Path)
    args = parser.parse_args()
    plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":12,
        "svg.fonttype":"none", "svg.hashsalt":"mewtwo-reassessment-20261130-v1",
        "axes.labelcolor":INK, "text.color":INK, "xtick.color":INK,
        "ytick.color":INK, "savefig.facecolor":"white"})
    with (DATA / "eastern_alternatives_points.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    floor = next(r for r in rows if r["candidate"].startswith("C191") and r["point_kind"] == "propagated_weather_floor")
    tails = [r for r in rows if r["candidate"].startswith("C191") and r["point_kind"] != "propagated_weather_floor"]
    a1 = next(r for r in tails if "A1" in r["point_kind"])
    taco = next(r for r in rows if r["candidate"].startswith("TACO"))
    xy = lambda r: (float(r["longitude_deg"]), float(r["latitude_signed_deg"]))
    c191_floor, c191_a1, taco_floor = xy(floor), xy(a1), xy(taco)
    coverage = json.loads((DATA / "ga_phase2_display_subset.geojson").read_text())
    arc = np.array(json.loads((ROOT / "data/arc7.json").read_text())["lonlat"])
    fig = plt.figure(figsize=(16.5, 11.5), facecolor="white")
    fig.text(.06,.958,"An eastern candidate after reviewing searched seabed",fontsize=24,weight="bold")
    fig.text(.06,.922,"MewTwo assessment: 33.46°S, 96.00°E  ·  conditional on the saved recovery scenario  ·  30 November 2026",fontsize=13.2)
    ax = fig.add_axes([.065,.245,.56,.635])
    ax.set_facecolor("#F6F8FA")
    for f in coverage["features"]:
        for poly in f["geometry"]["coordinates"]:
            add_polygon(ax,poly)
    ax.plot(arc[:,0],arc[:,1],color=INK,lw=1.8,ls=(0,(5,3)),zorder=2)
    ring=circle(*CHOSEN,40)
    ax.fill(ring[:,0],ring[:,1],color=PURPLE,alpha=.035,zorder=2)
    ax.plot(ring[:,0],ring[:,1],color=PURPLE,alpha=.85,lw=1.6,ls=(0,(4,3)),zorder=3)
    ax.scatter(*CHOSEN,s=135,c=PURPLE,edgecolors="white",lw=1.1,zorder=6)
    ax.scatter(*taco_floor,s=92,marker="D",c=AMBER,edgecolors="white",lw=1,zorder=6)
    ax.scatter(*WITHDRAWN,s=150,marker="x",c=GRAY,lw=2.4,zorder=6)
    box={"facecolor":"white","edgecolor":"none","alpha":.94,"pad":4}
    ax.annotate("Revised estimate\n33.46°S, 96.00°E",xy=CHOSEN,xytext=(95.73,-34.06),fontsize=13.5,color=PURPLE,weight="bold",ha="center",arrowprops={"arrowstyle":"-","color":PURPLE,"lw":1.3},bbox=box,zorder=7)
    ax.annotate("TACO alternative\n33.2969°S, 96.0837°E\nAirborne, about 219 m",xy=taco_floor,xytext=(95.42,-32.93),fontsize=11.8,color="#8D5B0D",ha="left",arrowprops={"arrowstyle":"-","color":AMBER,"lw":1.2},bbox=box,zorder=7)
    ax.annotate("Withdrawn estimate\n34.8°S, 93.3°E\nOn GoPhoenix sonar imagery",xy=WITHDRAWN,xytext=(93.6,-35.02),fontsize=11.4,color="#515B61",ha="left",arrowprops={"arrowstyle":"-","color":GRAY,"lw":1.1},bbox=box,zorder=7)
    ax.set(xlim=(92.95,96.65),ylim=(-35.18,-32.72),xlabel="Longitude",ylabel="Latitude")
    ax.set_aspect(1/math.cos(math.radians(-34)))
    ax.xaxis.set_major_locator(MultipleLocator(1))
    ax.yaxis.set_major_locator(MultipleLocator(.5))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v,_:f"{v:g}°E"))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f"{abs(v):g}°S"))
    ax.grid(color="#CAD3D9",lw=.7,alpha=.75,zorder=0)
    ax.legend(handles=[Patch(facecolor=COVER,edgecolor=COVER_EDGE,label="GA Phase 2: partial data display"),Line2D([],[],color=INK,ls=(0,(5,3)),lw=1.8,label="7th arc: 40,000 ft display reference"),Line2D([],[],color=PURPLE,ls=(0,(4,3)),lw=1.6,label="40 km radius — map scale only")],loc="upper left",fontsize=10.6,framealpha=.96,facecolor="white",edgecolor="#DCE3E7",borderpad=.8,labelspacing=.7)
    detail=fig.add_axes([.695,.660,.26,.214])
    detail.set_facecolor("#FBF9FC")
    sx,sy=local_xy(*c191_a1,c191_floor)
    ex,ey=local_xy(*CHOSEN,c191_floor)
    detail.plot([0,sx],[0,sy],color=GRAY,lw=1.8,ls=(0,(2,2)),zorder=2)
    detail.scatter(0,0,s=74,marker="s",color=TEAL,zorder=5)
    detail.scatter(sx,sy,s=80,marker="D",facecolor="white",edgecolor=PURPLE,lw=1.8,zorder=5)
    detail.scatter(ex,ey,s=92,color=PURPLE,edgecolor="white",lw=1,zorder=6)
    detail.annotate("Saved floor: 219 m\n00:26:45.961",xy=(0,0),xytext=(-.12,.28),fontsize=10.4,color=TEAL,ha="left")
    detail.annotate("A1 tail to model sea\n00:26:52.789",xy=(sx,sy),xytext=(.95,.20),fontsize=10.4,color=PURPLE,ha="left",arrowprops={"arrowstyle":"-","color":PURPLE,"lw":.8})
    detail.annotate("Rounded assessment",xy=(ex,ey),xytext=(.64,-1.13),fontsize=10.4,color=PURPLE,ha="left",arrowprops={"arrowstyle":"-","color":PURPLE,"lw":.8})
    detail.set(xlim=(-.3,2.25),ylim=(-1.25,.56),xlabel="East from saved floor (km)",ylabel="North (km)")
    detail.set_title("C191: floor and short surface tail",fontsize=13,pad=10,loc="left",weight="bold")
    detail.tick_params(labelsize=9.5)
    detail.xaxis.label.set_size(10)
    detail.yaxis.label.set_size(10)
    detail.grid(color="#DCD6E1",lw=.6,alpha=.7)
    fig.text(.695,.590,"The dotted 6.828 s suffix is kinematic.\nIt is not a force-integrated water impact.",fontsize=10.8,color="#59646D")
    info=fig.add_axes([.685,.257,.285,.292]);info.axis("off")
    info.text(0,1,"Comparison with public search maps",fontsize=14.3,weight="bold",va="top")
    info.text(0,.83,"C191 A1 coordinate",fontsize=12,color=PURPLE,weight="bold")
    info.text(0,.70,"≈26 km outside the depicted 2018 outline\n≈124 km from the proposed 2024 SE block",fontsize=11.1,linespacing=1.55)
    info.text(0,.48,"TACO airborne coordinate",fontsize=12,color="#8D5B0D",weight="bold")
    info.text(0,.35,"≈20 km outside the depicted 2018 outline\n≈142 km from the proposed 2024 SE block",fontsize=11.1,linespacing=1.55)
    info.text(0,.07,"These are approximate map comparisons.\nExact OI sonar footprints and gap quality\nremain unavailable. The 40 km circle shown\ncrosses the depicted 2018 area.",fontsize=10.8,linespacing=1.4,va="top",color="#4A5963")
    fig.text(.065,.170,"How to read the coverage",fontsize=12.6,weight="bold")
    fig.text(.065,.137,"Blue-gray areas show only a partial GA 2014–17 data display. Ocean Infinity 2018 and 2025–26 scans are not shaded.\nUnshaded water does not establish unsearched seabed. The 40 km circle is map scale, not a confidence region.\nThe C191 dot depends on a modelled recovery and a short kinematic tail; the TACO marker is still above the model sea surface.",fontsize=11.4,linespacing=1.6,va="top")
    fig.text(.065,.035,"Sources: frozen project flight records; Geoscience Australia dataset 120969 (CC BY 4.0); CAPTION public-map point audit.\nGA geometry is simplified for display; its small gaps cannot be assessed here. CAPTION outlines are not reproduced. No new flight or drift was run.",fontsize=9.4,color="#61717A",va="bottom",linespacing=1.45)
    output=ROOT/"img/MEWTWO_REASSESSMENT_20261130.svg";output.parent.mkdir(exist_ok=True)
    fig.savefig(output,format="svg",metadata={"Date":"2026-11-30","Creator":"MewTwo assessment map script","Description":"Conditional saved-state estimate with partial official sonar-data display. Unshaded is not verified unsearched. 40 km circle is scale only."})
    if args.png:
        args.png.parent.mkdir(parents=True,exist_ok=True);fig.savefig(args.png,dpi=150)
    plt.close(fig)
    metadata={"chosen_longitude_latitude":CHOSEN,"chosen_status":"rounded conditional assessment, not a measured or fully force-integrated impact location","c191_saved_floor_longitude_latitude":c191_floor,"c191_A1_surface_suffix_longitude_latitude":c191_a1,"c191_A1_suffix_duration_seconds":6.828,"taco_saved_airborne_floor_longitude_latitude":taco_floor,"withdrawn_longitude_latitude":WITHDRAWN,"scale_circle_radius_km":40,"scale_circle_is_confidence_region":False,"full_OI_coverage_drawn":False,"raw_observations_or_predictions_in_map":False,"new_flight_or_drift_integrations":0,"inputs":{str(p.relative_to(ROOT)):sha256(p) for p in [DATA/"eastern_alternatives_points.csv",DATA/"ga_phase2_display_subset.geojson",DATA/"public_map_point_audit.csv",ROOT/"data/arc7.json"]},"output_svg_sha256":sha256(output)}
    (DATA/"map_calculations.json").write_text(json.dumps(metadata,indent=2)+"\n")
    print(json.dumps({"svg":str(output),"svg_sha256":metadata["output_svg_sha256"],"c191_floor":c191_floor,"c191_A1":c191_a1,"taco_floor":taco_floor},indent=2))


if __name__=="__main__":
    main()
