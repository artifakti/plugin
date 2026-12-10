// @kit k.stream(path, n, r) -> {mesh, set(offset, {scale, color}), put, col, done}
// Particles that flow along a k.path: n spheres of radius r; set(offset 0..1, {scale, color: u => hex}) each tick, move offset by dt * speed; add .mesh to the scene.
// @status stable
// @tags generic flow particles
// @by kit v3 (moved to kit v4 2026-12-08)
// @demo const s = k.stream(k.path([-1, 0, 0], [0, 1, 0], [1, 0, 0]), 20, 0.05); k.scene.add(s.mesh); s.set(0.3, {color: u => u < 0.5 ? 0x3aa0ff : 0xd9412b});
KIT.k.stream = (k, path, n, rad) => {
  const T = k.T, d = k.drops(n, rad), p = new T.Vector3();
  d.set = (off, o = {}) => { for (let i = 0; i < n; i++) { const u = ((i / n) + off) % 1; d.put(i, k.at(path, u, p), o.scale ?? 1); if (o.color) d.col(i, o.color(u)); } d.done(); };
  return d;
};
