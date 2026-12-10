// @kit k.gauge({max, unit, r, step}) -> {group, set(value)}
// A round dial gauge with a printed face and a needle, facing +z; set(value) turns the needle (0..max).
// @status stable
// @tags generic instruments
// @by kit v3 (moved to kit v4 2026-12-08)
// @demo const ga = k.gauge({max: 6, unit: 'bar', r: 0.6}); ga.set(2.5); k.scene.add(ga.group);
KIT.k.gauge = (k, {max = 10, unit = 'bar', r = 0.2, step} = {}) => {
  const T = k.T, {clamp, fmt} = V;
  const g = new T.Group(), cv = document.createElement('canvas'); cv.width = cv.height = 256;
  const x = cv.getContext('2d'), n = Math.round(max / (step || max / 5));
  x.fillStyle = '#f7f5ef'; x.beginPath(); x.arc(128, 128, 126, 0, Math.PI * 2); x.fill();
  x.strokeStyle = x.fillStyle = '#222'; x.textAlign = 'center'; x.font = 'bold 26px sans-serif';
  for (let i = 0; i <= n * 2; i++) {
    const a = Math.PI * 0.75 + (i / (n * 2)) * Math.PI * 1.5, big = i % 2 === 0;
    x.lineWidth = big ? 5 : 3; x.beginPath(); x.moveTo(128 + Math.cos(a) * 112, 128 + Math.sin(a) * 112); x.lineTo(128 + Math.cos(a) * (big ? 88 : 98), 128 + Math.sin(a) * (big ? 88 : 98)); x.stroke();
    if (big) x.fillText(fmt(max * i / (n * 2), max < 10 ? 1 : 0), 128 + Math.cos(a) * 64, 137 + Math.sin(a) * 64);
  }
  x.font = 'bold 22px sans-serif'; x.fillText(unit, 128, 200);
  const tex = new T.CanvasTexture(cv); tex.encoding = T.sRGBEncoding;
  const face = new T.Mesh(new T.CircleGeometry(r, 48), new T.MeshStandardMaterial({map: tex, roughness: 0.5})); face.position.z = 0.051; g.add(face);
  const rim = k.cyl(r * 1.12, 0.1, k.mat.steel, 48); rim.rotation.x = Math.PI / 2; g.add(rim);
  const lens = new T.Mesh(new T.CircleGeometry(r, 48), k.mat.glass); lens.position.z = 0.07; g.add(lens);
  const hold = new T.Group(); hold.position.z = 0.06; g.add(hold);
  const needle = k.box(r * 0.06, r * 0.8, 0.01, k.mat.glow(0xd9412b)); needle.geometry.translate(0, r * 0.35, 0); hold.add(needle);
  const set = v => { hold.rotation.z = -(Math.PI * 0.75 + (clamp(v, 0, max) / max) * Math.PI * 1.5) - Math.PI / 2; };   // dial angle on the canvas (y down), mirrored to 3D, minus the needle's start at +y
  set(0); return {group: g, set};
};
