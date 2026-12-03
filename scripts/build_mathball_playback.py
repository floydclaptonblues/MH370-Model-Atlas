#!/usr/bin/env python3
"""Extract a small display-only playback from a pinned, already-saved archive.

No flight engine, SATCOM equation, weather query, fit, or integration is used.
Only the two allowlisted source tables and their file manifest are read.
"""
from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import io
import json
import math
from pathlib import Path
from zipfile import ZipFile


ARCHIVE_NAME = "MH370_Flight_Histories_Data.zip"
ARCHIVE_BYTES = 249256676
ARCHIVE_SHA256 = "3d3e5c3e0a4768c29abbed5baa3720cdf58fd0317a2420c068558a69eb8fe0ed"
PREFIX = "MH370_Flight_Histories/"
STATE_MEMBER = "upstream/extracted/ACCEPTED_BOUNDARIES.csv"
TURN_MEMBER = "events/TURN_COMMANDS.csv"
EXPECTED_MEMBERS = {
    STATE_MEMBER: "4d5bb60a5ea4e720046b9ed635180c6f6398a8758d10d6d355f8a72b276e9361",
    TURN_MEMBER: "47ff9ed45b212ebf204f94e13c91de9dd4852f697ec313aa1f5c6a140c222bf7",
}
SOURCE_COMMIT = "95d1b5a3766d2d7afdb20c22d63015cbfb7415d5"
SOURCE_REPO = "https://github.com/floydclaptonblues/MH370-Ocean-GLORYS-Data"
ORIGIN = datetime(2014, 3, 7, tzinfo=timezone.utc)
START_OFFSET = Decimal(66132)  # 18:22:12, source's upstream clock origin.
EXPECTED_COUNTS = {
    "C190_J1": 4034, "C190_J2": 4035,
    "C191_J1": 4037, "C191_J2": 4038,
    "C192_J1": 4038, "C192_J2": 4035,
}
COLUMNS = ["t", "lat", "lon", "alt_m", "mach", "fuel_kg", "bank_deg",
           "speed_kt", "tas_kt", "track_deg", "up_mps"]
CONTACTS = [
    ("contact_1941", "19:41 contact", "2014-03-07T19:41:03Z"),
    ("contact_2041", "20:41 contact", "2014-03-07T20:41:05Z"),
    ("contact_2141", "21:41 contact", "2014-03-07T21:41:27Z"),
    ("contact_0011", "00:11 contact", "2014-03-08T00:11:00Z"),
]
TURN_LABELS = {
    "INITIAL_COURSE_ESTABLISHMENT": "Establish course",
    "EARLY_SOUTH_TURN": "Turn south",
    "POST1839_COURSE_CHANGE": "Course change",
    "FIRST_POST1941_TURN": "First later turn",
    "SECOND_POST1941_TURN": "Second later turn",
}


def sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def seconds(utc):
    return (datetime.fromisoformat(utc.replace("Z", "+00:00")) - ORIGIN).total_seconds()


def number(row, field):
    value = row.get(field, "")
    if value == "":
        return None
    value = float(value)
    if not math.isfinite(value):
        raise ValueError(f"Non-finite source field: {field}")
    return value


def point(row):
    # Unit-labelled numeric copying only. No missing field is reconstructed.
    up = number(row, "velocity_up_mps")
    if up is None:
        up = number(row, "velocity_ENU_mps_2")
    return [
        float(START_OFFSET + Decimal(row["elapsed_since_1822_s"])),
        number(row, "latitude_deg"), number(row, "longitude_deg"),
        number(row, "height_m"), number(row, "Mach_air_relative"),
        number(row, "fuel_total_kg"), number(row, "bank_deg"),
        number(row, "ground_speed_kt"), number(row, "TAS_kt"),
        number(row, "track_deg"), up,
    ]


def keep_bracketing(keep, times, t):
    for i in (bisect_right(times, t) - 1, bisect_left(times, t)):
        if 0 <= i < len(times):
            keep.add(i)


def write_json(path, value, compact=False):
    text = json.dumps(value, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":") if compact else None,
                      indent=None if compact else 2) + "\n"
    path.write_text(text, encoding="utf-8")


