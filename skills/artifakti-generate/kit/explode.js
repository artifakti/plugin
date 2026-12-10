// @kit k.explode(group, {dist = 1, dir, stagger = 0}) -> {set(t), parts}
// An exploded view: set(t 0..1) moves each child of group out from its start place along (child centre - group centre), or along dir if given, by dist * t (group units).
// @status stable
// @tags generic structure
// @by kit v4 2026-12-08
// @demo const g = new k.T.Group(); [-0.6, 0, 0.6].forEach(x => g.add(k.box(0.5, 0.5, 0.5, k.mat.paint(0x2b6cb0)).translateX(x))); k.scene.add(g); k.explode(g, {dist: 0.6, stagger: 0.2}).set(1);
KIT.k.explode = (k, group, {dist = 1, dir, stagger = 0} = {}) => {
  const T = k.T, {clamp} = V;
  group.updateMatrixWorld(true);
  // centres in the group's own space, which is the space of each child's position
  const centre = o => group.worldToLocal(new T.Box3().setFromObject(o).getCenter(new T.Vector3()));
  const mid = centre(group), fixed = dir ? (dir.isVector3 ? dir.clone() : new T.Vector3(...dir)).normalize() : null;
  const parts = group.children.map(obj => {
    let d = fixed ? fixed.clone() : centre(obj).sub(mid);
    if (!fixed) d = d.lengthSq() > 1e-12 ? d.normalize() : new T.Vector3(0, 1, 0);   // a child at the centre moves up
    return {obj, start: obj.position.clone(), dir: d};
  });
  const n = parts.length;
  // stagger: child i starts i * stagger later; every child still ends at t = 1
  const set = t => {
    parts.forEach((p, i) => { const ti = clamp(t * (1 + stagger * (n - 1)) - i * stagger, 0, 1); p.obj.position.copy(p.start).addScaledVector(p.dir, dist * ti); });
    k.render();
  };
  return {set, parts};
};
