// @kit k.impeller({r, vanes, height, sweep, eye, mat, front}) -> {group, front}
// A closed pump impeller, axis z, water enters at +z, back-swept vanes, turns counter-clockwise seen from +z; front is the shroud ring (give it k.mat.ghost(0xffffff) to show the vanes).
// @status stable
// @tags pumps mechanics
// @by kit v3 (moved to kit v4 2026-12-08)
// @demo const im = k.impeller({r: 1, vanes: 6}); im.front.material = k.mat.ghost(0xffffff); k.scene.add(im.group);
KIT.k.impeller = (k, {r = 1, vanes = 6, height = 0.25, sweep = 1.15, eye = 0.3, mat, front = true} = {}) => {
  const T = k.T, {lerp} = V;
  const g = new T.Group(), M = mat || k.mat.brass, r0 = r * eye, N = 14, t = r * 0.045, pts = [];
  for (let i = 0; i <= N; i++) { const rr = lerp(r0, r * 0.97, i / N); pts.push([rr, -sweep * (rr - r0) / (r - r0)]); }
  const band = new T.Shape();
  pts.forEach(([rr, a], i) => { const x = rr * Math.cos(a) - t / 2 * Math.sin(a), y = rr * Math.sin(a) + t / 2 * Math.cos(a); i ? band.lineTo(x, y) : band.moveTo(x, y); });
  for (let i = N; i >= 0; i--) { const [rr, a] = pts[i]; band.lineTo(rr * Math.cos(a) + t / 2 * Math.sin(a), rr * Math.sin(a) - t / 2 * Math.cos(a)); }
  const vg = new T.ExtrudeGeometry(band, {depth: height, bevelEnabled: false, curveSegments: 4});
  for (let i = 0; i < vanes; i++) { const v = new T.Mesh(vg, M); v.rotation.z = i * Math.PI * 2 / vanes; g.add(v); }
  const back = k.cyl(r, 0.05, M, 72); back.rotation.x = Math.PI / 2; back.position.z = -0.025; g.add(back);
  const hub = k.cyl(r0 * 0.5, height * 1.1, M, 32); hub.rotation.x = Math.PI / 2; hub.position.z = height * 0.55; g.add(hub);
  let ring = null;
  if (front) {
    const s = new T.Shape(); s.absarc(0, 0, r, 0, Math.PI * 2, false); const h = new T.Path(); h.absarc(0, 0, r0 * 1.05, 0, Math.PI * 2, true); s.holes.push(h);
    ring = new T.Mesh(new T.ExtrudeGeometry(s, {depth: 0.04, bevelEnabled: false, curveSegments: 64}), M.clone()); ring.position.z = height; g.add(ring);
  }
  return {group: g, front: ring};
};
