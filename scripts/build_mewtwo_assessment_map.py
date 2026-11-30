#!/usr/bin/env python3
"""Build the 30 November 2026 MewTwo assessment map from frozen, minimal inputs.

No flight or drift integration is performed. The dotted inset illustration holds
the saved horizontal speed, track and vertical speed fixed until h / |v_up|. It
is a distance-scale illustration and must not be described as a simulated impact.

Run from any directory:
    python3 scripts/build_mewtwo_assessment_map.py
Optional QA PNG (not required for publication):
    python3 scripts/build_mewtwo_assessment_map.py --png /tmp/mewtwo-map.png

Dependencies: Python 3, matplotlib. Spherical geometry uses mean Earth radius
6371.0088 km. Input CSVs contain positions and kinematics, no raw SATCOM values.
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
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.ticker import FuncFormatter, MultipleLocator

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "mewtwo-assessment-20261130"
EARTH_RADIUS_KM = 6371.0088
SELECTED_ID = "G007|N020_TO300#L#0|bank=-60|onset=-14"


def destination(lat: float, lon: float, bearing: float, km: float) -> tuple[float, float]:
    """Spherical direct calculation, returned as (latitude, longitude)."""
    phi, lam, theta = map(math.radians, (lat, lon, bearing))
    delta = km / EARTH_RADIUS_KM
    phi2 = math.asin(math.sin(phi) * math.cos(delta) + math.cos(phi) * math.sin(delta) * math.cos(theta))
    lam2 = lam + math.atan2(math.sin(theta) * math.sin(delta) * math.cos(phi), math.cos(delta) - math.sin(phi) * math.sin(phi2))
    return math.degrees(phi2), (math.degrees(lam2) + 540) % 360 - 180


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def style_axis(ax, *, inset=False):
    ax.set_facecolor("#faf8f1")
    ax.grid(color="#cdd5d8", linewidth=0.7, zorder=0)
    for spine in ax.spines.values():
        spine.set_color("#8a969b")
    ax.tick_params(labelsize=11 if inset else 13, colors="#33434b", length=4)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.2f}°E" if inset else f"{x:g}°E"))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"{abs(y):.2f}°S" if inset else f"{abs(y):g}°S"))
    ax.set_aspect(1 / math.cos(math.radians(34.5)), adjustable="box")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--png", type=Path, help="Optional PNG path for visual QA")
    args = parser.parse_args()
    states_path = INPUT / "ct74_compatible_map_states.csv"
    states = read_rows(states_path)
    assert len(states) == 505
    assert len({row["response_id"] for row in states}) == 505
    selected = next(row for row in states if row["response_id"] == SELECTED_ID)
    points = {row["marker_id"]: row for row in read_rows(INPUT / "context_points.csv")}
    estimate = points["MEWTWO_20261130"]
    lrc = points["LRC_AIRBORNE_COMPARISON"]
    slat, slon = float(selected["latitude"]), float(selected["longitude"])
    height = float(selected["height_m"])
    vup = float(selected["vertical_speed_mps"])
    speed = float(selected["ground_speed_mps"])
    track = float(selected["track_deg"])
    assert height > 0 and vup < 0
    fixed_seconds = height / abs(vup)
    fixed_km = speed * fixed_seconds / 1000
    fixed_lat, fixed_lon = destination(slat, slon, track, fixed_km)
    elat, elon = float(estimate["latitude"]), float(estimate["longitude"])
    llat, llon = float(lrc["latitude"]), float(lrc["longitude"])
    arc = json.loads((ROOT / "data" / "arc7.json").read_text())
    arc_points = [(lon, lat) for lon, lat in arc["lonlat"] if lon > 80 and -41 < lat < -25]
    circle = [destination(elat, elon, bearing, 40) for bearing in range(361)]
    illustration = [destination(slat, slon, track, fixed_km * i / 40) for i in range(41)]

    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 14,
        "svg.fonttype": "none", "svg.hashsalt": "mewtwo-estimate-20261130",
        "axes.unicode_minus": False,
    })
    purple = "#713b8e"
    blue = "#006a8e"
    amber = "#a96512"
    ink = "#263b45"
    grey = "#8b949a"
    fig = plt.figure(figsize=(17, 11), facecolor="#f4f0e5")
    fig.text(0.065, 0.955, "MewTwo’s provisional main-wreck estimate", fontsize=24, weight="bold", color=ink)
    fig.text(0.065, 0.919, "34.8°S, 93.3°E  ·  A synthesis of evidence, not a located wreck or a fitted probability maximum", fontsize=14, color="#4d5f67")

    ax = fig.add_axes([0.065, 0.19, 0.57, 0.67])
    style_axis(ax)
    ax.set_xlim(88, 100)
    ax.set_ylim(-38.5, -29.8)
    ax.xaxis.set_major_locator(MultipleLocator(2))
    ax.yaxis.set_major_locator(MultipleLocator(1))
    ax.plot([p[0] for p in arc_points], [p[1] for p in arc_points], color=ink, linewidth=2.1, zorder=2)
    ax.scatter([float(r["longitude"]) for r in states], [float(r["latitude"]) for r in states], s=10, color=grey, alpha=0.55, edgecolors="none", zorder=3)
    ax.add_patch(Rectangle((95, -33), 4, 1, fill=False, linewidth=2.0, linestyle=(0, (5, 3)), edgecolor=amber, zorder=4))
    ax.text(95.1, -31.78, "Ryan’s northern assessment region\n32–33°S, 95–99°E", color=amber, fontsize=13, weight="bold", va="bottom", bbox={"boxstyle":"round,pad=.25", "fc":"#faf8f1", "ec":"none", "alpha":.97}, zorder=6)
    ax.plot([p[1] for p in circle], [p[0] for p in circle], color=purple, linewidth=1.9, linestyle=(0, (4, 3)), zorder=5)
    ax.scatter([elon], [elat], s=130, marker="o", color=purple, edgecolor="white", linewidth=1.5, zorder=8)
    ax.annotate("MewTwo’s estimate\n34.8°S, 93.3°E", xy=(elon, elat), xytext=(95.15, -34.7), fontsize=15, weight="bold", color=purple, va="center", arrowprops={"arrowstyle":"-", "color":purple, "linewidth":1.2}, bbox={"boxstyle":"round,pad=.3", "fc":"#faf8f1", "ec":"none", "alpha":.96}, zorder=9)
    ax.scatter([llon], [llat], marker="D", s=85, color=blue, edgecolor="white", linewidth=1.2, zorder=7)
    ax.annotate("LRC comparison\n36.8427°S, 90.3799°E\nairborne at 00:19:37", xy=(llon, llat), xytext=(88.28, -37.75), fontsize=12.5, color=blue, ha="left", va="center", arrowprops={"arrowstyle":"-", "color":blue, "linewidth":1.1}, bbox={"boxstyle":"round,pad=.25", "fc":"#faf8f1", "ec":"none", "alpha":.96}, zorder=8)
    ax.text(97.6, -30.35, "7th-arc reference\n40,000 ft altitude", fontsize=12, color=ink, ha="left", va="top", bbox={"boxstyle":"round,pad=.22", "fc":"#faf8f1", "ec":"none", "alpha":.96})

    inset = fig.add_axes([0.705, 0.555, 0.255, 0.30])
    style_axis(inset, inset=True)
    inset.set_xlim(93.16, 93.35)
    inset.set_ylim(-34.865, -34.68)
    inset.xaxis.set_major_locator(MultipleLocator(.05))
    inset.yaxis.set_major_locator(MultipleLocator(.05))
    inset.plot([p[0] for p in arc_points], [p[1] for p in arc_points], color=ink, linewidth=1.0, alpha=.5, zorder=1)
    inset.plot([p[1] for p in illustration], [p[0] for p in illustration], color=ink, linewidth=2.0, linestyle=(0,(2,3)), zorder=3)
    inset.scatter([slon], [slat], s=70, marker="s", color=blue, edgecolor="white", linewidth=1.0, zorder=5)
    inset.scatter([fixed_lon], [fixed_lat], s=90, marker="x", color=ink, linewidth=2.0, zorder=6)
    inset.scatter([elon], [elat], s=95, marker="o", color=purple, edgecolor="white", linewidth=1.2, zorder=7)
    inset.annotate("Saved airborne state", xy=(slon, slat), xytext=(93.165, -34.702), fontsize=10.5, color=blue, va="center", arrowprops={"arrowstyle":"-", "color":blue, "linewidth":.8})
    inset.annotate("Fixed-velocity\nillustration", xy=(fixed_lon, fixed_lat), xytext=(93.168, -34.841), fontsize=10.5, color=ink, va="center", arrowprops={"arrowstyle":"-", "color":ink, "linewidth":.8})
    inset.annotate("Rounded\nestimate", xy=(elon, elat), xytext=(93.315, -34.764), fontsize=10.5, color=purple, ha="left", va="center", arrowprops={"arrowstyle":"-", "color":purple, "linewidth":.8})
    inset.set_title("Local scale illustration", loc="left", fontsize=16, weight="bold", color=ink, pad=12)

    fig.text(0.705, 0.485, "The inset is not an impact simulation", fontsize=15, weight="bold", color=ink)
    fig.text(0.705, 0.451,
             "N020_TO300#L#0 · G007\nBank −60° · onset −14 s\nSaved state: 6,341 m above the sea\nDownward speed: 119.66 m/s\nGroundspeed: 206.42 m/s\nTrack: 149.35°", fontsize=12.5, color=ink, linespacing=1.5, va="top")
    fig.text(0.705, 0.287,
             f"Holding those velocities fixed gives\n{fixed_seconds:.2f} seconds and {fixed_km:.2f} km to sea level.\nThe dotted segment only shows that scale.\nForces, turns and recovery are not integrated.", fontsize=12.5, color=ink, linespacing=1.5, va="top")
    fig.text(0.705, 0.162,
             "The 40 km circle is a map scale,\nnot a confidence interval.\nNo search-coverage footprint is implied.", fontsize=12.5, color=purple, weight="bold", linespacing=1.45, va="top")

    legend = [
        Line2D([], [], color=ink, linewidth=2, label="7th arc at 40,000 ft (display reference)"),
        Line2D([], [], marker="o", linestyle="", markersize=6, color=grey, label="505 compatible CT74 states at 00:19:37; all airborne"),
        Line2D([], [], color=purple, linewidth=1.8, linestyle="--", label="40 km map-scale circle"),
    ]
    fig.legend(handles=legend, loc="lower left", bbox_to_anchor=(.062, .067), frameon=False, fontsize=11.5, handlelength=2.6, labelspacing=.6)
    fig.text(.065, .026, "Assessment dated 30 November 2026. Positions are conditional model outputs. State density is not probability; no coverage polygons are shown.", fontsize=11, color="#51626a")
    out = ROOT / "img" / "MEWTWO_ESTIMATE_20261130.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, format="svg", facecolor=fig.get_facecolor(), metadata={"Date":"2026-11-30", "Creator":"MH370 Model Atlas / MewTwo", "Title":"MewTwo provisional estimate: 34.8 S, 93.3 E", "Description":"A subjective synthesis, with a 40 km map-scale circle and a frozen-velocity distance illustration. No coverage or probability surface is depicted."})
    if args.png:
        args.png.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(args.png, dpi=150, facecolor=fig.get_facecolor(), metadata={"Title":"MewTwo assessment map QA"})
    plt.close(fig)
    meta = {
        "assessment_date": "2026-11-30", "estimate_latitude": elat, "estimate_longitude": elon,
        "estimate_type": "rounded subjective synthesis; not a simulated crash site",
        "circle_radius_km": 40, "circle_meaning": "map scale only; not a confidence interval",
        "state_count": len(states), "state_epoch_utc": "2014-03-08T00:19:37Z",
        "selected_response_id": SELECTED_ID, "selected_latitude": slat, "selected_longitude": slon,
        "selected_height_m": height, "selected_vertical_speed_mps": vup, "selected_ground_speed_mps": speed, "selected_track_deg": track,
        "frozen_velocity_time_s": fixed_seconds, "frozen_velocity_distance_km": fixed_km,
        "frozen_velocity_latitude": fixed_lat, "frozen_velocity_longitude": fixed_lon,
        "frozen_velocity_meaning": "Illustration only; h/abs(v_up) and fixed speed/track, no integration of forces or recovery",
        "geometry": "sphere", "earth_radius_km": EARTH_RADIUS_KM,
        "arc7_display_altitude_ft": 40000, "search_coverage_shown": False,
        "states_input_sha256": hashlib.sha256(states_path.read_bytes()).hexdigest(),
        "context_input_sha256": hashlib.sha256((INPUT / "context_points.csv").read_bytes()).hexdigest(),
        "arc_input_sha256": hashlib.sha256((ROOT / "data" / "arc7.json").read_bytes()).hexdigest(),
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "svg_sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
    }
    (INPUT / "map_calculations.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
