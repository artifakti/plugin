// @kit k.highlight(obj, {color = 0xffb020, level = 0.55}) -> {on(bool)}
// A steady glow on obj and its children (emissive colour on copies of their materials); on(true) lights it, on(false) puts the old look back. No animation loop.
// @status stable
// @tags generic structure
// @by kit v4 2026-12-08
// @demo const g = k.gear({teeth: 14}); k.scene.add(g); k.highlight(g).on(true);
KIT.k.highlight = (k, obj, {color = 0xffb020, level = 0.55} = {}) => {
  const glow = k.color(color);
  const on = b => {
    obj.traverse(m => {
      if (!m.isMesh) return;
      const one = x => {
        if (!x.emissive) return x;
        if (!x.userData._hl) {
          const c = x.clone(); c.clippingPlanes = x.clippingPlanes;   // keep a k.section plane shared, so the cut still moves
          c.userData._hl = {e: x.emissive.getHex(), i: x.emissiveIntensity}; x = c;
        }
        if (b) { x.emissive.copy(glow); x.emissiveIntensity = level; } else { x.emissive.setHex(x.userData._hl.e); x.emissiveIntensity = x.userData._hl.i; }
        return x;
      };
      m.material = Array.isArray(m.material) ? m.material.map(one) : one(m.material);
    });
    k.render();
  };
  return {on};
};
