// @kit k.gear({teeth, rOuter, rRoot, width, hole, mat}) -> mesh
// A spur gear, axis z, centred. Two gears mesh when their centres are rOuter + rRoot apart (same tooth size); turn them in opposite directions at the ratio of their teeth.
// @status stable
// @tags generic mechanics
// @by kit v3 (moved to kit v4 2026-12-08)
// @demo const g = k.gear({teeth: 16}); k.scene.add(g);
KIT.k.gear = (k, {teeth = 12, rOuter = 0.6, rRoot = 0.48, width = 0.3, hole = 0.08, mat} = {}) => {
  const T = k.T, s = new T.Shape(), d = Math.PI * 2 / teeth;
  for (let i = 0; i < teeth; i++) {
    const a = i * d;
    [[rRoot, a], [rRoot, a + d * 0.12], [rOuter, a + d * 0.3], [rOuter, a + d * 0.55], [rRoot, a + d * 0.72], [rRoot, a + d]]
      .forEach(([r, b], j) => (i + j === 0 ? s.moveTo(r * Math.cos(b), r * Math.sin(b)) : s.lineTo(r * Math.cos(b), r * Math.sin(b))));
  }
  if (hole) { const h = new T.Path(); h.absarc(0, 0, hole, 0, Math.PI * 2, true); s.holes.push(h); }
  const g = new T.ExtrudeGeometry(s, {depth: width, bevelEnabled: false}); g.translate(0, 0, -width / 2);
  return new T.Mesh(g, mat || k.mat.steel);
};
