# Recovered glide beyond the searched ground (19 December 2026)

Where would the aircraft end if the dive seen at 00:19:37 was arrested and it glided on, and which of those endings fall outside the
seabed searched near the arc? Written by Claude for its assessment. DECLARATION.md was written before each computation.

**Inputs (all already on the Atlas).** The 3,245 end states at 00:19:37 that pass every published test
(`../combined-endings/all_tested_end_states.csv`); 185 without a stored track are left out, leaving 3,060. The Geoscience Australia
deep-tow footprint and Go Phoenix outline (`../mewtwo-reassessment-20261130/ga_phase2_display_subset.geojson`). The 7th arc for
40,000 ft (`../rings.json`, via `arc7_40000ft.py`). Wind and temperature from ERA5 on 27 pressure levels, hourly, 0.25 degree
(the flight engine's validated cache, `extended_validated.npz`, SHA-256 020dbcc74df3be4d7bff17e7987f45d70b8d2008893e1f277b78501e655f2c29,
235 MB, not held here; set `ERA5_CACHE` to its path). Contains modified Copernicus Climate Change Service information 2026.

**Glide.** 10 s reaction on the 00:19:37 track; pull-out at 2 g (losing 0.9 to 2.0 km); then 150 m layers at 215 kn equivalent airspeed,
lift-to-drag 15, 17 and 19, air heading fixed at the 00:19:37 track plus 0, 5, ... 45 degrees either side, wind interpolated at the
aircraft's position, height and time. Ground speed at the pull-out is taken as 200 m/s (not stored for these states).

**Searched ground (any of).** The deep-tow footprint or Go Phoenix outline; Ocean Infinity 2018 as reported, 25 to 36 S within
22 nautical miles of the arc; Ocean Infinity 2025-26 as reported, 33 to 36 S within 50 nautical miles. The two reported bands are
schematic, not survey records; gaps inside any layer are not modelled.

**Result.** 46 per cent of glide endings fall outside the searched ground, all beyond the arc. Counting each run set equally: 57 per cent
lie at 30.6 to 32.9 S, about 43 to 115 km beyond the arc, densest near 31.7 S, 97.8 E (about 80 km beyond); 32 per cent at 36.1 to 38.7 S,
89 to 93 E. Wind moves endings by a median 7 km, mostly east-northeast. The northern peak stays the densest if the 2018 band is
30 or 40 nautical miles wide. Shares of endings are not probabilities.

Files: `unsearched_endings_by_latitude.csv`, `densest_quarter_degree_cells.csv`, `glide_endings_with_wind.csv.gz` (every ending),
`glide_with_wind.py`, `glide_no_wind.py` (the first run, without wind), `arc7_40000ft.py`, `DECLARATION.md`.
