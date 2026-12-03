'use strict';

// Display-only checks against the pinned retained dataset. No physics or SATCOM.
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const Core = require('../src/mathball_playback.js');
const raw = JSON.parse(readFileSync(path.join(__dirname, '../data/mathball-playback/six-histories.json'), 'utf8'));
const data = Core.normalizeDataset(raw);
const copy = () => JSON.parse(JSON.stringify(raw));
const near = (actual, expected, message) => {
  const tolerance = 1e-10 * Math.max(1, Math.abs(expected));
  assert.ok(Math.abs(actual - expected) <= tolerance, `${message}: ${actual} vs ${expected}`);
};
const expected = [
  ['C190_J1', 'U_T0720_M0.75_C190_TM0.67_J1', 4034, 929, 87448.79145039571],
  ['C190_J2', 'U_T0720_M0.75_C190_TM0.67_J2', 4035, 943, 87448.79789556528],
  ['C191_J1', 'U_T0600_M0.75_C191_TM0.67_J1', 4037, 944, 87453.71007626821],
  ['C191_J2', 'U_T0600_M0.75_C191_TM0.67_J2', 4038, 946, 87453.83282521465],
  ['C192_J1', 'U_T0600_M0.75_C192_TM0.67_J1', 4038, 932, 87452.95112060655],
  ['C192_J2', 'U_T0600_M0.75_C192_TM0.67_J2', 4035, 931, 87453.00283000227],
];

test('the display contains exactly the six pinned individual histories and their saved clocks', () => {
  assert.equal(data.time_origin_utc, '2014-03-07T00:00:00Z');
  assert.equal(data.origin, Date.UTC(2014, 2, 7));
  assert.equal(data.source.commit, '95d1b5a3766d2d7afdb20c22d63015cbfb7415d5');
  assert.equal(data.source.archive.sha256, '3d3e5c3e0a4768c29abbed5baa3720cdf58fd0317a2420c068558a69eb8fe0ed');
  assert.equal(data.flights.length, expected.length);
  assert.equal(data.flights.reduce((n, f) => n + f.source_row_count, 0), 24217);
  assert.equal(data.flights.reduce((n, f) => n + f.points.length, 0), 5625);
  data.flights.forEach((flight, i) => {
    const [id, caseId, sourceRows, displayedRows, finalTime] = expected[i];
    assert.equal(flight.id, id);
    assert.equal(flight.case_id, caseId);
    assert.equal(flight.source_date, '2026-11-10');
    assert.equal(flight.source_row_count, sourceRows);
    assert.equal(flight.points.length, displayedRows);
    assert.equal(flight.points[0].t, 66132);
    assert.equal(flight.points.at(-1).t, finalTime);
    assert.equal(flight.source_csv_data_row_numbers.length, displayedRows);
    assert.ok(new Set(flight.source_csv_data_row_numbers).size === displayedRows);
    for (let j = 1; j < flight.points.length; j++) {
      const gap = flight.points[j].t - flight.points[j - 1].t;
      assert.ok(gap > 0 && gap <= 30.00000001, `${id}: invalid stored-state gap`);
    }
  });
});

test('sampling any exact retained time returns that same flight state without changing its values', () => {
  for (const flight of data.flights) {
    flight.points.forEach((saved, i) => {
      const sampled = Core.sampleAt(flight.points, saved.t);
      assert.equal(sampled.exact, true);
      assert.equal(sampled.lower, i);
      assert.equal(sampled.upper, i);
      for (const key of data.columns) {
        assert.equal(sampled[key], saved[key], `${flight.id} row ${i}: ${key}`);
      }
    });
  }
});

test('a midpoint is display interpolation between the two adjacent states of the selected flight', () => {
  for (const flight of data.flights) {
    const i = Math.floor(flight.points.length / 2);
    const a = flight.points[i], b = flight.points[i + 1];
    const sampled = Core.sampleAt(flight.points, (a.t + b.t) / 2);
    assert.equal(sampled.exact, false);
    assert.equal(sampled.lower, i);
    assert.equal(sampled.upper, i + 1);
    for (const key of ['lat', 'lon', 'alt_m', 'mach', 'fuel_kg', 'bank_deg']) {
      near(sampled[key], (a[key] + b[key]) / 2, `${flight.id} midpoint ${key}`);
    }
  }
});

