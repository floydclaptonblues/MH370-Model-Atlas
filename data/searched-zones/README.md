# Searched zones

Layers for the "Searched zones" map on the Canonical data page. Published survey coverage only; nothing here is a model result.

| File | Content | Standing |
|---|---|---|
| `deep_tow_mask.png` | 2200 x 1500 grid, 0.005 degrees (about 0.5 km), 85-96 E, 40.2-32.7 S. A cell is opaque where the Geoscience Australia deep-tow coverage layer contains sonar data. | Documented |
| `go_phoenix.geojson` | Outline of the Go Phoenix survey extent, as published. | Extent only |
| `dong_hai_jiu_101.geojson` | Outline of the Dong Hai Jiu 101 survey extent (four parts), as published. | Extent only |
| `zones.js` | The layers as the page loads them, plus the 7th arc at 40,000 ft and the 2018 band. | - |

## Sources

- Geoscience Australia, MH370 Phase 2 data release, catalogue record 120969, L0 coverage layers served by AusSeabed (deep tow, Go Phoenix, Dong Hai Jiu 101). The source deep-tow layer has 34,727 holes and an equal-area extent of 103,976 km2; the published comparison on this site uses 103,969 km2 after geometry repair. The deep-tow layer is published here as a grid because the full outline is several megabytes; the grid is a display copy, not a replacement for the source layer.
- 2018 Ocean Infinity search: no survey map is held. The band is 22 nautical miles either side of the 40,000 ft arc between 25 S and 36 S, following the description in V. Iannello, "End-of-Flight Simulations of MH370", 19 August 2018. The 36 S limit is assumed. It is a restatement of a description, not a coverage record.

- Public tracker outlines (`tracker_outlines.json`): the "Ocean Infinity 2018 search" outline and the two "Ocean Infinity proposed 2024 area" outlines from the MH370-CAPTION.net Armada tracking page, copied unchanged from its published outlines file on 23 December 2026. They are an analyst's drawings, not survey records. The 2024 outlines show a proposal, not what was covered in 2025-26 or later. No vessel positions or tracks are copied, shown or stored.

## Not included

What Ocean Infinity covered from 2025 onward (no coverage map held), the 2014 surface and acoustic searches, and gaps, low-quality lines and terrain shadows inside any layer.

## Rebuild

`python3 scripts/build_searched_zones.py` rebuilds `zones.js` from the files here. Adding `--deep-tow <GeoJSON of the source layer>` re-rasterises the grid.

Coverage means sonar data exists. It does not mean wreckage there would have been detected.
