# MH370 · Eligibility of the 28.95°S terminal state

Reconciled against the catalogue as published on 29 November 2026. [Current B2](https://mh370atlasmodel.y2kneverended.net/statements.html#b2) · [298 compatible airborne end states](../data/combined-endings/northern_closing_001937.csv)

**Finding.** The 13 November northern-closing run qualifies as a separate source under B2’s primary scientific criteria. The published 3,750-state catalogue omits this run from its named imports. Its 29.9°S northern endpoint remains accurate for that inventory. In the northern-closing run the corresponding endpoint is **28.9531°S, 99.1357°E at 00:19:37 UTC**. The model aircraft was still 7,611 m above the sea.

**A stricter selection gives a different answer.** The combined method reports a second count requiring all three centred cruise frequency residuals to lie within ±7 Hz. The Mach 0.610 flight misses at 20:41 by 0.339 Hz. Under that additional rule, the northernmost qualifying response in the closing run is **29.4385°S, 98.7331°E** at Mach 0.620. The 22:41 comparison plays no part in either decision. [Combined method](https://github.com/floydclaptonblues/MH370-Model-Atlas/blob/1f364ecfb322ea18648cebd67726f8b23f4e092a/data/combined-endings/METHOD.md) · [B2 at the reviewed revision](https://github.com/floydclaptonblues/MH370-Model-Atlas/blob/1f364ecfb322ea18648cebd67726f8b23f4e092a/src/statements_body.html#b2)

## The saved flight

The descending 19:41 arrival was `D150_M0.67_C312_T0840_C165__M0.67_C189.81`. The closing-run parent was `A09_M0.6100_CS15297.000#R0`. Both terminal responses below descend from this same powered flight.

| Check | Saved result | Eligibility |
| --- | --- | --- |
| Accepted 19:41:03 arrival | 0.408177°N, 93.691999°E, Mach 0.67, 26,532.14 kg. The upstream record gives a timing residual of −0.207 µs, a centred frequency residual of +1.279 Hz and a full physical pass. | Pass |
| Timing at 20:41:05, 21:41:27, 00:11:00 | Observed minus predicted, in order, was −0.056368, −0.0000013 and +0.0000067 µs. | All inside ±43 µs |
| Performance and fuel | The saved solution uses two left turns of 7.657° and 17.904°. It carried 641.33 kg at 00:11. Engine fuel reached the model’s APU reserve at 00:18:41.779, 47.22 s before the first final transmission. | Supported flight with engine fuel exhaustion inside the response window |
| Centred cruise frequency at those same three times | −7.338894, −5.463247 and +6.554296 Hz. | Outside the optional ±7 Hz screen at 20:41 only |
| Terminal timing at 00:19:29 | Residuals of −5.790 µs for the northernmost response and −4.666 µs for its neighbour. | Both inside ±43 µs |
| Two final transmissions | Each response has at least one compatible terminal-frequency treatment. The treatment flags were preserved at half step. | Primary terminal rule passed by both |

[Upstream arrival shard](https://github.com/floydclaptonblues/MH370-Ocean-GLORYS-Data/blob/2f6bcbbf351611e673e62d72c4996e7865331506/reports/diagnostic/NEW_BRANCHES_SCHEDULE_0011/raw/arrivals_0.jsonl.gz) · [Cruise solution checkpoint](https://github.com/floydclaptonblues/MH370-Ocean-GLORYS-Data/blob/2f6bcbbf351611e673e62d72c4996e7865331506/reports/diagnostic/POST1941_NORTHERN_CLOSING_WIDE/checkpoint/cells_w1_L0_wave03.jsonl.gz) · [Fuel-event checkpoint](https://github.com/floydclaptonblues/MH370-Ocean-GLORYS-Data/blob/2f6bcbbf351611e673e62d72c4996e7865331506/reports/diagnostic/POST1941_NORTHERN_CLOSING_WIDE/checkpoint/term_w1_L0_wave03.jsonl.gz) · [Terminal records at both epochs](https://github.com/floydclaptonblues/MH370-Ocean-GLORYS-Data/blob/2f6bcbbf351611e673e62d72c4996e7865331506/reports/diagnostic/POST1941_NORTHERN_CLOSING_WIDE/NEW_COMPATIBLE_POSITIONS.csv)

| Response on the saved flight | 00:19:37 position | Height | Frequency treatments passed | Change at half step, position / frequency |
| --- | --- | ---: | --- | --- |
| −60° bank, onset O−12 | 28.9531°S, 99.1357°E | 7,611 m | Both warm-up treatments | 0.47 m / 0.029 Hz |
| −60° bank, onset O−7 | 28.9541°S, 99.1323°E | 8,047 m | All four, including both without warm-up | 0.40 m / 0.045 Hz |

The two endpoints are approximately 350 m apart. Requiring a terminal match without warm-up moves the northern endpoint only that far. Requiring the stricter cruise-frequency screen excludes their common parent. The half-step distances measure numerical repeatability. The southern extreme of this run retained its compatibility flags but missed the 1 m repeatability criterion. Only selected extreme responses and neighbours received these numerical checks. [Half-step checks](https://github.com/floydclaptonblues/MH370-Ocean-GLORYS-Data/blob/2f6bcbbf351611e673e62d72c4996e7865331506/reports/diagnostic/POST1941_NORTHERN_CLOSING_WIDE/NUMERICAL_CHECKS.json) · [No-warm-up checks](https://github.com/floydclaptonblues/MH370-Ocean-GLORYS-Data/blob/2f6bcbbf351611e673e62d72c4996e7865331506/reports/diagnostic/POST1941_NORTHERN_CLOSING_WIDE/NUMERICAL_CHECKS_NO_WARMUP.json)

## Why the earlier northern set stops at 29.9°S

B2 imports five earlier sets (FPC, LSN, SCE, NBT and TACO), the cruise-level and long-range-cruise additions, and the 74-arrival continuation. LSN is the **12 November lower-speed northern run**. I matched all 239 of its 00:19:37 rows to the 239 LSN entries in the combined export by latitude, longitude and height, preserving multiplicity at the export’s five-decimal precision. The extreme of the 3,245-row combined export is 29.88334°S. The later continuation adds 505 responses from 32 flights with compatible endings, spanning 31.19673°S to 37.02308°S. [LSN positions](https://github.com/floydclaptonblues/MH370-Ocean-GLORYS-Data/blob/2f6bcbbf351611e673e62d72c4996e7865331506/reports/diagnostic/POST1941_BELOW_MACH065_NORTHERN/NEW_COMPATIBLE_POSITIONS.csv) · [Combined end states](https://github.com/floydclaptonblues/MH370-Model-Atlas/blob/1f364ecfb322ea18648cebd67726f8b23f4e092a/data/combined-endings/all_tested_end_states.csv) · [Continuation summary](https://drive.google.com/file/d/1bAglXcAE054XnCvZGKvQh56ZfegKcB2P/view?usp=drivesdk)

The **13 November wide-turn northern-closing run** used the same descending arrival, fuel multiplier 1.000, the same 0.55 realised-Mach floor, a climb rate of 300 ft/min and a target pressure of 331.655 hPa. All 17 input-file entries match LSN by identity and SHA-256, including the forcing, satellite and fuel-model inputs and the upstream arrival records. The numerical settings match. With the two run-directory names normalized for the comparison, 36 of the 38 recorded module hashes match. The two changed modules are the campaign driver and its local engine wrapper. The method and retry gate document the changes that matter for eligibility. [Closing provenance](https://github.com/floydclaptonblues/MH370-Ocean-GLORYS-Data/blob/2f6bcbbf351611e673e62d72c4996e7865331506/reports/diagnostic/POST1941_NORTHERN_CLOSING_WIDE/PROVENANCE.json) · [LSN provenance](https://github.com/floydclaptonblues/MH370-Ocean-GLORYS-Data/blob/2f6bcbbf351611e673e62d72c4996e7865331506/reports/diagnostic/POST1941_BELOW_MACH065_NORTHERN/PROVENANCE.json) · [Closing method and amendments](https://github.com/floydclaptonblues/MH370-Ocean-GLORYS-Data/blob/2f6bcbbf351611e673e62d72c4996e7865331506/reports/diagnostic/POST1941_NORTHERN_CLOSING_WIDE/METHOD.md) · [Retry gate](https://github.com/floydclaptonblues/MH370-Ocean-GLORYS-Data/blob/2f6bcbbf351611e673e62d72c4996e7865331506/reports/diagnostic/POST1941_NORTHERN_CLOSING_WIDE/RETRY1_GATE_RESULT.json)

The closing run searched second turns up to 32°, beyond LSN’s 16° search limit. The local lower bound on **commanded** Mach was reduced from 0.62 to 0.590. Mach 0.610 and the fitted 17.904° turn therefore lie outside the earlier search settings. The **realised** Mach floor, native performance checks and ±43 µs timing criterion continued to apply. The change in the budget stopping procedure to finish the last two Mach 0.590 cases occurred after 23 outcomes were known and changed no flight-acceptance rule. At the tested speeds Mach 0.605 and below, engine fuel remained after 00:19:37. That limits this one fuel-exhaustion family on its sampled grid. [Method](https://github.com/floydclaptonblues/MH370-Ocean-GLORYS-Data/blob/2f6bcbbf351611e673e62d72c4996e7865331506/reports/diagnostic/POST1941_NORTHERN_CLOSING_WIDE/METHOD.md) · [Original closing findings](https://github.com/floydclaptonblues/MH370-Ocean-GLORYS-Data/blob/2f6bcbbf351611e673e62d72c4996e7865331506/reports/diagnostic/POST1941_NORTHERN_CLOSING_WIDE/FINDINGS_NORTHERN_CLOSING.md)

## Counts and latitude ranges

| Inventory or selection | Compatible 00:19:37 responses | Northernmost | Southernmost |
| --- | ---: | ---: | ---: |
| Published B2, including the 74-arrival continuation | 3,750 | 29.88334°S | 37.88405°S |
| Northern closing, primary rule | 298 | 28.95312°S | 29.71601°S |
| Northern closing, additional ±7 Hz cruise screen | 176 | 29.43849°S | 29.71601°S |
| Published B2 plus the named northern-closing extension, primary rule | 4,048 | 28.95312°S | 37.88405°S |

The combined figure is the arithmetic union of these named response inventories. Their 00:19:37 latitude ranges are disjoint. The 298 are unique terminal response IDs from 19 representative flights in 11 configurations. Each response also has a separate row for 00:19:29, which is excluded from the count. No pooled coverage area or inference about the wreck position follows from that addition. [Configuration results](https://github.com/floydclaptonblues/MH370-Ocean-GLORYS-Data/blob/2f6bcbbf351611e673e62d72c4996e7865331506/reports/diagnostic/POST1941_NORTHERN_CLOSING_WIDE/CONFIGURATION_RESULTS.csv) · [Closing positions](https://github.com/floydclaptonblues/MH370-Ocean-GLORYS-Data/blob/2f6bcbbf351611e673e62d72c4996e7865331506/reports/diagnostic/POST1941_NORTHERN_CLOSING_WIDE/NEW_COMPATIBLE_POSITIONS.csv) · [B2 source](https://github.com/floydclaptonblues/MH370-Model-Atlas/blob/1f364ecfb322ea18648cebd67726f8b23f4e092a/src/statements_body.html)

## Cross-check for every closing-run parent with a compatible response

Every listed parent uses the same accepted 19:41 arrival. The maximum absolute timing residual over all 19 parents and the three cruise epochs is 41.0234 µs or less. The timings and frequencies come from the corresponding saved cruise solution. The response count is joined by parent ID to the 00:19:37 rows. All 16 compressed cruise and fuel-event shards used for these four speeds matched the SHA-256 entries in the checkpoint manifest. No flight was re-flown for this reconciliation. [Checkpoint directory](https://github.com/floydclaptonblues/MH370-Ocean-GLORYS-Data/tree/2f6bcbbf351611e673e62d72c4996e7865331506/reports/diagnostic/POST1941_NORTHERN_CLOSING_WIDE/checkpoint) · [Shard checksums](https://github.com/floydclaptonblues/MH370-Ocean-GLORYS-Data/blob/2f6bcbbf351611e673e62d72c4996e7865331506/reports/diagnostic/POST1941_NORTHERN_CLOSING_WIDE/checkpoint/CHECKSUMS.json)

| Source representative | Responses | Max absolute cruise BTO (µs) | Centred BFO at 20:41 / 21:41 / 00:11 (Hz) | Additional ±7 Hz screen |
| --- | ---: | ---: | --- | --- |
| `A09_M0.6100_CS15297.000#R0` | 14 | 0.056 | -7.339 / -5.463 / 6.554 | Outside at 20:41 |
| `A09_M0.6100_CS15343.773#R0` | 14 | 0.056 | -7.339 / -5.462 / 6.552 | Outside at 20:41 |
| `A09_M0.6100_CS15343.773#R7` | 14 | 0.875 | -7.339 / -5.462 / 6.552 | Outside at 20:41 |
| `A09_M0.6100_NC#R0` | 16 | 0.056 | -7.339 / -5.448 / 6.605 | Outside at 20:41 |
| `A09_M0.6100_NC#R5` | 16 | 0.759 | -7.339 / -5.447 / 6.604 | Outside at 20:41 |
| `A09_M0.6150_CS14397.000#R0` | 16 | 0.005 | -7.081 / -5.261 / 6.348 | Outside at 20:41 |
| `A09_M0.6150_CS15297.000#R0` | 16 | 0.005 | -7.081 / -5.250 / 6.320 | Outside at 20:41 |
| `A09_M0.6150_CS15297.000#R7` | 16 | 0.542 | -7.081 / -5.249 / 6.319 | Outside at 20:41 |
| `A09_M0.6200_CS12597.000#R0` | 18 | 41.023 | -6.816 / -4.906 / 6.067 | Pass |
| `A09_M0.6200_CS12597.000#R1` | 18 | 0.059 | -6.816 / -5.074 / 6.146 | Pass |
| `A09_M0.6200_CS13497.000#R0` | 16 | 41.023 | -6.816 / -4.906 / 6.034 | Pass |
| `A09_M0.6200_CS13497.000#R1` | 16 | 0.059 | -6.816 / -5.059 / 6.099 | Pass |
| `A09_M0.6200_CS13497.000#R2` | 16 | 0.059 | -6.816 / -5.059 / 6.099 | Pass |
| `A09_M0.6200_CS14397.000#R0` | 16 | 41.023 | -6.816 / -4.906 / 6.023 | Pass |
| `A09_M0.6200_CS14397.000#R1` | 16 | 0.059 | -6.816 / -5.054 / 6.085 | Pass |
| `A09_M0.6250_CS11697.000#R0` | 16 | 0.006 | -6.553 / -4.888 / 5.921 | Pass |
| `A09_M0.6250_CS12597.000#R0` | 14 | 0.006 | -6.553 / -4.865 / 5.844 | Pass |
| `A09_M0.6250_CS12597.000#R6` | 14 | 0.730 | -6.553 / -4.867 / 5.844 | Pass |
| `A09_M0.6250_CS13497.000#R0` | 16 | 0.006 | -6.553 / -4.852 / 5.798 | Pass |
