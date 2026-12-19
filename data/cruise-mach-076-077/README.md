# Cruise flights at Mach 0.76 and 0.77

Computed 9–10 December 2026 with the cruise catalogue's runner (revision `2a016b1294fa`),
acceptance checks and tolerances unchanged.

- `flights_27.csv`: one row for each of the 27 accepted flights. Cruise speed and level, the
  two turns, saved airborne position and engine fuel at 00:11 UTC, the time and position at
  which engine fuel ends, the largest timing residual at the three accepting contacts, the
  22:41 timing and centred frequency residuals, and, for the nine flights carried through
  the final transmissions, the number of compatible sampled descents and the range of their
  airborne positions and heights at 00:19:37 UTC.
- `positions_0011.png`: the 00:11 positions beside the original catalogue's southern flights.
- `build_public_extract.py`: the script that compiled the two files above from the run's
  result tables. It computes no flight.

Residuals are measurement minus model. No measured value is included. Positions are those
of an airborne model aircraft and are not impact positions. The run's own source tables
are in `data/cruise-production-108/sources-mach-076-077/`, from which the Flight Dynamics
Lab compiles these flights together with the 266 of the 16 November run.
- `replot_positions_20261218.py`: redraws `positions_0011.png` with the 7th arc from the Atlas timing-arc file (40,000 ft line, engine geometry), replacing a circle withdrawn on 18 December 2026 (see the Archive of Attempts).
