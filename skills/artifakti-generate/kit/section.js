// @kit k.section(obj, {normal = [0, 0, -1], at = 0}) -> {plane, set(at), on(bool)}
// A cut-away: clips every mesh under obj with a world-space plane; a point p is cut when dot(normal, p) + at < 0, so the default removes the half toward +z. set(at) moves the cut, on(false) closes it.
// @status stable
// @tags generic structure
// @by kit v4 2026-12-08
// @demo const b = k.ball(0.8, k.mat.paint(0xc53030)); b.add(k.ball(0.4, k.mat.brass)); k.scene.add(b); const cut = k.section(b, {at: 0.1}); cut.on(false); cut.on(true);
KIT.k.section = (k, obj, {normal = [0, 0, -1], at = 0} = {}) => {
  const T = k.T, n = normal.isVector3 ? normal.clone() : new T.Vector3(...normal);
  const plane = new T.Plane(n.normalize(), at);
  k.renderer.localClippingEnabled = true;
  let open = true;
  // never null when off: r128's shadow pass reads clippingPlanes.length
  // each mesh gets its own material copy, so a shared k.mat material is not cut elsewhere in the scene
  const apply = () => obj.traverse(m => {
    if (!m.isMesh) return;
    const one = x => { if (!x.userData._sec) { x = x.clone(); x.userData._sec = true; } x.clippingPlanes = open ? [plane] : [];
      x.clipShadows = true; x.side = T.DoubleSide; x.needsUpdate = true; return x; };
    m.material = Array.isArray(m.material) ? m.material.map(one) : one(m.material);
  });
  apply();
  return {
    plane,
    set(v) { plane.constant = v; k.render(); },
    on(b) { open = !!b; apply(); k.render(); }
  };
};
