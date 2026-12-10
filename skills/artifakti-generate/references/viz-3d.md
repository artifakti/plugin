# 3D scenes with `V.scene3d` (the default)

`build.py` loads three.js r128 from cdnjs by itself when `viz.js` calls `V.scene3d` or uses `THREE.`; do not add it to `libs`. Write for the r128 API (`outputEncoding`, `sRGBEncoding`; geometry classes are BufferGeometry).

Markup: the usual figure, with `class="stage"` and one `<canvas>`. The shell adds the studio backdrop and the +/-/reset buttons. Give a tall subject a taller stage (`style="height:clamp(420px,80vw,620px)"`).

```js
const k = V.scene3d(fig, {
  target: [0, 1, 0],     // the point the camera looks at
  radius: 8,             // camera distance; zoom goes from 0.25x to 2.2x of it
  theta: 0.5, phi: 1.2,  // camera turn round the target, and tilt down from straight above (radians)
  fov: 32, shadow: 4,    // field of view; half-size of the area that gets shadows (default 0.45 x radius)
  floorY: 0,             // height of the invisible floor that catches shadows; null for no floor
  wide: 1.25,            // below this width/height ratio the camera steps back so the width stays in view
  grab: ray => false,    // optional: true if a press starts on a part the reader can drag (ray.intersectObject(part, true).length > 0)
  drag: ray => {}        // optional: called on each move of a grabbed part
});
```

`k` gives: `k.T` (THREE), `k.scene`, `k.cam`, `k.render()` (call it after each change and in every `tick`), `k.label(text, [x,y,z], obj?, show?)` (an HTML tag: `obj` pins the point to a moving part, `show()` returns false to hide it, e.g. `() => p.open`; it returns the `<span>`, and you may change its `textContent`), `k.ray(x, y)`, `k.reset()`, materials `k.mat` (`steel brass copper dark rubber concrete glass water`, and `paint(c) plastic(c) ghost(c) glow(c)` for a colour), builders `k.box(w,h,d,m)`, `k.cyl(r,h,m)`, `k.ball(r,m)`, `k.tube(a,b,r,m)` and `k.setTube(mesh,a,b)` (a pipe or rod between two points), `k.path(...points)` (a route for particles), `k.shadows(group)`, `k.drops(n, r)` (particles: `put(i, point, scale)`, `col(i, hex)`, `done()`, and `mesh` to add to the scene).

```js
V.viz('v1', fig => {
  const k = V.scene3d(fig, {target: [0, 0.9, 0], radius: 7}), T = k.T, M = k.mat;
  const out = fig.querySelector('#v1-out');
  let p = {speed: 60}, a = 0;
  const g = new T.Group(); k.scene.add(g);
  g.add(k.box(2.4, 0.12, 1.2, M.dark).translateY(0.06));                          // base plate
  const wheel = k.cyl(0.7, 0.12, M.brass, 64); wheel.rotation.x = Math.PI / 2; wheel.position.y = 0.95; g.add(wheel);
  g.add(k.tube([0, 0.12, -0.2], [0, 0.95, -0.2], 0.06, M.steel));                 // post
  k.shadows(g);
  k.label('Wheel', [0, 1.85, 0]);
  const drops = k.drops(24, 0.05), v = new T.Vector3(); g.add(drops.mesh);
  const tick = dt => {
    a += dt * p.speed / 20; wheel.rotation.y = a;
    for (let i = 0; i < 24; i++) { const t = a + i / 24 * Math.PI * 2; drops.put(i, v.set(Math.cos(t) * 0.8, 0.95 + Math.sin(t) * 0.8, 0.1)); }
    drops.done(); k.render();
  };
  V.controls(fig, val => { p = val; out.textContent = V.fmt(val.speed) + ' turns a minute'; tick(0); });
  for (let i = 0; i < 30; i++) tick(1 / 30);   // pre-run: the first frame already shows the effect
  V.anim(fig, tick);
});
```

- Build each part from a few primitives, or `ExtrudeGeometry` of a `Shape` for flat profiles (gears, vanes, spiral casings), `LatheGeometry` for turned parts (bottles, nozzles). Repeat details in a loop.
- Keep the scene in real proportions. When one part must be stretched to fit (a tall pipe), tag it `Simplified` with "not to scale".
- A draggable part gets `grab`/`drag`, a label that says "Drag the …", and a slider for the same value. Project the ray on a plane through the part to get its new place.
- Keep per-frame work small: move meshes, do not rebuild geometry each frame (scale a unit cylinder with `k.setTube` instead).
- Labels are HTML, so they stay sharp and follow the theme. Each frame the kit moves a label off the read-out box, the zoom buttons, a `V.legend` and the labels added before it, and keeps it inside the stage. Add the most important label first. Draw no text into the 3D scene, except on a texture of a real object (a dial face).
- Every 3D scene keeps its WebGL context while the page is open; 6 scenes on one page is a safe most.


## The kit tools (on `k`)

Read `kit/INDEX.md` for the full list, one line each, and call a tool as `k.<name>(...)` on the `k` above. The build adds only the tools the page calls.

Colours: every colour you pass to a kit tool is sRGB (like CSS hex). The tool converts it. For your own `T.Color`, use `k.color(0x3a7bd5)`, else r128 reads the hex as linear and the colour looks faded. Use `k.at(path, u, target?)`, not `path.getPointAt(u, target)`: in r128 that ignores `target`.

What the v4 tools are for:
- See inside: `k.explode` (take apart), `k.section` (cut open), `k.highlight` (make one part glow), `k.focus` (glide the camera to a part).
- Explain a cause: `k.arrow` (a force or flow as an arrow), `k.colorMap` + `V.legend` (a value painted over a part, with its key).
- Show steps: `V.timeline` (step buttons and "Play steps"); `k.callout` labels a part on a leader line.

`k.view = {tgt, cv3, home, homeTarget}` is the orbit state: `tgt` is the point the camera looks at, `cv3` holds `{th, ph, rad}`. Change them, then call `k.render()`. `k.reset()` (the ↺ button) puts the angles, the distance and the target back to home.

- Spin a part with `group.rotation.z = angle` (axis z parts). Put the part on the right axis with a parent group, not by editing the geometry.
- The kit parts are real-proportion starting points. Add the parts around them (casing, shaft, bolts) with the builders above.
