# Depressurised-cabin test of the SDU oscillator (kept private until reviewed; released on the Atlas 19 Dec 2026, unchanged below this line). Declared before computing. Claude, 19 Dec 2026, 14:55 CST.
Question (Ryan): if the cabin was depressurised, what does the oscillator do at the 18:25 and 00:19 restarts and in between?
Model: the SDU system artifact's oscillator (v3.3 physics), the 510 settings retained against Holland's ground log-ons (seed 31, six islands).
No accident-flight value sets or selects anything. Comparisons with the 18:25 / 00:19 / cruise frequencies, if made, are exposed checks.

Scenario physics:
- With the cabin depressurised the crown's local pressure falls to the outside static pressure (ERA5 at cruise height), and the air around
  the rack cools from cabin temperature toward a floor set by the fuselage skin (outside total air temperature, TAT = SAT x (1+0.2 M^2))
  plus the rack's own heating. How far and how fast is not known: crown air is taken as a free parameter from the ERA5 TAT floor up to
  +25 C, every 10 K, and pressure from the ERA5 static pressure at FL300-FL400 up to 1013 hPa (pressurised control).
- ERA5 (engine's cache, 7-8 March 2014, 18:00-00:20 UTC, 40 S-10 N, 85-100 E): SAT and pressure at FL300-FL400 give the physical bounds.
Checks for every retained setting x crown air x pressure:
 A. Can the oven hold its set point (heater power within its limit)?
 B. Steady frequency shift of the regulated oscillator relative to 25 C / 1013 hPa (crystal leak to the case), Hz at 1646.6525 MHz.
 C. 00:19 restart after 1, 2, 3 min off: power-on to oven-ready request, offset at the request vs the cold settled value and vs the
    25 C settled value (the bias the ground station calibrated), request-minus-ack over 8 s; slow term in full / off / scaled.
 D. 18:25 restart after 20-78 min off (Holland Table II bracket): request time and offset, same references.
Report counts and ranges per island. Nothing tuned. Expectation not recorded (no prior basis).

## Addendum, 19 Dec 2026, 15:10 CST (before computing): an oven that falls behind, simulated through the night
Timeline per retained setting (every 5th of the 510: 102 settings, 17 per island):
unit settled at 25 C / 1013 hPa at 17:30; cabin depressurised at 17:30 (assumed onset); crown air then follows
T(t) = T_end + (25 - T_end) exp(-(t-17:30)/tau) and pressure is the outside static pressure; unit off for 49 min before 18:24:30
(Holland's 18:25 bracket, middle); on from 18:24:30 to 00:17:30 (heater limited, controller as in the model, so the oven may sag);
off 2 min; on again until the oven-ready request. Cases: T_end -30, -20, -10 C with tau 1 h at 250 hPa; at -30 C also tau 0.5 h and 2 h,
and 200 hPa. Slow term after each power-on in full and off.
Reported per island: how far the oven sags below its set point; the oscillator's change from 19:41 to 00:11 (diagnostic: the cruise
frequencies were fitted with a constant offset); the time from the 00:19-type power-on to the request; and the frequency at the request
and 8 s later relative to the 00:11 value (exposed check against the glide question: a glide needs about -180 to -270 Hz).
Fixed and not searched: case heat path, 40 W electronics heat, convection exponent. Nothing tuned.
