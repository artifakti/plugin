// @kit k.lathe([[r, y], ...], mat, seg?) -> mesh
// A turned part (nozzle, bottle, bell, pipe flange) made by spinning a profile of [radius, height] points round the y axis.
// @status stable
// @tags generic shapes
// @by kit v3 (moved to kit v4 2026-12-08)
// @demo const m = k.lathe([[0.2, 0], [0.5, 0.3], [0.3, 0.9], [0.1, 1.2]], k.mat.copper); k.scene.add(m);
KIT.k.lathe = (k, pts, m, seg) => { const T = k.T; return new T.Mesh(new T.LatheGeometry(pts.map(([x, y]) => new T.Vector2(x, y)), seg || 48), m); };