test('missing values remain null when either interpolation endpoint lacks them', () => {
  const flight = data.flights[0];
  const pair = flight.points.findIndex((p, i) => i < flight.points.length - 1 && p.speed_kt === null && flight.points[i + 1].speed_kt === null);
  assert.ok(pair >= 0, 'The real dataset should expose its sparse ground-speed field');
  const a = flight.points[pair], b = flight.points[pair + 1];
  assert.equal(Core.sampleAt(flight.points, (a.t + b.t) / 2).speed_kt, null);

  const template = { lat: 0, lon: 95, alt_m: 8000, mach: 0.67, fuel_kg: 100, bank_deg: 0,
                     speed_kt: 400, tas_kt: 390, track_deg: 170, up_mps: 0 };
  for (const field of ['mach', 'fuel_kg', 'bank_deg', 'speed_kt', 'tas_kt', 'track_deg', 'up_mps']) {
    for (const missingSide of [0, 1]) {
      const points = [{ ...template, t: 0 }, { ...template, t: 10 }];
      points[missingSide][field] = null;
      assert.equal(Core.sampleAt(points, 5)[field], null, `${field}, missing endpoint ${missingSide}`);
      assert.equal(Core.sampleAt(points, points[missingSide].t)[field], null);
    }
  }
});

test('track interpolation crosses north by the short circular path', () => {
  const a = { t: 0, lat: 0, lon: 95, alt_m: 8000, track_deg: 359 };
  const b = { t: 10, lat: 0, lon: 95, alt_m: 8000, track_deg: 1 };
  assert.equal(Core.sampleAt([a, b], 5).track_deg, 0);
  assert.equal(Core.sampleAt([{ ...a, track_deg: 1 }, { ...b, track_deg: 359 }], 5).track_deg, 0);
  near(Core.sampleAt([a, b], 2.5).track_deg, 359.5, 'Quarter-circle sample');
  near(Core.sampleAt([a, b], 7.5).track_deg, 0.5, 'Three-quarter-circle sample');
});

test('the displayed UTC clock and date cross midnight without resetting the saved flight clock', () => {
  assert.deepEqual(Core.utcAt(data.origin, 66132), { clock: '18:22:12', date: '7 March 2014' });
  assert.deepEqual(Core.utcAt(data.origin, 86399), { clock: '23:59:59', date: '7 March 2014' });
  assert.deepEqual(Core.utcAt(data.origin, 86400), { clock: '00:00:00', date: '8 March 2014' });
  assert.deepEqual(Core.utcAt(data.origin, 87060), { clock: '00:11:00', date: '8 March 2014' });
  assert.deepEqual(Core.utcAt(data.origin, data.flights[0].points.at(-1).t), { clock: '00:17:29', date: '8 March 2014' });
});

test('playback clamps to the saved endpoints and its final state stays airborne before arc seven', () => {
  for (const flight of data.flights) {
    const first = flight.points[0], last = flight.points.at(-1);
    const before = Core.sampleAt(flight.points, first.t - 3600);
    const after = Core.sampleAt(flight.points, last.t + 3600);
    for (const key of data.columns) {
      assert.equal(before[key], first[key]);
      assert.equal(after[key], last[key]);
    }
    assert.equal(flight.end_kind, 'saved_engine_fuel_exhaustion');
    assert.ok(last.t < 87569, 'Powered sequence must stop before the 00:19:29 transmission');
    assert.ok(last.alt_m > 8800 && last.alt_m < 8850, 'Final saved state is about 8.83 km high');
    assert.equal(last.fuel_kg, 6.80388555, 'APU reserve must not be replaced by zero');
    const phase = Core.phaseAt(flight, last.t);
    assert.match(phase.text, /still airborne/i);
    assert.match(phase.title, /end of the saved powered history/i);
  }
});

test('missing or duplicate history identities and malformed chronology are rejected', () => {
  for (const id of [null, '']) {
    const broken = copy(); broken.flights[0].id = id;
    assert.throws(() => Core.normalizeDataset(broken), /identity/i);
  }
  const duplicate = copy(); duplicate.flights[1].id = duplicate.flights[0].id;
  assert.throws(() => Core.normalizeDataset(duplicate), /identity/i);
  const t = raw.columns.indexOf('t');
  for (const delta of [0, -1]) {
    const broken = copy();
    broken.flights[0].points[1][t] = broken.flights[0].points[0][t] + delta;
    assert.throws(() => Core.normalizeDataset(broken), /timestamps must increase/i);
  }
  const missingTime = copy(); missingTime.flights[0].points[0][t] = null;
  assert.throws(() => Core.normalizeDataset(missingTime), /timestamp is missing/i);
  const badRow = copy(); badRow.flights[0].points[0].pop();
  assert.throws(() => Core.normalizeDataset(badRow), /saved-state row/i);
});
