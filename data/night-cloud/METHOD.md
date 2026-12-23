# Night cloud over the southern arc, 7–8 March 2014: method, sources and limits

This collection shows how cloud changed over the southern Indian Ocean between 16:30 UTC on 7 March and 01:30 UTC on 8 March 2014. It is a record of the weather. Nothing in it can show an aircraft, and no location is claimed from it.

## Sources
- **Satellite frames (observations).** Infrared window channel (about 10.8 µm; Meteosat-7's channel is broader) from five geostationary satellites, obtained by Ryan Hall from the Space Science and Engineering Center (SSEC) data archive, University of Wisconsin–Madison: MTSAT-2 (145°E), Kalpana-1 (74°E), FY-2D (86.5°E), FY-2E (105°E) and Meteosat-7 (57.5°E). The archive files are not redistributed here.
- **Reanalysis (model product).** ERA5 hourly fields from the Copernicus Climate Change Service: air temperature at 2 m, surface pressure, 10 m wind, and temperature, humidity, wind and geopotential on 27 pressure levels.
- **7th arc.** The Atlas's own ring for the 00:19 UTC transmission (see Canonical Data).

## What was done
1. Each frame is averaged onto a 0.2° grid, 5°S–50°S, 80°E–110°E. Sea cells only.
2. Kalpana-1 frames are raw counts. One frame (00:30 UTC) exists both as counts and as temperature, with each count mapping to exactly one temperature; that table is applied to the other 13 frames. This assumes the calibration did not drift during the night.
3. Half-hour slots from 16:30 to 01:30 UTC. A frame joins a slot if it is within 10 minutes of it. Each cell takes the reading from the satellite that views it most nearly from overhead. No satellite is adjusted to match another. 16 slots have data; 18:00, 19:00 and 20:00 UTC have none.
4. **Cloud rule:** a cell counts as "cloud well above the sea" when its reading is at least 15 K colder than the ERA5 air temperature at 2 m. "High cloud" is a reading below 240 K. A cell under 15 K is reported as undetermined: one infrared channel at night cannot separate low cloud from open sea.
5. **Heights.** Three layers, labelled by origin:
   - *Observed cloud top:* the height where the ERA5 air temperature first falls to the satellite reading, going up from the sea. Thin high cloud is placed too low by this method.
   - *Inferred low cloud:* cells 8–15 K colder than the surface air where ERA5 has relative humidity of 95 % or more at some level below 3 km; placed at the highest such level. The 8 K figure was chosen after the first run had been seen, so this layer is an inference and is labelled so.
   - *Saturated air in the reanalysis:* ERA5 grid boxes at 95 % relative humidity or more (against liquid water at 258 K and warmer, against ice below). This is not ERA5's own cloud field.
6. Surface pressure contours every 4 hPa and wind at 10 m, 500 hPa and 250 hPa come from ERA5, interpolated in time.

The method and every threshold were written down and committed before the numbers were computed, in two steps (MTSAT-2 alone, then the merge and heights). No threshold was changed afterwards.

## Files
- `MERGED_CLOUD_SHARE_BY_BAND.csv`: per slot, the share of sea area within 2° of longitude of the 7th arc meeting the cloud rule, the high-cloud share, the median reading and the main source satellite, for six latitude bands; plus the inferred low-cloud share and height for 30–40°S.
- `MTSAT2_ONLY_CLOUD_SHARE_BY_BAND.csv`: the same rule on MTSAT-2 alone (12 frames), a single-instrument series.
- `CROSS_CHECK_0030UTC_BY_SATELLITE.csv`: each satellite's median reading by band at 00:30 UTC, with its viewing angle.
- `cloudevo.py`, `merge3d.py`: the scripts as run. Their file paths point at the working copies.

## Known limits
- Cells are about 20 km. The maps show cloud systems, not single clouds.
- The source satellite changes between slots and across the map. Steps of 1–3 K between slots are instrument and viewing angle. Meteosat-7 reads 2.5–4 K colder than the other three at 00:30 UTC.
- Kalpana-1 reads about 1 K colder at 17:00 and 17:30 UTC than in neighbouring slots, shortly before its eclipse gap. This produces 0.5 % and 7.1 % at 33–35°S in the merged table where MTSAT-2 at 17:32 UTC gives 0 %. Those two values are an instrument effect.
- Only cloud tops are observed. Bases and thickness are unknown.
- Shares are areas of cloud. They are not probabilities.
- The low-cloud layer has not yet been compared with cloud masks from polar-orbiting satellites.
