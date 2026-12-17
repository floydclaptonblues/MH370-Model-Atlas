MH370 timing arcs
MH370 Model Atlas

FILES
  MH370_timing_arcs.csv              coordinates, one row per point
  MH370_timing_arcs_line_index.csv   what each line_id is
  MH370_timing_arcs.kml              the same lines for Google Earth, in five folders
  Built by scripts/build_timing_arcs.py in the Atlas repository, from files in that repository only.

WHAT A LINE IS
  A handshake's timing value gives the distance between the aircraft and the satellite. A line is
  the set of points consistent with that distance for a stated aircraft altitude. It is not a
  flight path and not an impact location. Each line is a closed ring around the point under the
  satellite, sampled every half degree of bearing (721 points).

HOW THE LINES ARE COMPUTED
  Inmarsat's published relation (Ashton et al., "The Search for MH370", Journal of Navigation, 2014):
      aircraft-satellite two-way time = timing value - bias - 2 x (satellite to Perth) / c
  with bias -495,679 microseconds; the satellite's position interpolated to the second of the
  transmission from the published state table (Table 4), using its tabulated velocities; the Perth
  ground station at (-2368.8, 4881.1, -3342.0) km, Earth-centred Earth-fixed; and the WGS84
  ellipsoid, with altitude measured above it. A line is where the predicted and logged times
  agree. Nothing is fitted. This is the calculation the Atlas flight engine applies to each
  modelled aircraft position; the engine accepts a position within 43 microseconds.

THE SETS
  A  Arcs 1 to 7 (18:25:27, 19:41:03, 20:41:05, 21:41:27, 22:41:22, 00:11:00, 00:19:29), each at
     sea level, 10,000 m and 40,000 ft. The 22:41 line is drawn from the published value; that
     measurement is withheld from the fitting of flights in this project and used only as a check.
  P  The three handshakes before the diversion (16:42:32, 16:55:53, 17:07:19), same altitudes.
  B  The 7th arc at 40,000 ft with the timing lengthened by 20 and by 40 microseconds.
  C  The 7th arc at 40,000 ft under two simplifications, for comparison only: the satellite drawn
     at its nominal position, and a spherical Earth. The engine uses neither.
  E  The published reference 7th arc held by the Atlas, captioned as 40,000 ft.

CHECKS
  Published reference arc against the line computed here at 40,000 ft: 3.9 km farther from the
    satellite on average (3.8 to 3.9 km along its 200 points). Adding 20 microseconds to the
    timing brings the computed line onto it (within 0.09 km).
  Altitude: sea level to 40,000 ft moves the first arc by 16.2 km and the 7th arc by 9.8 km.
  Perth vector: with the nominal satellite position stated in the DSTG book it gives a nominal
    round-trip delay of 499962.5 microseconds; the book states 499,962.
  The DSTG book's nominal delay and channel term (499,962 and 4,283) differ by 495,679 microseconds,
    the magnitude of Inmarsat's bias. The signs in the book's printed equation do not establish
    that the two calibrations are the same. The lines here use Inmarsat's bias directly.
  The 16:42:32 line at sea level passes 9.1 km from Kuala Lumpur International Airport, where
    the aircraft had just taken off. A consistency check, not a calibration.

LIMITS
  Timing only. The lines say nothing about frequency (Doppler), speed, fuel or where along a
  line the aircraft was. The log-on requests at 18:25:27 and 00:19:29 include Inmarsat's fixed
  4,600 microsecond correction. Transmissions at 18:25:34 and 00:19:37 are not drawn.

SOURCES
  Ashton, Shuster Bruce, Colledge and Dickinson, "The Search for MH370", Journal of Navigation, 2014.
  Davey, Gordon, Holland, Rutten and Williams, "Bayesian Methods in the Search for MH370", Springer, 2016.
