# Overview saved-flight playback

This display uses six individual, already-saved powered flight histories from the **10 November 2026 six-history dossier**. It is an explanation of how a candidate progresses through its recorded states. It is not a new calculation, a ranking, a reconstruction of the actual flight, or a claim that these six satisfy every later project check.

The six histories are closely related and all reach late cruise near Mach 0.67. They do not represent the full range of the later constant-speed and long-range-cruise catalogues. Each stable history ID remains attached to its original full `case_id`. No state from one flight is attached to another.

## Files

- `six-histories.json`: compact animation data, with explicit column names, units, clocks, source identity, event labels, and original CSV data-row numbers.
- `provenance.json`: hashes, selection operations, per-history counts, missing-field counts, and both original records at the duplicated 19:41 handoff.
- `../../scripts/build_mathball_playback.py`: reproducible extraction from the verified archive. It uses the Python standard library and reads only the package manifest, powered-state CSV, and turn-command CSV.

## What the animation can say

The saved powered traces begin at **18:22:12 UTC on 7 March 2014**, the retained radar-handoff reconstruction. They end individually at **00:17:28.79–00:17:33.83 UTC on 8 March**, at the saved engine-fuel-exhaustion event. The final states remain about **8.83 km above the WGS-84 ellipsoid**; this playback ends before the seventh-arc transmissions and does not show a water impact. A small saved APU fuel reserve of 6.80388555 kg remains at the end, so the fuel readout need not reach zero.

The route, time, model height, air-relative Mach, fuel, and bank angle are directly retained values. The browser may smoothly interpolate the display between retained samples; that interpolation is a visual convenience, not another numerical flight calculation. Speed-up controls change presentation time only.

Ground speed, true airspeed, track, and local-up velocity are sparse saved fields. Null means unavailable in that source row. A viewer must not fill them from Mach, copy them forward, or imply that a position-derived arrow is a recorded heading. The continuously available speed readout should be **Mach**. Track and heading are different quantities; the table contains a saved ground track where available, not an aircraft-heading series.

## Schema and units

`time_origin_utc` is `2014-03-07T00:00:00Z`. The tuple column names are carried in `columns`; consumers should use those names rather than assume an undocumented order.

| Column | Meaning | Source |
| --- | --- | --- |
| `t` | Seconds since the time origin; values exceed 86400 after midnight | Saved `elapsed_since_1822_s` + 66132 |
| `lat`, `lon` | Latitude and longitude in decimal degrees | Saved position |
| `alt_m` | Saved model height in metres; WGS-84 ellipsoidal height, not terrain clearance | `height_m` |
| `mach` | Air-relative Mach number | `Mach_air_relative` |
| `fuel_kg` | Total remaining fuel in kilograms | `fuel_total_kg` |
| `bank_deg` | Model bank angle in degrees | `bank_deg` |
| `speed_kt` | Ground speed in knots, nullable | `ground_speed_kt` |
| `tas_kt` | True airspeed in knots, nullable | `TAS_kt` |
| `track_deg` | Ground track in degrees, nullable | `track_deg` |
| `up_mps` | Local-up velocity in metres per second, nullable | `velocity_up_mps`, or the saved ENU up component where the former is absent |

Each flight also contains `source_csv_data_row_numbers`, aligned one-to-one with `points`. These are **one-based data-row numbers, excluding the CSV header**, in `upstream/extracted/ACCEPTED_BOUNDARIES.csv`.

The `events` array contains recorded command intervals and public contact-time labels. A contact marker is not an acceptance verdict. No SATCOM observation, predicted value, new residual, or frequency/timing equation is included. No 22:41 prediction or comparison is made by this extraction.

## Sampling and the 19:41 boundary

The source contains **24,217 rows**. The animation retains **5,625 saved rows**, with a maximum 30-second gap, the exact first and last states, every saved row inside each of the five recorded turn intervals, material bank changes, and the original states bracketing marked events. Timestamps and state values are not resampled onto a new grid or rounded to a chosen display precision.

Each historical trace contains two evaluator records at exactly 19:41:03, one upstream and one downstream. Their geographic position and fuel agree to source precision, but their model heights differ by approximately 4.55–4.59 m. The monotone playback uses the **downstream** row at that timestamp. Both original tuples, source row numbers, and the height difference remain in `provenance.json`. This selection does not repair the original data or assert that the small height difference is a physical manoeuvre.

| History | Original rows | Display rows |
| --- | ---: | ---: |
| C190_J1 | 4,034 | 929 |
| C190_J2 | 4,035 | 943 |
| C191_J1 | 4,037 | 944 |
| C191_J2 | 4,038 | 946 |
| C192_J1 | 4,038 | 932 |
| C192_J2 | 4,035 | 931 |

## Provenance

The source archive is `MH370_Flight_Histories_Data.zip`, **249,256,676 bytes**, prepared 10 November 2026. SHA-256:

`3d3e5c3e0a4768c29abbed5baa3720cdf58fd0317a2420c068558a69eb8fe0ed`

The archived source baseline is [MH370-Ocean-GLORYS-Data at 95d1b5a3766d2d7afdb20c22d63015cbfb7415d5](https://github.com/floydclaptonblues/MH370-Ocean-GLORYS-Data/tree/95d1b5a3766d2d7afdb20c22d63015cbfb7415d5). The [Atlas six-history dossier](../../flighthistories.html#six-history-dossier) explains the historical selection, withheld checks, terminal assumptions, and population limits. The archive checksum and member checksums are verified before any output is written.

Read-only source members:

- `upstream/extracted/ACCEPTED_BOUNDARIES.csv`: SHA-256 `4d5bb60a5ea4e720046b9ed635180c6f6398a8758d10d6d355f8a72b276e9361`.
- `events/TURN_COMMANDS.csv`: SHA-256 `47ff9ed45b212ebf204f94e13c91de9dd4852f697ec313aa1f5c6a140c222bf7`.

Reproduce from the existing delivery:

```sh
python3 scripts/build_mathball_playback.py /path/to/MH370_Flight_Histories_Data.zip
```

The extractor checks identity, chronology, endpoint preservation, missing values, and the display sampling gap. It never runs the flight engine, reads the private observation table, extends a terminal path, refits a candidate, or changes an acceptance decision.
