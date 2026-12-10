# Kit index

Generated from the kit/*.js headers on every build; do not edit by hand.

- Call a `k.` tool as `k.<name>(...)` on the `k` that `V.scene3d(fig, ...)` returns; call a `V.` tool as `V.<name>(...)`.
- The build adds to the page only the tools that `viz.js` calls.
- `draft` tools work, but no other page has tested them yet.
- Missing a tool? Write a page-only helper in viz.js. Never edit the kit.

- `k.arrow(from, dir, len = 1, color = 0xd9412b, {r = 0.05}) -> {group, set(from, dir, len)}` — A 3D arrow (shaft + cone head) for a force, a flow or a speed: starts at from, points along dir, len long; hidden when len <= 0. It does not add itself: k.scene.add(a.group). [stable; generic forces]
- `k.callout(at, text, {obj, offset = [0.35, 0.45, 0], color, show}) -> {el, line}` — A label on a leader line: a thin line from the point at to at + offset (in obj's space if obj is given, else the scene) and a k.label at its far end; show() returning false hides both. [stable; generic labels]
- `V.chart(ctx, W, H, spec) -> {X, Y}` — A 2D chart inside V.stage's draw: axes, grid, curves, lines and points, with labels placed where they hit nothing (spec in viz-2d.md). [stable; generic charts]
- `k.colorMap(mesh, fn(x, y, z) -> 0..1, stops = [0x2b6cb0, 0xf2d24b, 0xc53030]) -> {update(fn?)}` — Paints a value over a mesh (heat, stress, pressure): each vertex gets the colour of fn at its local position, blended along stops; update(fn?) repaints. Pair it with V.legend. [stable; generic fields]
- `V.cross(f, g, a, b) -> x | null` — The x in [a, b] where curves f and g cross (bisection), or null if they do not cross; use it for a chart's working point. [stable; generic charts maths]
- `k.explode(group, {dist = 1, dir, stagger = 0}) -> {set(t), parts}` — An exploded view: set(t 0..1) moves each child of group out from its start place along (child centre - group centre), or along dir if given, by dist * t (group units). [stable; generic structure]
- `k.focus(target, {radius, ms = 700}) -> Promise` — Glides the camera to look at target (an Object3D's centre or [x, y, z]) from radius (default: half the current distance); the zoom reset button still goes home. ms is 0 under reduced motion. [stable; generic camera]
- `k.gauge({max, unit, r, step}) -> {group, set(value)}` — A round dial gauge with a printed face and a needle, facing +z; set(value) turns the needle (0..max). [stable; generic instruments]
- `k.gear({teeth, rOuter, rRoot, width, hole, mat}) -> mesh` — A spur gear, axis z, centred. Two gears mesh when their centres are rOuter + rRoot apart (same tooth size); turn them in opposite directions at the ratio of their teeth. [stable; generic mechanics]
- `k.highlight(obj, {color = 0xffb020, level = 0.55}) -> {on(bool)}` — A steady glow on obj and its children (emissive colour on copies of their materials); on(true) lights it, on(false) puts the old look back. No animation loop. [stable; generic structure]
- `k.lathe([[r, y], ...], mat, seg?) -> mesh` — A turned part (nozzle, bottle, bell, pipe flange) made by spinning a profile of [radius, height] points round the y axis. [stable; generic shapes]
- `V.legend(fig, {stops, min, max, unit, label}) -> {set(min, max)}` — A colour-scale key in the bottom-left of fig's stage for k.colorMap: a gradient bar of the same stops with the min and max values; 3D labels and V.chart labels keep off it. [stable; generic fields]
- `k.section(obj, {normal = [0, 0, -1], at = 0}) -> {plane, set(at), on(bool)}` — A cut-away: clips every mesh under obj with a world-space plane; a point p is cut when dot(normal, p) + at < 0, so the default removes the half toward +z. set(at) moves the cut, on(false) closes it. [stable; generic structure]
- `k.stream(path, n, r) -> {mesh, set(offset, {scale, color}), put, col, done}` — Particles that flow along a k.path: n spheres of radius r; set(offset 0..1, {scale, color: u => hex}) each tick, move offset by dt * speed; add .mesh to the scene. [stable; generic flow particles]
- `V.timeline(fig, steps[], {name = 'step', ms = 1800, start = 0, label}) -> {go(i)}` — Step buttons for a process: a radio row (one per step name) plus a "Play steps" button that moves on every ms and stops at the end. Call it BEFORE V.controls; the value key is `${fig.id}-${name}` ("0".."n-1"), and try.json sets that key. [stable; generic steps]
- `k.ballValve({r}) -> {group, ball, set(open)}` — A one-way ball valve in a clear housing, axis y; set(open 0..1) lifts the ball off its seat. [stable; pumps valves]
- `k.impeller({r, vanes, height, sweep, eye, mat, front}) -> {group, front}` — A closed pump impeller, axis z, water enters at +z, back-swept vanes, turns counter-clockwise seen from +z; front is the shroud ring (give it k.mat.ghost(0xffffff) to show the vanes). [stable; pumps mechanics]
- `k.earth({r = 1, seg = 96, size = 1024}) -> mesh` — A planet Earth globe: a sphere with the continents (rough outlines, built in), ice caps and a shaded ocean painted on a canvas texture; longitude 0 faces +x, east longitudes turn counterclockwise seen from +y (north), so rotation.y = a turns Earth east by a. mesh.userData.dir(lon, lat, r?) gives the local point of a place. Add the mesh to the scene yourself. [draft; generic planets]
