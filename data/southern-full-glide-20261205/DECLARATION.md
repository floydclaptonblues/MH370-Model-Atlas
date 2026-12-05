# Terminal scenarios for the southern constant-speed cruise group — declared before computing
Written 5 December 2026. Records and kinematics only; no satellite prediction is made and no flight is re-flown.

Flights: the 921 saved end-of-flight states of the cruise catalogue south of 34.15 S (set CRUISE108 in
data/combined-endings/all_tested_end_states.csv), each at 00:19:37 UTC with its stored height, descent rate and track.

Scenarios (same constants as the reach maps of 30 November: 2.5 g pull-out, still-air glide 17:1, airspeed at most 221 m/s):
A. No recovery. The descent continues at the stored rate. Time to the sea = height / descent rate; the horizontal
   distance is at most 221 m/s x that time, along the stored track (upper bound).
B. Recovery at 00:19:37, straight ahead on the stored track, eight-minute limit, ERA5 winds (as computed 30 November).
C. Recovery at 00:19:37, any direction, eight-minute limit (disc about the wind-shifted centre).
D. Recovery at 00:19:37, glide to the sea with no time limit: air distance 17 x (height - pull-out loss).
   D1 straight ahead on the stored track; D2 any direction. Glide airspeed taken as 150 m/s to give a duration
   (assumption). Wind displacement = the 30 November eight-minute displacement x duration / 480 s (approximation,
   not a new wind integration).
Reported for each: latitude and longitude range, distance from the seventh arc (ring 44.4701 deg about 0.5345 N,
64.4641 E; positive = outside), share inside the documented 2014-17 deep-tow footprint (simplified outline held in
the site repository), and share inside the inner strip read from the tracking map (64-85 km inside the arc,
33.3-35.6 S; approximate). No scenario is favoured. These are not probabilities.