def build(archive, output):
    if archive.stat().st_size != ARCHIVE_BYTES or sha256_file(archive) != ARCHIVE_SHA256:
        raise ValueError("The archive is not the pinned 10 November six-history delivery")
    with ZipFile(archive) as z:
        manifest = {r["path"]: r for r in csv.DictReader(io.StringIO(
            z.read(PREFIX + "FILE_MANIFEST.csv").decode("utf-8")))}
        tables = {}
        hashes = {}
        for member, expected in EXPECTED_MEMBERS.items():
            raw = z.read(PREFIX + member)
            digest = hashlib.sha256(raw).hexdigest()
            if digest != expected or digest != manifest[member]["sha256"]:
                raise ValueError(f"Member hash mismatch: {member}")
            if len(raw) != int(manifest[member]["bytes"]):
                raise ValueError(f"Member size mismatch: {member}")
            tables[member] = list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))
            hashes[member] = {"bytes": len(raw), "sha256": digest}

    states = tables[STATE_MEMBER]
    if dict(Counter(r["history"] for r in states)) != EXPECTED_COUNTS:
        raise ValueError("Unexpected history population")
    by_history = defaultdict(list)
    for data_row, row in enumerate(states, 1):
        if row["source_commit"] != SOURCE_COMMIT:
            raise ValueError("Unexpected source commit")
        by_history[row["history"]].append((data_row, row))

    flights = []
    audit = []
    for history in EXPECTED_COUNTS:
        native = by_history[history]
        case_ids = {r["case_id"] for _, r in native}
        if len(case_ids) != 1:
            raise ValueError("Different flight identities would be combined")
        case_id = next(iter(case_ids))

        # Six original duplicate-time handoff pairs are preserved in provenance.
        # The right-hand/downstream evaluator is the animation's value at handoff.
        selected = []
        boundary_pairs = []
        for data_row, row in native:
            p = point(row)
            if selected and p[0] == selected[-1][2][0]:
                old_number, old, old_point = selected[-1]
                if not (old["segment"] == "UPSTREAM" and row["segment"] == "DOWNSTREAM"
                        and row["utc"] == "2014-03-07T19:41:03.000000Z"):
                    raise ValueError("Unrecognised duplicate-time boundary")
                boundary_pairs.append({
                    "t": p[0], "utc": row["utc"],
                    "source_csv_data_row_numbers": [old_number, data_row],
                    "upstream_point": old_point, "downstream_point": p,
                    "display_choice": "DOWNSTREAM", "height_difference_m": p[3] - old_point[3],
                })
                selected[-1] = (data_row, row, p)
            else:
                selected.append((data_row, row, p))
        if len(boundary_pairs) != 1:
            raise ValueError("Expected one upstream/downstream boundary per history")
        times = [r[2][0] for r in selected]
        if any(b <= a for a, b in zip(times, times[1:])):
            raise ValueError("Playback time must be strictly increasing")

        turns = [r for r in tables[TURN_MEMBER] if r["history"] == history]
        if len(turns) != 5 or any(r["case_id"] != case_id for r in turns):
            raise ValueError("Turn lineage does not match the powered history")
        events = [{"id": "start", "label": "Saved history begins", "t": times[0], "kind": "start"}]
        for r in turns:
            t0 = Decimal(str(seconds(r["clock_origin_utc"])))
            start = float(t0 + Decimal(r["start_elapsed_s"]))
            end = float(t0 + Decimal(r["end_elapsed_s"]))
            events.append({"id": r["event"].lower(), "label": TURN_LABELS[r["event"]],
                           "t": start, "end_t": end, "kind": "turn"})
        events.extend({"id": i, "label": label, "t": seconds(utc), "kind": "contact"}
                      for i, label, utc in CONTACTS)
        events.append({"id": "end", "label": "Engine fuel exhausted · playback ends",
                       "t": times[-1], "kind": "end"})
        events.sort(key=lambda r: (r["t"], r["kind"]))

        keep = {0, len(selected) - 1}
        anchor = 0
        for i in range(1, len(times)):
            if times[i] - times[anchor] > 30:
                if i - 1 == anchor:
                    raise ValueError("Source gap exceeds 30 s")
                keep.add(i - 1)
                anchor = i - 1
        for event in events:
            keep_bracketing(keep, times, event["t"])
            if "end_t" in event:
                keep_bracketing(keep, times, event["end_t"])
                keep.update(range(bisect_left(times, event["t"]),
                                  bisect_right(times, event["end_t"])))
        # Retain bank transitions and all materially banked saved samples,
        # including any outside the declared command intervals.
        for i, (_, _, p) in enumerate(selected):
            if p[6] is not None and abs(p[6]) >= 1.0:
                keep.add(i)
            if i and p[6] is not None and selected[i - 1][2][6] is not None:
                if abs(p[6] - selected[i - 1][2][6]) >= 0.1:
                    keep.update((i - 1, i))
        kept = [selected[i] for i in sorted(keep)]
        points = [r[2] for r in kept]
        max_gap = max(b[0] - a[0] for a, b in zip(points, points[1:]))
        if max_gap > 30 + 1e-8 or points[0] != point(native[0][1]) or points[-1] != point(native[-1][1]):
            raise ValueError("Display selection changed an endpoint or exceeded its gap")
        if native[-1][1]["row_kind"] != "SAVED_AGGREGATE_FUEL_EVENT":
            raise ValueError("Expected a saved fuel-event ending")
        flights.append({
            "id": history, "label": history.replace("_", " · "), "case_id": case_id,
            "source_date": "2026-11-10", "start_utc": native[0][1]["utc"],
            "end_utc": native[-1][1]["utc"], "source_row_count": len(native),
            "point_count": len(points), "max_sample_gap_s": max_gap,
            "scope": "Historical six-history dossier; current checks are not reassessed by this playback.",
            "end_kind": "saved_engine_fuel_exhaustion", "points": points, "events": events,
            "source_csv_data_row_numbers": [r[0] for r in kept],
        })
        audit.append({
            "id": history, "case_id": case_id, "source_rows": len(native), "display_rows": len(points),
            "handoff_duplicate": boundary_pairs[0], "max_sample_gap_s": max_gap,
            "saved_field_counts": {col: sum(p[k] is not None for p in points) for k, col in enumerate(COLUMNS)},
        })

    source = {
        "title": "Six connected flight histories — retained powered states",
        "prepared_date": "2026-11-10", "repository": SOURCE_REPO, "commit": SOURCE_COMMIT,
        "repository_url": SOURCE_REPO + "/tree/" + SOURCE_COMMIT,
        "atlas_page": "flighthistories.html#six-history-dossier",
        "archive": {"name": ARCHIVE_NAME, "bytes": ARCHIVE_BYTES, "sha256": ARCHIVE_SHA256},
        "members": hashes,
    }
    dataset = {
        "schema_version": 1, "time_origin_utc": "2014-03-07T00:00:00Z", "columns": COLUMNS,
        "source": source,
        "scope": "Six saved historical candidate histories, not the full catalogue or a ranking. Playback ends at engine fuel exhaustion before the seventh arc; it does not depict impact.",
        "display": {"sampling": "Retained original states, at most 30 s apart, with turns and event-adjacent states preserved.",
                    "interpolation": "A viewer may interpolate between these samples for smooth movement; this is display interpolation, not a new trajectory calculation.",
                    "height": "Saved model height in metres, WGS-84 ellipsoidal height. It is not terrain clearance.",
                    "fuel": "Saved total fuel, including a small APU reserve at the final engine-fuel event.",
                    "missing": "Null means not stored in that source row. Do not fill or carry it forward.",
                    "speed": "Mach is air-relative. Ground speed and TAS are separately named and sparse.",
                    "handoff": "At the duplicate 19:41:03 boundary, the downstream saved state is displayed. Both original boundary states remain in provenance.json."},
        "flights": flights,
    }
    provenance = {
        "schema_version": 1, "extracted_date": "2026-12-03", "source": source, "columns": COLUMNS,
        "source_powered_rows": len(states), "display_rows": sum(f["point_count"] for f in flights),
        "operations": ["Verify archive SHA-256 and byte count", "Verify the two allowlisted CSV hashes against the package manifest", "Select complete individual histories without crossing case IDs", "Copy saved values and change only the clock origin", "Select existing sample rows for display; retain first and last states and all declared turn intervals"],
        "not_performed": ["No numerical flight integration", "No new SATCOM prediction or residual", "No atmosphere or performance calculation", "No acceptance change or flight ranking", "No terminal branch added", "No observed SATCOM values read or emitted"],
        "contact_markers": "Public contact timestamps are labels only. They do not assert a test outcome; no 22:41 prediction or comparison is made.",
        "field_mapping": {"t": "elapsed_since_1822_s + 66132", "lat": "latitude_deg", "lon": "longitude_deg", "alt_m": "height_m", "mach": "Mach_air_relative", "fuel_kg": "fuel_total_kg", "bank_deg": "bank_deg", "speed_kt": "ground_speed_kt", "tas_kt": "TAS_kt", "track_deg": "track_deg", "up_mps": "velocity_up_mps, or velocity_ENU_mps_2 where the former is absent"},
        "flights": audit,
    }
    output.mkdir(parents=True, exist_ok=True)
    write_json(output / "six-histories.json", dataset, compact=True)
    write_json(output / "provenance.json", provenance)
    print(json.dumps({"histories": len(flights), "source_rows": len(states),
                      "display_rows": provenance["display_rows"],
                      "output_bytes": (output / "six-histories.json").stat().st_size,
                      "max_gap_s": max(f["max_sample_gap_s"] for f in flights)}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="The verified MH370_Flight_Histories_Data.zip delivery")
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parents[1] / "data" / "mathball-playback")
    args = parser.parse_args()
    build(args.archive, args.output)
