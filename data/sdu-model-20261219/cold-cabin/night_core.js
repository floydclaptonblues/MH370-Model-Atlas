// Depressurised-cabin night timeline: same physics, integrator and time steps as Dots' cold-cabin grid (grid.js),
// which reproduces the archived night.js rows byte for byte. Before onset the unit sits at 25 °C and 1013.25 hPa;
// from onset the cabin is at pressure pr and the air decays toward Tend with time constant tau.
// E = {DEFAULTS, settled, integrate, crystalPpb}; q = one retained setting; o = scenario inputs.
function nightCase(E, q, o) {
  const { DEFAULTS: D, settled, integrate, crystalPpb } = E;
  const T = (h, m, s = 0) => h * 3600 + m * 60 + s;
  const p = { ...D, ...q, case_to_air_k_per_w: o.caseK, electronics_dissipation_w: o.elec, convection_pressure_exponent: o.conv };
  const t0 = o.onset, tOn1 = T(18, 24, 30), tOff1 = tOn1 - o.early * 60, tOn2 = T(24, 19, 30), tOff2 = tOn2 - o.late * 60;
  const marks = [T(19, 41, 3), T(24, 11, 0)];
  const Cx = p.crystal_heat_capacity_j_per_k, Co = p.oven_heat_capacity_j_per_k;
  const tauX = Cx / (1 / p.crystal_to_oven_k_per_w + 1 / p.crystal_to_case_k_per_w),
        tauO = Co / (1 / p.oven_to_case_k_per_w + 1 / p.crystal_to_oven_k_per_w + p.ctrl_kp_w_per_k);
  const hOn = Math.min(1, 0.4 * Math.min(tauX, tauO)), hOff = Math.min(20, 0.4 * tauX);
  const st = settled(25, 1013.25, p);
  if (!st.ok) return { bad: st.Ph < 0 ? "cool" : "limit" };
  let t = Math.min(t0, tOff1), s = { s: st.s.slice(), integ: st.Ph }, minTo = 1e9;
  const air = x => x < t0 ? 25 : o.Tend + (25 - o.Tend) * Math.exp(-(x - t0) / (o.tau * 3600));
  const press = x => x < t0 ? 1013.25 : o.pr;
  const step = (dt, on, ta, pp, h) => { const sv = p.step_s; p.step_s = h; s = integrate(s, dt, on, ta, pp, p); p.step_s = sv; };
  const adv = (to, on, h) => { while (t < to - 1e-9) { const d = Math.min(30, to - t, t < t0 ? t0 - t : Infinity); step(d, on, air(t + d / 2), press(t + d / 2), h); t += d; if (on && t > tOn1 + 600) minTo = Math.min(minTo, s.s[0]); } };
  const amp = d => o.slow === "off" ? 0 : o.slow === "scaled" ? p.slow_mode_ppb * (1 - Math.exp(-d / p.slow_mode_tau_s)) : p.slow_mode_ppb;
  const hz = (tx, age, a) => (crystalPpb(tx, p) + (a ? a * Math.exp(-age / p.slow_mode_tau_s) : 0)) * 1e-9 * p.carrier_hz;
  adv(tOff1, true, hOn); adv(tOn1, false, hOff); s.integ = 0;
  const tx = marks.map(tm => { adv(tm, true, hOn); return s.s[1]; });
  adv(tOff2, true, hOn); const sagPre = p.oven_setpoint_c - s.s[0];
  adv(tOn2, false, hOff); s.integ = 0;
  let req = -1, txReq, txAck;
  for (let i = 0; i <= 1200; i++) {
    if (req < 0 && i >= p.boot_s && s.s[0] >= p.oven_setpoint_c - p.oven_ready_band_c) { req = i; txReq = s.s[1]; }
    if (req >= 0 && i >= req + 8) { txAck = s.s[1]; break; }
    step(1, true, air(t), press(t), hOn); t++;
  }
  const a = amp(o.early * 60), al = amp(o.late * 60), x0 = hz(tx[0], marks[0] - tOn1, a), x1 = hz(tx[1], marks[1] - tOn1, a);
  return { sag: p.oven_setpoint_c - minTo, sagPre, drift: x1 - x0, req,
    atReq: req >= 0 ? hz(txReq, req, al) - x1 : NaN, atAck: txAck === undefined ? NaN : hz(txAck, req + 8, al) - x1 };
}
if (typeof module !== "undefined") module.exports = { nightCase };
