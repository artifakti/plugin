// @kit k.focus(target, {radius, ms = 700}) -> Promise
// Glides the camera to look at target (an Object3D's centre or [x, y, z]) from radius (default: half the current distance); the zoom reset button still goes home. ms is 0 under reduced motion.
// @status stable
// @tags generic camera
// @by kit v4 2026-12-08
// @demo const b = k.ball(0.3, k.mat.steel); b.position.set(1, 0.5, 0); k.scene.add(b); await k.focus(b, {radius: 3});
KIT.k.focus = (k, target, {radius, ms = 700} = {}) => {
  const T = k.T, {tgt, cv3} = k.view;
  const to = target && target.isObject3D ? new T.Box3().setFromObject(target).getCenter(new T.Vector3())
    : target && target.isVector3 ? target.clone() : new T.Vector3(...target);
  const from = tgt.clone(), r0 = cv3.rad, r1 = radius ?? r0 / 2, dur = V.reduce ? 0 : ms;
  const step = u => { const s = u * u * (3 - 2 * u); tgt.lerpVectors(from, to, s); cv3.rad = r0 + (r1 - r0) * s; k.render(); };
  if (!dur) { step(1); return Promise.resolve(); }
  return new Promise(done => {
    const t0 = performance.now(); let end = false;
    const finish = () => { if (end) return; end = true; step(1); done(); };
    const loop = t => { if (end) return; const u = Math.min(1, (t - t0) / dur); if (u < 1) { step(u); requestAnimationFrame(loop); } else finish(); };
    requestAnimationFrame(loop);
    setTimeout(finish, dur + 250);   // a hidden tab pauses animation frames; the glide still ends and the promise resolves
  });
};
