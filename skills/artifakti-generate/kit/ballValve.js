// @kit k.ballValve({r}) -> {group, ball, set(open)}
// A one-way ball valve in a clear housing, axis y; set(open 0..1) lifts the ball off its seat.
// @status stable
// @tags pumps valves
// @by kit v3 (moved to kit v4 2026-12-08)
// @demo const bv = k.ballValve({r: 0.4}); bv.set(0.7); k.scene.add(bv.group);
KIT.k.ballValve = (k, {r = 0.17} = {}) => {
  const T = k.T, {clamp} = V;
  const g = new T.Group(); g.add(k.cyl(r, r * 2.5, k.mat.glass, 32));
  const seat = new T.Mesh(new T.TorusGeometry(r * 0.65, r * 0.18, 12, 32), k.mat.brass); seat.rotation.x = Math.PI / 2; seat.position.y = -r * 0.6; g.add(seat);
  const ball = k.ball(r * 0.6, k.mat.rubber); g.add(ball);
  const set = open => { ball.position.y = -r * 0.25 + clamp(open, 0, 1) * r * 0.8; };
  set(0); return {group: g, ball, set};
};
