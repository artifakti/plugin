// @kit k.colorMap(mesh, fn(x, y, z) -> 0..1, stops = [0x2b6cb0, 0xf2d24b, 0xc53030]) -> {update(fn?)}
// Paints a value over a mesh (heat, stress, pressure): each vertex gets the colour of fn at its local position, blended along stops; update(fn?) repaints. Pair it with V.legend.
// @status stable
// @tags generic fields
// @by kit v4 2026-12-08
// @demo const m = new k.T.Mesh(new k.T.BoxGeometry(1.6, 0.4, 0.4, 32, 4, 4), k.mat.plastic(0xffffff)); k.scene.add(m); const cm = k.colorMap(m, (x) => (x + 0.8) / 1.6); cm.update(x => 1 - (x + 0.8) / 1.6);
KIT.k.colorMap = (k, mesh, fn, stops = [0x2b6cb0, 0xf2d24b, 0xc53030]) => {
  const T = k.T, {clamp} = V;
  // own copies: a geometry or material that another mesh shares would change there too
  mesh.geometry = mesh.geometry.clone();
  const own = x => { x = x.clone(); x.vertexColors = true; x.color.setRGB(1, 1, 1); x.needsUpdate = true; return x; };
  mesh.material = Array.isArray(mesh.material) ? mesh.material.map(own) : own(mesh.material);
  const pos = mesh.geometry.attributes.position, col = new Float32Array(pos.count * 3);
  mesh.geometry.setAttribute('color', new T.BufferAttribute(col, 3));
  const S = stops.map(h => new T.Color(h)), c = new T.Color();   // blend in sRGB, like the CSS gradient of V.legend, then convert to linear
  const paint = f => {
    for (let i = 0; i < pos.count; i++) {
      const v = clamp(+f(pos.getX(i), pos.getY(i), pos.getZ(i)) || 0, 0, 1) * (S.length - 1), j = Math.min(Math.floor(v), S.length - 2);
      c.copy(S[j]).lerp(S[j + 1], v - j).convertSRGBToLinear();
      col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;
    }
    mesh.geometry.attributes.color.needsUpdate = true;
  };
  paint(fn);
  return {update(f) { if (f) fn = f; paint(fn); k.render(); }};
};
