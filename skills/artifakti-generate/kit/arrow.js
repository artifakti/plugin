// @kit k.arrow(from, dir, len = 1, color = 0xd9412b, {r = 0.05}) -> {group, set(from, dir, len)}
// A 3D arrow (shaft + cone head) for a force, a flow or a speed: starts at from, points along dir, len long; hidden when len <= 0. It does not add itself: k.scene.add(a.group).
// @status stable
// @tags generic forces
// @by kit v4 2026-12-08
// @demo const a = k.arrow([0, 0, 0], [1, 1, 0], 1.2); k.scene.add(a.group); a.set([0, 0, 0], [1, 0.5, 0], 1.5);
KIT.k.arrow = (k, from, dir, len = 1, color = 0xd9412b, {r = 0.05} = {}) => {
  const T = k.T, v3 = a => a && a.isVector3 ? a.clone() : new T.Vector3(...a), UP = new T.Vector3(0, 1, 0);
  const m = new T.MeshStandardMaterial({color: k.color(color), emissive: k.color(color), emissiveIntensity: 0.25, roughness: 0.4});
  const group = new T.Group();
  const shaft = new T.Mesh(new T.CylinderGeometry(r, r, 1, 20), m), head = new T.Mesh(new T.ConeGeometry(r * 2.4, 1, 24), m);
  shaft.castShadow = head.castShadow = true;
  group.add(shaft, head);
  const set = (f, d, l) => {
    group.visible = l > 0;
    if (!(l > 0)) return;
    const hl = Math.min(0.35 * l, 5 * r), sl = l - hl;
    shaft.scale.y = Math.max(sl, 1e-4); shaft.position.y = sl / 2;
    head.scale.y = hl; head.position.y = sl + hl / 2;
    group.position.copy(v3(f));
    const u = v3(d); if (u.lengthSq() > 1e-12) group.quaternion.setFromUnitVectors(UP, u.normalize());
  };
  set(from, dir, len);
  return {group, set};
};
