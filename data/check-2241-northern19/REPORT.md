# Northern-closing 19 flights: 22:41 consistency check

**Completed 1 December 2026. Withheld-measurement consistency check with disclosed prior exposure.**

## Finding

**None of the 19 saved northern-closing representatives meets the declared ±43 µs timing band at 22:41:22. All 19 meet the ±7 Hz centred frequency diagnostic.** These outcomes agree at 15 s and 7.5 s integration steps. All 19 identities are retained; nothing was refitted or removed.

The full-step timing residuals are **−98.780074 to −74.105454 µs**. Their magnitudes exceed the band by **31.105454–55.780074 µs**, equivalent to **4.662590–8.361223 km of one-way satellite slant range beyond the band**. The complete residual magnitudes correspond to 11.108128–14.806761 km. These are range discrepancies, not surface distances from the arc or proposed corrections to a crash position.

The full-step centred frequency residuals are **−0.155514 to +0.124495 Hz**. Thus, the frequency agrees closely while the timing fails the project's declared rule. Frequency agreement alone does not make these complete trajectories compatible with this contact.

| Mach | Flights | Timing within ±43 µs | Frequency within ±7 Hz | Timing residual range, µs |
|---|---:|---:|---:|---:|
| 0.610 | 5 | 0 | 5 | −92.133425 to −87.551586 |
| 0.615 | 3 | 0 | 3 | −86.903644 to −83.525363 |
| 0.620 | 7 | 0 | 7 | −98.780074 to −79.561301 |
| 0.625 | 4 | 0 | 4 | −84.969781 to −74.105454 |

Of these flights, **11** (Mach 0.620/0.625) passed all three saved cruise-frequency bands at 20:41, 21:41 and 00:11; all 11 fail the new timing check. The other **eight** (Mach 0.610/0.615) were already outside at least one cruise-frequency band; they also fail the new timing check. All 19 had compatible final-transmission responses in the source run. That historical terminal-response result is preserved.

## Reproduction and numerical agreement

All **19 full-step replays exactly reproduced the saved scientific records** under the original comparator, excluding its original non-scientific/cached fields and the separately sealed target epoch. Halving the step changed **zero timing decisions and zero frequency decisions across 57 cruise-contact checks**, with no support/status changes.

The largest absolute full/half differences at 22:41 are **0.000144713 µs** in timing and **0.000000546983 Hz** in frequency. Both are below the original limits of **0.1 µs** and **0.01 Hz**. There are no unresolved or boundary-sensitive cases. An independent arithmetic implementation reproduced all 19 Stage B rows, every decision label and the summary counts exactly.

The original dependency versions and source hashes were restored. An inherited CPU-dispatch setting initially caused last-digit reproduction differences in an open-contact control. Restoring the default dispatch reproduced the records exactly. The earlier setup/control attempts remain in the private audit; none formed a new target prediction. No scientific equation, command, threshold or population was changed to obtain agreement.

## Comparison with the earlier 266 and 89

The 19 northern flights are at **28.074925–28.840603°S at 00:11**. These are aircraft positions at that contact, not seventh-arc crossings or impact coordinates.

The table gives **flights meeting the 22:41 timing band / flights in the latitude band**. Bands use degrees south with a lower-inclusive, upper-exclusive boundary. Empty cohorts are shown as “—”.

| Latitude at 00:11 | Original 266 | Continuation 89 | Northern 19 |
|---|---:|---:|---:|
| 27–29°S | — | 0 / 12 | 0 / 19 |
| 29–30°S | — | 4 / 4 | — |
| 30–32°S | 73 / 124 | 20 / 28 | — |
| 32–34°S | — | 36 / 39 | — |
| 34–35°S | 129 / 129 | — | — |
| 35–37°S | 13 / 13 | 6 / 6 | — |
| All | 215 / 266 | 66 / 89 | 0 / 19 |

The 12 earlier continuation flights in 27–29°S had timing residuals of −92.912037 to −70.331547 µs. The new 19 show the same sign and a similar scale of mismatch. This describes the saved model families tested; it does not exclude every possible northern trajectory or define a geographic exclusion boundary. The cohorts are related model candidates, not independent samples or probabilities. No long-range-cruise cohort is included in this requested 266/89 comparison.

## Frozen procedure and exposure

The population was fixed before replay: **19 representatives, 11 configurations and 298 compatible terminal responses** from `POST1941_NORTHERN_CLOSING_WIDE`, following the B2 eligibility reconciliation. The original `CHECK_2241_CRUISE_266` numerical, timing and frequency rules were preserved. The target was evaluated once for each flight and step: **38 stored predictions, zero lost target evaluations and zero target-guard violations**. Codex verified the seal and wrote the release before Stage B read the pinned event table. Stage B and the independent verifier performed arithmetic only.

Before this task, there was **no recorded 22:41 comparison for these 19 flights**. Their original native histories did contain prediction fields with the target residual marked `SEALED`. Earlier 266/89 results and Claude's expectation were already known. During preparation, a source-code display exposed the embedded target timing observation before Stage A. The incident is logged; the target frequency observation and northern target predictions/residuals were not inspected then. The inherited engine also loads observation arrays before applying its target-access guard. Accordingly, this is **not blind validation**. Population, commands and scientific rules were not altered in response to this exposure.

All delivered numerical results are residuals, differences, states or counts. Neither observations nor absolute predictions are included. Seven hertz and 43 microseconds are the project's declared bands.

## Reading the files

`northern19_2241_comparison.csv` contains every identity, its 00:11 latitude, both-step residuals, excess beyond the timing band in µs and km, numerical checks and decisions. `cruise_contact_checks_57.csv` records saved/full/half decisions at the three open contacts. The reproduction and support tables document the corresponding checks. Group tables separate Mach, the saved cruise-frequency screen and the historical latitude cohorts. The original 355-flight comparison baseline is included unchanged. The independent arithmetic table, population manifest, exposure log and provenance table complete the audit trail.

Timing residual means **observed minus predicted**. Frequency columns labelled centred use the original calibration convention. The per-flight `half_minus_full_*_residual` columns describe residual differences; the independent arithmetic table's `*_half_minus_full` columns describe prediction differences, which have the opposite sign. Their absolute magnitudes agree. Kilometre excess uses `max(0, abs(residual_us) − 43) × 299792458 / (2e9)`.

Population CSV SHA-256: `beece5e43e45d2b4101abb5fd2087ba68257d6a67a0bd667868872cbfc03e26c`.

Stage A seal SHA-256: `42b5da93fe20b953e3b914e19c994c4e3a8f865aa81eb31088b9d387bd92c55c`.

Source identities and component hashes are in `provenance.csv`; file hashes are in `package_manifest.csv`.
