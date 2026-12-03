/* Saved-state flight renderer. Geometry is display-only: no flight integration,
   satellite prediction, interpolation of acceptance decisions, or new endpoint. */
(function (global) {
  'use strict';

  const DEG = Math.PI / 180;
  const KM_PER_DEG = 6371 * DEG;
  const HEIGHT_SCALE = 40;
  const DEFAULT_YAW = -0.95;
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const finite = x => typeof x === 'number' && Number.isFinite(x);
  const lerp = (a, b, f) => a + (b - a) * f;
  const COLORS = {
    ink: '#ecf2f4', muted: '#a8bfca', grid: 'rgba(145,186,205,.22)',
    future: '#8199ac', trail: '#7acbf5', ball: '#ffd080', ground: '#59778b',
    contact: '#dfd5ff', border: '#4a697b'
  };

  function clock(t) {
    const v = ((Math.round(t) % 86400) + 86400) % 86400;
    return String(Math.floor(v / 3600)).padStart(2, '0') + ':' +
      String(Math.floor(v / 60) % 60).padStart(2, '0') + ':' +
      String(v % 60).padStart(2, '0');
  }
  function compass(v, positive, negative) {
    return Math.abs(v).toFixed(Math.abs(v) < 10 ? 1 : 0) + '°' + (v < 0 ? negative : positive);
  }
  function tickStep(span, count) {
    const raw = Math.max(span / count, 0.001);
    const base = 10 ** Math.floor(Math.log10(raw));
    const n = raw / base;
    return (n <= 1 ? 1 : n <= 2 ? 2 : n <= 5 ? 5 : 10) * base;
  }
  function sample(points, time) {
    if (!points.length) return null;
    if (points.length === 1 || time <= points[0].t) return { ...points[0], index: 0 };
    const last = points.length - 1;
    if (time >= points[last].t) return { ...points[last], index: last };
    let lo = 0, hi = last;
    while (hi - lo > 1) {
      const m = (lo + hi) >> 1;
      if (points[m].t <= time) lo = m; else hi = m;
    }
    const a = points[lo], b = points[hi];
    const f = b.t > a.t ? (time - a.t) / (b.t - a.t) : 0;
    const out = { ...a, t: time, index: lo };
    ['lat', 'lon', 'alt_m', 'speed_kt', 'fuel_kg', 'mach'].forEach(k => {
      out[k] = finite(a[k]) && finite(b[k]) ? lerp(a[k], b[k], f) : null;
    });
    return out;
  }

  class MathBallScene {
    constructor(canvas) {
      if (!canvas || typeof canvas.getContext !== 'function') throw new TypeError('MathBallScene needs a canvas.');
      this.canvas = canvas;
      this.ctx = canvas.getContext('2d', { alpha: false });
      if (!this.ctx) throw new Error('The browser could not create the flight canvas.');
      this.flight = null;
      this.points = [];
      this.contacts = [];
      this.time = 0;
      this.view = 'oblique';
      this.yaw = DEFAULT_YAW;
      this.pitch = 0.64;
      this.width = 800;
      this.height = 420;
      this._frame = 0;
      this._dead = false;
      this._events = [];
      this._drag = null;
      this._labels = [];
      this._oldTouchAction = canvas.style.touchAction;
      this._oldCursor = canvas.style.cursor;
      canvas.style.touchAction = 'pan-y';
      canvas.style.cursor = 'grab';
      if (!canvas.hasAttribute('tabindex')) canvas.tabIndex = 0;
      this._bind();
      this._resizeObserver = typeof ResizeObserver === 'function' ? new ResizeObserver(() => this.resize()) : null;
      this._resizeObserver?.observe(canvas);
      this.resize();
    }

    _listen(target, name, fn, options) {
      target.addEventListener(name, fn, options);
      this._events.push([target, name, fn, options]);
    }

    _bind() {
      const c = this.canvas;
      this._listen(c, 'pointerdown', e => {
        if (this.view !== 'oblique' || (e.button !== 0 && e.pointerType !== 'touch')) return;
        this._drag = { id: e.pointerId, x: e.clientX, y: e.clientY, touch: e.pointerType === 'touch' };
        c.focus({ preventScroll: true });
        c.setPointerCapture?.(e.pointerId);
        c.style.cursor = 'grabbing';
      });
      this._listen(c, 'pointermove', e => {
        const d = this._drag;
        if (!d || d.id !== e.pointerId) return;
        this.yaw += (e.clientX - d.x) * 0.007;
        if (!d.touch) this.pitch = clamp(this.pitch + (e.clientY - d.y) * 0.005, 0.24, 1.28);
        d.x = e.clientX; d.y = e.clientY;
        this._requestDraw();
      });
      const release = e => {
        if (this._drag?.id !== e.pointerId) return;
        this._drag = null;
        try { c.releasePointerCapture?.(e.pointerId); } catch (_) { /* Pointer can already be released. */ }
        c.style.cursor = this.view === 'oblique' ? 'grab' : 'default';
      };
      this._listen(c, 'pointerup', release);
      this._listen(c, 'pointercancel', release);
      this._listen(c, 'lostpointercapture', release);
      this._listen(c, 'keydown', e => {
        if (e.key === 'Home') { e.preventDefault(); this.resetView(); return; }
        if (this.view !== 'oblique') return;
        if (e.key === 'ArrowLeft') this.yaw -= 0.12;
        else if (e.key === 'ArrowRight') this.yaw += 0.12;
        else if (e.key === 'ArrowUp') this.pitch = clamp(this.pitch + 0.08, 0.24, 1.28);
        else if (e.key === 'ArrowDown') this.pitch = clamp(this.pitch - 0.08, 0.24, 1.28);
        else return;
        e.preventDefault(); this._requestDraw();
      });
      if (!this._resizeObserver) this._listen(global, 'resize', () => this.resize());
    }

    resize() {
      if (this._dead) return;
      const box = this.canvas.getBoundingClientRect();
      this.width = Math.max(260, box.width || this.canvas.clientWidth || 800);
      this.height = Math.max(260, box.height || this.canvas.clientHeight || 420);
      const ratio = Math.min(2, Math.max(1, global.devicePixelRatio || 1));
      const w = Math.round(this.width * ratio), h = Math.round(this.height * ratio);
      if (this.canvas.width !== w) this.canvas.width = w;
      if (this.canvas.height !== h) this.canvas.height = h;
      this.ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
      this._requestDraw();
    }

    setFlight(flight) {
      this.flight = flight || null;
      this.points = (flight?.points || []).filter(p => p && ['t', 'lat', 'lon', 'alt_m'].every(k => finite(p[k])))
        .map(p => ({ ...p })).sort((a, b) => a.t - b.t);
      this.contacts = (flight?.contacts || []).filter(p => p && finite(p.t) && typeof p.label === 'string');
      if (this.points.length) {
        const p = this.points;
        const lat = p.map(q => q.lat), lon = p.map(q => q.lon);
        let minLat = Math.min(...lat), maxLat = Math.max(...lat), minLon = Math.min(...lon), maxLon = Math.max(...lon);
        const latSpan = Math.max(1, maxLat - minLat), lonSpan = Math.max(1, maxLon - minLon);
        minLat -= latSpan * .10; maxLat += latSpan * .10;
        minLon -= Math.max(1.5, lonSpan * .22); maxLon += Math.max(1.5, lonSpan * .22);
        this.bounds = { minLat, maxLat, minLon, maxLon };
        this.lat0 = (minLat + maxLat) / 2; this.lon0 = (minLon + maxLon) / 2;
        this.time = p[0].t;
      } else this.bounds = null;
      this._requestDraw();
    }

    setTime(time) {
      if (finite(time) && this.points.length) this.time = clamp(time, this.points[0].t, this.points[this.points.length - 1].t);
      this._requestDraw();
    }

    setView(view) {
      if (!['oblique', 'map', 'profile'].includes(view)) return;
      this.view = view;
      this._drag = null;
      this.canvas.style.cursor = view === 'oblique' ? 'grab' : 'default';
      this._requestDraw();
    }

    resetView() {
      this.yaw = DEFAULT_YAW; this.pitch = 0.64;
      this._requestDraw();
    }

    _requestDraw() {
      if (this._frame || this._dead) return;
      this._frame = global.requestAnimationFrame(() => { this._frame = 0; if (!this._dead) this._draw(); });
    }

    _world(p, flat) {
      return [(p.lon - this.lon0) * KM_PER_DEG * Math.cos(this.lat0 * DEG),
        (p.lat - this.lat0) * KM_PER_DEG, flat ? 0 : p.alt_m / 1000 * HEIGHT_SCALE];
    }

    _raw(p) {
      if (this.view === 'map') return [p[0], -p[1]];
      const x = p[0] * Math.cos(this.yaw) - p[1] * Math.sin(this.yaw);
      const y = p[0] * Math.sin(this.yaw) + p[1] * Math.cos(this.yaw);
      return [x, -y * Math.sin(this.pitch) - p[2] * Math.cos(this.pitch)];
    }

    _projection() {
      const b = this.bounds;
      this.corners = [
        { lat: b.minLat, lon: b.minLon, alt_m: 0 }, { lat: b.minLat, lon: b.maxLon, alt_m: 0 },
        { lat: b.maxLat, lon: b.maxLon, alt_m: 0 }, { lat: b.maxLat, lon: b.minLon, alt_m: 0 }
      ];
      const all = this.corners.concat(this.points).map(p => this._raw(this._world(p)));
      const xs = all.map(p => p[0]), ys = all.map(p => p[1]);
      const minX = Math.min(...xs), maxX = Math.max(...xs), minY = Math.min(...ys), maxY = Math.max(...ys);
      const padX = this.width < 500 ? 28 : 54, top = 70, bottom = 60;
      const scale = Math.min((this.width - padX * 2) / Math.max(1, maxX - minX),
        (this.height - top - bottom) / Math.max(1, maxY - minY));
      const ox = this.width / 2 - (minX + maxX) / 2 * scale;
      const oy = top + (this.height - top - bottom) / 2 - (minY + maxY) / 2 * scale;
      return (p, flat) => { const q = this._raw(this._world(p, flat)); return [ox + q[0] * scale, oy + q[1] * scale]; };
    }

    _path(points, stroke, width, dash) {
      if (!points.length) return;
      const c = this.ctx;
      c.beginPath(); points.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]));
      c.strokeStyle = stroke; c.lineWidth = width; c.setLineDash(dash || []); c.stroke(); c.setLineDash([]);
    }

    _text(text, x, y, color = COLORS.muted, align = 'left', size = 13) {
      const c = this.ctx;
      c.font = `${size}px Tahoma,Arial,sans-serif`; c.textAlign = align; c.textBaseline = 'middle';
      c.fillStyle = color; c.fillText(text, x, y);
    }

    _label(text, x, y, color, preferred) {
      const c = this.ctx;
      c.font = '13px Tahoma,Arial,sans-serif';
      const w = c.measureText(text).width + 12, h = 23;
      const options = preferred || [[12, -27], [12, 6], [-w - 12, -27], [-w - 12, 6], [12, 30], [-w - 12, -51]];
      let box = null;
      for (const [dx, dy] of options) {
        const r = { x: clamp(x + dx, 7, this.width - w - 7), y: clamp(y + dy, 57, this.height - h - 29), w, h };
        if (!this._labels.some(a => r.x < a.x + a.w + 4 && r.x + r.w + 4 > a.x && r.y < a.y + a.h + 3 && r.y + r.h + 3 > a.y)) { box = r; break; }
      }
      if (!box) return;
      this._labels.push(box);
      c.fillStyle = 'rgba(7,22,34,.88)'; c.fillRect(box.x, box.y, box.w, box.h);
      this._text(text, box.x + 6, box.y + box.h / 2, color || COLORS.ink);
    }

    _ball(x, y) {
      const c = this.ctx;
      const halo = c.createRadialGradient(x, y, 2, x, y, 23);
      halo.addColorStop(0, 'rgba(255,208,128,.45)'); halo.addColorStop(1, 'rgba(255,208,128,0)');
      c.fillStyle = halo; c.beginPath(); c.arc(x, y, 23, 0, Math.PI * 2); c.fill();
      const ball = c.createRadialGradient(x - 3, y - 4, 1, x, y, 9);
      ball.addColorStop(0, '#fff9dd'); ball.addColorStop(.35, '#ffda8d'); ball.addColorStop(1, '#b67622');
      c.fillStyle = ball; c.beginPath(); c.arc(x, y, 8, 0, Math.PI * 2); c.fill();
      c.strokeStyle = '#fff4cc'; c.lineWidth = 1.5; c.stroke();
    }

    _drawSpatial(current) {
      const c = this.ctx, P = this._projection(), b = this.bounds;
      const corners = this.corners.map(p => P(p, true));
      c.beginPath(); corners.forEach((q, i) => i ? c.lineTo(...q) : c.moveTo(...q)); c.closePath();
      const ocean = c.createLinearGradient(0, 60, 0, this.height);
      ocean.addColorStop(0, '#15374a'); ocean.addColorStop(1, '#0d2535');
      c.fillStyle = ocean; c.fill(); c.lineWidth = 1; c.strokeStyle = COLORS.border; c.stroke();
      const latStep = tickStep(b.maxLat - b.minLat, this.width < 500 ? 4 : 6);
      const lonStep = tickStep(b.maxLon - b.minLon, 4);
      const axisLabels = [], longitudeLabels = [];
      const overlaps = r => axisLabels.some(a => r.x < a.x + a.w + 8 && r.x + r.w + 8 > a.x && r.y < a.y + a.h + 4 && r.y + r.h + 4 > a.y);
      for (let lat = Math.ceil(b.minLat / latStep) * latStep; lat <= b.maxLat; lat += latStep) {
        const a = P({ lat, lon: b.minLon, alt_m: 0 }), z = P({ lat, lon: b.maxLon, alt_m: 0 });
        this._path([a, z], COLORS.grid, 1);
        const text = compass(lat, 'N', 'S');
        c.font = '12px Tahoma,Arial,sans-serif';
        const w = c.measureText(text).width, x = clamp(a[0] - 5, w + 7, this.width - 7);
        const r = { x: x - w, y: a[1] - 6, w, h: 12 };
        if (!overlaps(r) && r.y >= 58 && r.y + r.h <= this.height - 30) {
          axisLabels.push(r); this._text(text, x, a[1], COLORS.muted, 'right', 12);
        }
      }
      for (let lon = Math.ceil(b.minLon / lonStep) * lonStep; lon <= b.maxLon; lon += lonStep) {
        const a = P({ lat: b.minLat, lon, alt_m: 0 }), z = P({ lat: b.maxLat, lon, alt_m: 0 });
        this._path([a, z], COLORS.grid, 1);
        longitudeLabels.push({ lon, x: a[0], y: a[1] + 17, text: compass(lon, 'E', 'W') });
      }
      // A long north-south route can make adjacent longitude ticks only a few
      // pixels apart. Keep the central label first, then only labels that fit.
      longitudeLabels.sort((a, b) => Math.abs(a.lon - this.lon0) - Math.abs(b.lon - this.lon0));
      longitudeLabels.forEach(label => {
        c.font = '12px Tahoma,Arial,sans-serif';
        const w = c.measureText(label.text).width;
        const r = { x: label.x - w / 2, y: label.y - 6, w, h: 12 };
        if (r.x < 7 || r.x + w > this.width - 7 || r.y < 58 || r.y + r.h > this.height - 30 || overlaps(r)) return;
        axisLabels.push(r); this._text(label.text, label.x, label.y, COLORS.muted, 'center', 12);
      });
      const ground = this.points.map(p => P(p, true));
      if (this.view === 'oblique') this._path(ground, COLORS.ground, 1.5, [3, 5]);
      const route = this.points.map(p => P(p));
      this._path(route, COLORS.future, 1.7, [5, 5]);
      const active = this.points.slice(0, current.index + 1).map(p => P(p)); active.push(P(current));
      this._path(active, COLORS.trail, 3.5);
      const begin = route[0], end = route[route.length - 1];
      c.strokeStyle = COLORS.ink; c.lineWidth = 1.5;
      c.strokeRect(begin[0] - 4, begin[1] - 4, 8, 8);
      c.beginPath(); c.moveTo(end[0], end[1] - 5); c.lineTo(end[0] + 5, end[1]); c.lineTo(end[0], end[1] + 5); c.lineTo(end[0] - 5, end[1]); c.closePath(); c.stroke();
      this.contacts.forEach(contact => {
        if (contact.t < this.points[0].t || contact.t > this.points[this.points.length - 1].t) return;
        const q = P(sample(this.points, contact.t));
        c.strokeStyle = COLORS.contact; c.lineWidth = 1.4;
        c.beginPath(); c.arc(q[0], q[1], 5, 0, Math.PI * 2); c.stroke();
        this._label(contact.label, q[0], q[1], COLORS.contact);
      });
      this._label('Start ' + clock(this.points[0].t).slice(0, 5), begin[0], begin[1], COLORS.ink);
      this._label('Last saved state', end[0], end[1], COLORS.ink);
      const q = P(current), s = P(current, true);
      if (this.view === 'oblique') {
        c.fillStyle = 'rgba(3,12,21,.55)'; c.beginPath(); c.ellipse(s[0], s[1], 8, 4, 0, 0, Math.PI * 2); c.fill();
        this._path([s, q], 'rgba(255,208,128,.72)', 1.2, [3, 4]);
      }
      this._ball(q[0], q[1]);
      this._compass();
    }

    _compass() {
      const x = this.width - 44, y = 85;
      const yaw = this.view === 'map' ? 0 : this.yaw;
      const pitch = this.view === 'map' ? Math.PI / 2 : this.pitch;
      const n = [-Math.sin(yaw) * 22, -Math.cos(yaw) * Math.sin(pitch) * 22];
      const e = [Math.cos(yaw) * 22, -Math.sin(yaw) * Math.sin(pitch) * 22];
      this._path([[x + n[0], y + n[1]], [x, y], [x + e[0], y + e[1]]], '#aac3cf', 1.5);
      this._text('N', x + n[0] * 1.45, y + n[1] * 1.45, COLORS.ink, 'center', 12);
      this._text('E', x + e[0] * 1.45, y + e[1] * 1.45, COLORS.ink, 'center', 12);
    }

    _drawProfile(current) {
      const c = this.ctx, p = this.points, start = p[0].t, end = p[p.length - 1].t;
      const top = 88, left = this.width < 500 ? 49 : 65, right = 24, bottom = this.height - 82;
      const peak = Math.max(1000, ...p.map(q => q.alt_m));
      const altStep = tickStep(peak, 4), altMax = Math.ceil(peak * 1.12 / altStep) * altStep;
      const X = t => left + (t - start) / Math.max(1, end - start) * (this.width - left - right);
      const Y = a => bottom - a / altMax * (bottom - top);
      for (let h = 0; h <= altMax; h += altStep) {
        this._path([[left, Y(h)], [this.width - right, Y(h)]], COLORS.grid, 1);
        this._text((h / 1000).toFixed(h < 1000 ? 1 : 0), left - 9, Y(h), COLORS.muted, 'right', 12);
      }
      const n = this.width < 500 ? 3 : 5;
      for (let i = 0; i <= n; i++) {
        const t = lerp(start, end, i / n), x = X(t);
        this._path([[x, top], [x, bottom]], COLORS.grid, 1);
        this._text(clock(t).slice(0, 5), x, bottom + 20, COLORS.muted, 'center', 12);
      }
      this._text('WGS-84 height (km)', left, top - 19, COLORS.muted, 'left', 13);
      this._text('UTC • 7–8 March 2014', this.width / 2, bottom + 41, COLORS.muted, 'center', 13);
      const curve = p.map(q => [X(q.t), Y(q.alt_m)]);
      c.beginPath(); c.moveTo(X(start), bottom); curve.forEach(q => c.lineTo(...q)); c.lineTo(X(end), bottom); c.closePath();
      const fill = c.createLinearGradient(0, top, 0, bottom);
      fill.addColorStop(0, 'rgba(67,151,194,.19)'); fill.addColorStop(1, 'rgba(67,151,194,.02)'); c.fillStyle = fill; c.fill();
      this._path(curve, COLORS.future, 1.7, [5, 5]);
      const active = p.slice(0, current.index + 1).map(q => [X(q.t), Y(q.alt_m)]); active.push([X(current.t), Y(current.alt_m)]);
      this._path(active, COLORS.trail, 3);
      this.contacts.forEach(contact => {
        if (contact.t < start || contact.t > end) return;
        const q = sample(p, contact.t), x = X(q.t), y = Y(q.alt_m);
        this._path([[x, top], [x, bottom]], 'rgba(221,209,255,.4)', 1, [2, 5]);
        c.strokeStyle = COLORS.contact; c.beginPath(); c.arc(x, y, 4, 0, Math.PI * 2); c.stroke();
        this._label(contact.label, x, y, COLORS.contact);
      });
      this._path([[X(current.t), top], [X(current.t), bottom]], 'rgba(255,208,128,.65)', 1.1);
      this._ball(X(current.t), Y(current.alt_m));
    }

    _draw() {
      const c = this.ctx, w = this.width, h = this.height;
      c.clearRect(0, 0, w, h); this._labels = [];
      const bg = c.createLinearGradient(0, 0, w, h);
      bg.addColorStop(0, '#102c40'); bg.addColorStop(1, '#071523'); c.fillStyle = bg; c.fillRect(0, 0, w, h);
      c.lineCap = 'round'; c.lineJoin = 'round';
      if (!this.points.length) {
        this._text('Choose a saved flight to follow its recorded path.', w / 2, h / 2, COLORS.ink, 'center', w < 500 ? 12 : 15);
        return;
      }
      const current = sample(this.points, this.time);
      if (this.view === 'profile') this._drawProfile(current); else this._drawSpatial(current);
      c.fillStyle = 'rgba(7,20,32,.9)'; c.fillRect(0, 0, w, 54);
      const mode = this.view === 'oblique' ? 'FLIGHT IN 3D' : this.view === 'map' ? 'GROUND TRACK' : 'HEIGHT THROUGH TIME';
      this._text(mode, 14, 17, COLORS.ink, 'left', 13);
      this._text(clock(this.time) + ' UTC', w - 14, 17, COLORS.ball, 'right', 14);
      const note = this.view === 'oblique' ? 'WGS-84 height ×40 • local map projection' :
        this.view === 'map' ? 'North up • saved latitude and longitude' : 'Recorded heights • linear time and height axes';
      this._text(note, 14, 38, COLORS.muted, 'left', w < 430 ? 11 : 13);
      this._path([[0, 54], [w, 54]], '#294b61', 1);
      const instruction = this.view === 'oblique' ? (w < 500 ? 'Drag sideways to rotate • Home resets' : 'Drag to rotate • arrow keys tilt and turn • Home resets') :
        this.view === 'map' ? 'Solid: elapsed path   Dashed: remaining saved path' : 'Moving marker follows the same selected flight';
      c.fillStyle = 'rgba(7,20,32,.92)'; c.fillRect(0, h - 27, w, 27);
      this._text(instruction, w / 2, h - 13, COLORS.muted, 'center', w < 500 ? 11 : 12);
    }

    destroy() {
      this._dead = true;
      if (this._frame) global.cancelAnimationFrame(this._frame);
      this._resizeObserver?.disconnect();
      this._events.forEach(([target, name, fn, options]) => target.removeEventListener(name, fn, options));
      this.canvas.style.touchAction = this._oldTouchAction;
      this.canvas.style.cursor = this._oldCursor;
      this._events = [];
    }
  }

  global.MathBallScene = MathBallScene;
})(window);
