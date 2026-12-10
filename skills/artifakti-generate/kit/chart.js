// @kit V.chart(ctx, W, H, spec) -> {X, Y}
// A 2D chart inside V.stage's draw: axes, grid, curves, lines and points, with labels placed where they hit nothing (spec in viz-2d.md).
// @status stable
// @tags generic charts
// @by kit v3 (moved to kit v4 2026-12-08)
// @demo-kind draw
// @demo V.chart(c, W, H, {x: {min: 0, max: 10, label: 'Time', unit: 's'}, y: {min: 0, max: 5, label: 'Height', unit: 'm'}, curves: [{f: t => 5 - 0.05 * t * t, color: '--accent', label: 'Fall'}], points: [{x: 4, y: 4.2, color: '--accent2', label: 'Now'}]});
KIT.V.chart = (c, W, H, sp) => {
  const {color, fmt, lerp, niceStep} = V;
  const col = v => (v && v.startsWith('--')) ? color(v) : (v || color('--ink'));
  const small = W < 520, font = getComputedStyle(document.body).fontFamily;
  const xa = sp.x, ya = sp.y;
  const ticks = (a, n) => { const st = a.step || niceStep((a.max - a.min) / n), out = []; for (let v = Math.ceil(a.min / st) * st; v <= a.max + st * 1e-6; v += st) out.push(+v.toFixed(10)); return out; };
  const tickText = v => fmt(v, v % 1 ? 1 : 0) + (ya.unit ? ' ' + ya.unit : '');
  c.font = `13px ${font}`;
  // left margin = widest y tick text + room for the turned y-axis title, so the two never touch
  const tw = Math.max(...ticks(ya, small ? 4 : 6).map(v => c.measureText(tickText(v)).width));
  const m = Object.assign({l: Math.ceil(tw) + (ya.label ? 30 : 10), r: 16, t: 20, b: 46}, sp.margin || {});
  // the stage's read-out and legend boxes: keep labels off them; a box in the top third pushes the plot down below it
  const cr = c.canvas.getBoundingClientRect(), autoBoxes = [];
  c.canvas.parentElement?.querySelectorAll('.read, .legend').forEach(e => { const r = e.getBoundingClientRect(); if (r.width) autoBoxes.push([r.left - cr.left - 4, r.top - cr.top - 4, r.width + 8, r.height + 8]); });
  if (!sp.margin?.t) autoBoxes.forEach(b => { if (b[1] < H / 3) m.t = Math.max(m.t, b[1] + b[3] + 10); });
  const X = v => m.l + (v - xa.min) / (xa.max - xa.min) * (W - m.l - m.r), Y = v => H - m.b - (v - ya.min) / (ya.max - ya.min) * (H - m.t - m.b);
  const boxes = (sp.reserve || []).map(b => b.slice()).concat(autoBoxes);
  const free = b => boxes.every(o => b[0] + b[2] < o[0] || o[0] + o[2] < b[0] || b[1] + b[3] < o[1] || o[1] + o[3] < b[1]) && b[0] >= 0 && b[1] >= 0 && b[0] + b[2] <= W && b[1] + b[3] <= H;
  c.lineWidth = 1; c.textBaseline = 'alphabetic';
  c.strokeStyle = color('--line'); c.fillStyle = color('--muted');
  ticks(ya, small ? 4 : 6).forEach(v => { c.beginPath(); c.moveTo(m.l, Y(v)); c.lineTo(W - m.r, Y(v)); c.stroke(); c.textAlign = 'right'; c.fillText(tickText(v), m.l - 6, Y(v) + 4); });
  ticks(xa, small ? 4 : 7).forEach(v => { c.textAlign = 'center'; c.fillText(fmt(v, v % 1 ? 1 : 0), X(v), H - m.b + 17); });
  c.textAlign = 'center'; if (xa.label) c.fillText(xa.label + (xa.unit ? ` (${xa.unit})` : ''), (m.l + W - m.r) / 2, H - 8);
  if (ya.label) { c.save(); c.translate(12, (m.t + H - m.b) / 2); c.rotate(-Math.PI / 2); c.fillText(ya.label, 0, 0); c.restore(); }
  const clip = () => { c.save(); c.beginPath(); c.rect(m.l, m.t - 4, W - m.l - m.r, H - m.t - m.b + 4); c.clip(); };
  const line = (pts, o) => { c.strokeStyle = col(o.color); c.lineWidth = o.width || 3; c.setLineDash(o.dash || []); c.beginPath(); pts.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.stroke(); c.setLineDash([]); };
  const tryLabel = (text, color, cands) => {
    c.font = `600 13px ${font}`; const w = c.measureText(text).width + 6, h = 16;
    for (const [x, y] of cands) { const b = [x, y - h + 3, w, h]; if (free(b) && !onCurve(b)) { boxes.push(b); c.fillStyle = col(color); c.textAlign = 'left'; c.fillText(text, x + 3, y); return true; } }
    return false;
  };
  // a label box may not cover any drawn curve or line (checked on the sampled points, 2 px apart at most)
  const onCurve = b => drawn.some(pts => pts.some(([x, y]) => x > b[0] - 2 && x < b[0] + b[2] + 2 && y > b[1] - 2 && y < b[1] + b[3] + 2));
  const dense = pts => { const out = []; for (let i = 1; i < pts.length; i++) { const [a, b] = [pts[i - 1], pts[i]], n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 2); for (let j = 0; j < n; j++) out.push([lerp(a[0], b[0], j / n), lerp(a[1], b[1], j / n)]); } if (pts.length) out.push(pts[pts.length - 1]); return out; };
  const drawn = [];
  clip();
  const curvePts = (sp.curves || []).map(cv => {
    const pts = [], a = cv.from ?? xa.min, b = cv.to ?? xa.max;
    for (let i = 0; i <= 160; i++) { const x = lerp(a, b, i / 160), y = cv.f(x); if (Number.isFinite(y)) pts.push([X(x), Y(y)]); }
    line(pts, cv); drawn.push(dense(pts)); return pts;
  });
  (sp.vlines || []).forEach(l => { const p = [[X(l.at), Y(ya.min)], [X(l.at), Y(ya.max)]]; line(p, Object.assign({width: 2}, l)); drawn.push(dense(p)); });
  (sp.hlines || []).forEach(l => { const p = [[X(xa.min), Y(l.at)], [X(xa.max), Y(l.at)]]; line(p, Object.assign({width: 2}, l)); drawn.push(dense(p)); });
  c.restore();
  (sp.points || []).forEach(p => { const r = p.r || 7; c.fillStyle = col(p.color); c.beginPath(); c.arc(X(p.x), Y(p.y), r, 0, Math.PI * 2); c.fill(); c.strokeStyle = color('--bg'); c.lineWidth = 2; c.stroke(); drawn.push([[X(p.x) - r, Y(p.y)], [X(p.x) + r, Y(p.y)], [X(p.x), Y(p.y) - r], [X(p.x), Y(p.y) + r]]); });
  // labels: points first, then curves (tried at many places along the curve, above and below), then lines
  (sp.points || []).forEach(p => { if (!p.label) return; c.font = `600 13px ${font}`; const w = c.measureText(p.label).width + 6, cands = [];
    for (const d of [10, 20, 34]) cands.push([X(p.x) + d, Y(p.y) - d], [X(p.x) + d, Y(p.y) + d + 12], [X(p.x) - d - w, Y(p.y) - d], [X(p.x) - d - w, Y(p.y) + d + 12]);
    tryLabel(p.label, p.color, cands); });
  (sp.curves || []).forEach((cv, i) => { if (!cv.label) return; const pts = curvePts[i], cands = []; for (const f of [0.15, 0.3, 0.5, 0.7, 0.85, 0.08, 0.92]) { const q = pts[Math.floor(f * (pts.length - 1))]; if (q) cands.push([q[0] + 6, q[1] - 10], [q[0] + 6, q[1] + 22], [q[0] - 60, q[1] - 10], [q[0] - 60, q[1] + 22]); } tryLabel(cv.label, cv.color, cands); });
  (sp.hlines || []).forEach(l => { if (l.label) tryLabel(l.label, l.color, [[X(xa.min) + 4, Y(l.at) - 6], [X(xa.max) - 140, Y(l.at) - 6], [X(xa.min) + 4, Y(l.at) + 18], [X(xa.max) - 140, Y(l.at) + 18]]); });
  (sp.vlines || []).forEach(l => { if (l.label) tryLabel(l.label, l.color, [[X(l.at) + 6, Y(ya.min) - 8], [X(l.at) + 6, Y(ya.max) + 16], [X(l.at) + 6, (Y(ya.min) + Y(ya.max)) / 2]]); });
  return {X, Y};
};
