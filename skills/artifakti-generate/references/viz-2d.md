# 2D figures: charts and flat drawings

Use 2D only for a chart with axes (a curve, a trade-off, a distribution) or a still `data-static` diagram. Everything else is 3D (viz-3d.md).

## 1. Charts with `V.chart`

Call it inside `V.stage`'s draw. It draws the axes, the grid, the curves, the lines and the points, and puts every label where it hits no mark, no other label and no reserved box.

```js
V.viz('v4', fig => {
  const read = fig.querySelector('.read');
  let p = {height: 10};
  const pump = q => 32 - 0.012 * q * q;              // head (m) the pump gives at flow q (L/min)
  const pipe = q => p.height + 0.004 * q * q;        // head the pipe needs
  const s = V.stage(fig.querySelector('canvas'), (c, W, H) => {
    const q = V.cross(pump, pipe, 0, 60);            // the working point, or null
    V.chart(c, W, H, {
      x: {min: 0, max: 60, label: 'Flow', unit: 'L/min'},
      y: {min: 0, max: 40, label: 'Head', unit: 'm'},
      curves: [{f: pump, color: '--accent', label: 'Pump curve', width: 3},
               {f: pipe, color: '--accent2', label: 'Pipe curve', dash: [6, 4]}],
      points: q == null ? [] : [{x: q, y: pump(q), label: 'Works here', r: 6}]
    });
    read.textContent = q == null ? 'No flow: the pump cannot lift this high' : `Flow ${V.fmt(q)} L/min at ${V.fmt(pump(q))} m`;
  });
  V.controls(fig, v => { p = v; s.redraw(); });
});
```

Spec:
- `x`, `y`: `{min, max, label, unit, step}`. `step` is optional; the chart picks round ticks.
- `curves`: `[{f, color, label, dash, width, from, to}]`. `f(x)` gives y. `from`/`to` limit the x range.
- `vlines`, `hlines`: `[{at, color, label, dash}]`.
- `points`: `[{x, y, color, label, r}]`.
- `reserve`: extra screen boxes `[x, y, w, h]` to keep free (a legend). The chart finds the stage's `.read` box by itself: no label goes on it, and the plot starts below it.
- No label goes on a curve, a line or a point: the chart tries many places and drops a label that has no free place. Keep labels short.
- `margin`: `{l, r, t, b}` to override the default margins.
- Colours are CSS variable names (`'--accent'`) or colour strings, resolved at each draw, so the dark theme works.

More 2D kit tools (details in `kit/INDEX.md`):
- `V.legend(fig, {stops, min, max, unit, label})`: a colour-scale key in the bottom-left of the stage; chart labels keep off it.
- `V.timeline(fig, steps, {name, ms, start, label})`: step buttons plus "Play steps". Call it before `V.controls`; the value key is `` `${fig.id}-${name}` ``, and `try.json` sets that key.

Rules:
- Compute every number the caption or read-out prints from the same functions the chart draws. Then the text and the chart always agree.
- The text before a chart says how to read it: what goes across, what goes up, why each curve has its shape, and what the crossing or dot means. `build.py` warns when it is missing.

## 2. Worked example (canvas, animated, 2 knobs)

```js
V.viz('v1', fig => {
  const out = fig.querySelector('#v1-out');
  let p = {speed: 6, air: false}, t = 0, trail = [];
  const s = V.stage(fig.querySelector('canvas'), (c, W, H) => {
    const R = Math.min(W, H) * 0.3, cx = W / 2, cy = H * 0.55;
    c.fillStyle = V.color('--accent3');
    c.beginPath(); c.arc(cx, cy, R, 0, Math.PI * 2); c.fill();
    c.strokeStyle = V.color('--accent'); c.lineWidth = 3;
    c.beginPath(); trail.forEach(([x, y], i) => i ? c.lineTo(cx + x * R, cy + y * R) : c.moveTo(cx + x * R, cy + y * R)); c.stroke();
    c.fillStyle = V.color('--ink'); c.font = '14px system-ui';
    c.textAlign = 'center'; c.fillText('Earth', cx, cy + R + 20);
  });
  const restart = () => { t = 0; trail = [[0, -1.15]]; };
  V.controls(fig, v => { p = v; out.textContent = V.fmt(v.speed, 1) + ' km/s'; restart(); s.redraw(); });
  V.anim(fig, dt => {
    t += dt;
    // toy physics: enough to show the idea, not a real orbit solver
    const ang = t * p.speed / 7.9, r = 1.15 - Math.max(0, (7.9 - p.speed) * t * 0.08) - (p.air ? t * 0.02 : 0);
    if (r > 1) trail.push([Math.sin(ang) * r, -Math.cos(ang) * r]); else restart();
    if (trail.length > 600) trail.shift();
    s.redraw();
  });
});
```


## 3. SVG example (static drawing that redraws on input)

Use SVG when the drawing has text labels or shapes the reader taps. Build it as a string from data and set `innerHTML` once per redraw.

```js
V.viz('v2', fig => {
  let p = {n: 8};
  const s = V.stage(fig.querySelector('svg'), (svg, W, H) => {
    const m = 24, bw = (W - 2 * m) / p.n;
    svg.innerHTML = Array.from({length: p.n}, (_, i) => {
      const h = (H - 2 * m) * (i + 1) / p.n;
      return `<rect x="${m + i * bw + 2}" y="${H - m - h}" width="${bw - 4}" height="${h}" rx="4" fill="var(--accent)"/>`;
    }).join('') + (W >= 520 ? `<text x="${m}" y="${m}">Taller each step</text>` : '');
  });
  V.controls(fig, v => { p = v; s.redraw(); });
});
```


SVG `fill` and `stroke` take `var(--name)` directly; canvas does not.
