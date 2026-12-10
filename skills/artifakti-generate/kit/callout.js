// @kit k.callout(at, text, {obj, offset = [0.35, 0.45, 0], color, show}) -> {el, line}
// A label on a leader line: a thin line from the point at to at + offset (in obj's space if obj is given, else the scene) and a k.label at its far end; show() returning false hides both.
// @status stable
// @tags generic labels
// @by kit v4 2026-12-08
// @demo const b = k.box(0.6, 0.6, 0.6, k.mat.paint(0x0e9f6e)); k.scene.add(b); k.callout([0.3, 0.3, 0], 'Corner', {obj: b});
KIT.k.callout = (k, at, text, {obj, offset = [0.35, 0.45, 0], color = 0x333a44, show} = {}) => {
  const T = k.T, v3 = a => a && a.isVector3 ? a.clone() : new T.Vector3(...a);
  const a = v3(at), b = a.clone().add(v3(offset));
  const line = new T.Line(new T.BufferGeometry().setFromPoints([a, b]), new T.LineBasicMaterial({color: k.color(color)}));
  (obj || k.scene).add(line);
  if (show) k._pre.push(() => { line.visible = !!show(); });   // before each render, so the line and the label agree in the same frame
  const el = k.label(text, b, obj, show);
  return {el, line};
};
