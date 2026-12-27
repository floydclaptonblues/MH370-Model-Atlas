# Lido and light candidate: summary tables (27 December 2026)

Everything in this folder is conditional on one supposition: that the point of light recorded by the Suomi NPP satellite at
18:55:37 UTC on 7 March 2014 was the aircraft. That is not established. The light has not been identified and cannot be told
apart from the light of a vessel. These files say what the project's models give if it was. No location is established.

| File | Contents |
|---|---|
| `CRUISE_SUMMARY_BY_CASE_AND_BRANCH.csv` | Engine flights started at the light, by fuel case (31,523 kg and 30,772 kg at the light) and branch |
| `CRUISE_FLIGHTS_CASES_1_AND_2.csv` | All 464 engine flights, one row each: which checks are met, fuel-exhaustion time and position, final-leg Mach number and level, position at 00:11 |
| `TERMINAL_BY_FLIGHT_CASE_2.csv` | For each of the 50 Case 2 flights that meet every check: responses tested, responses matching both final transmissions, their positions and heights at 00:19:37, and how the endings stop |
| `DRIFT_SITE_COMPARISON_BY_SCENARIO.csv` | Drift comparison of the two branches in both fuel cases, by scenario, site, radius, day and coastal rule (prepared by the engine operator, MewTwo; headline ranges recomputed from it for the page) |
| `DRIFT_FATES_CASE_1.csv`, `DRIFT_FATES_CASE_2.csv` | How the particles of each branch end by day 840 in each scenario |

Reading the files:

- Checks: timing within 43 microseconds at 19:41, 20:41, 21:41, 22:41 and 00:11; frequency at the four exchanges after 19:41;
  fuel exhaustion between 00:12:40 and 00:17:13 UTC. Each must hold at two step sizes. The fuel window was fixed beforehand
  from the fast model's own range; it is a comparison between two models, not a recorded fuel-exhaustion time.
- Branch: `southbound` routes reach the 7th arc near 33 S; `east-north-east` routes reach it near 15 S to 19 S.
- Drift scenarios: `A` and `B` are two entry assumptions; `flap16` and `flap20` are flaperon-class drift at 16 and 20 degrees to
  the wind, `b0` is generic debris; `h00` and `h12` are release hours. Sites: `MOT2018-01` is the flaperon at Reunion (day 508),
  `MOT2018-10` a part found on Mauritius (days 792 and 794), `MOT2018-19` a part found on Pemba (days 835 and 836); these
  are the labels used for the three finds in the drift scoring, and days count from 8 March 2014. `ENE` is the east-north-east branch.
- A particle stops at its first contact with land or the model's land mask. That is not the same as being washed ashore.
- Counts of flights, responses and particles follow how the calculations were laid out. They are not probabilities.

Not published here: the flight records themselves, the terminal response archives and the particle end points (held on the
project's own storage); residuals against the recorded satellite values; calibration constants. Case 1's terminal figures on
the page are from that run's own summary and are not in these files.
