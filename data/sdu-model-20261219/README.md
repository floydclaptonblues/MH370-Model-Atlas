# Satellite data unit restart model, 19 December 2026

Page: sdu-model.html. Interactive model: model/index.html (opens the four linked windows: power routing, oscillator,
cutaway, brute-force tests). Everything here runs in a browser or with Node.js 18+ / Python 3; no private input is needed.

## What is here
- model/: the linked model as reviewed. index.html (linked page and cold-cabin panel), power.html (777 power routing to the SDU),
  osc.html (oven-controlled oscillator, v3.3 physics), scene.html (cutaway), plane3d.html (3D aircraft with the equipment locations, following the power state;
  uses three.js r160 in vendor/, MIT licence, files identical to the npm release three@0.160.0), brute.html (search and sweep workers; scripts
  s_mod = physics, s_bru = search, s_set = retained settings: seed 31 = 510, seeds 31+33+34 = 2,244).
  Not reproduced from the private versions: the data-link log records table and one access note. Nothing else was removed.
- cold-cabin/: the depressurised-cabin test.
  night.js + model_bundle.js: the declared night timeline (102 settings, 1,224 rows -> night_results.csv).
  grid.js + aggregate.py: the full sweep (8,925,510 cases; grid.js replays night_results.csv byte for byte from a folder
  named original/ before expanding). Summary tables: by_input_and_island.csv, one_factor_central.csv, extremes.json,
  minimum_retained_setting.json.
  night_core.js: the panel's case function (the same physics, one scenario at a time).
  heater_off_start_test.js: starts the cases the heater guard rejects from their powered heater-off equilibrium instead
  (sample: every 5th setting x 32 cold configurations). Result: 816 cases, 8 within +-10 Hz cruise drift, lowest +55.2 Hz.
  DECLARATION_cold_cabin.md: the test as declared before computing.
- reproduction/: the independent rerun. 01 JavaScript vs Python; 02_03 seed summary; 03 every island, three slow-term variants;
  04 power-routing exhaustive outcomes and fuzz summary; 05 linked page vs worker; 07 seed-31 rerun after the heater fix;
  08 panel vs grid.

## Raw grid
SDU_Cold_Cabin_Grid.csv.gz, 333,987,933 bytes, SHA-256
0df7870b2cbb12838b49f619eafdb5a1bc1e8ac61b6e5806d28b6dbae5e85557
Google Drive: https://drive.google.com/drive/folders/1d58ILRb5oSp2neGXjqmvEF2pxlkBBwU1
22 columns: island, row (zero-based in RETAINED), curvature_a3, the ten scenario inputs, design, oven_sag_max_K,
sag_before_late_K (set point minus oven temperature; negative = above set point), drift_1941_to_0011_hz, request_s (-1 = none in
20 min), at_request_vs_0011_hz, at_ack_vs_0011_hz (8 s after the modelled request), baseline_status, baseline_heater_W.
The grid predates the heater guard: rows with baseline_status = baseline_requires_cooling are kept and flagged, not removed.

## Limits
Every thermal and crystal value is assumed; none is measured on the unit. The retained settings fit Holland's six ground
log-ons; the accident flight never sets or selects anything. Ranges are sampled ranges over the retained settings, not
physical bounds and not probabilities. Offsets in the cold-cabin test are relative to the modelled 00:11 value, read 8 s after
the modelled request (not necessarily 00:19:37). Kilohertz-scale values come from crystals far from turnover, where the cubic
frequency curve is not valid.
