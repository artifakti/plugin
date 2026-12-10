// @kit V.cross(f, g, a, b) -> x | null
// The x in [a, b] where curves f and g cross (bisection), or null if they do not cross; use it for a chart's working point.
// @status stable
// @tags generic charts maths
// @by kit v3 (moved to kit v4 2026-12-08)
// @demo-kind draw
// @demo const x = V.cross(q => q, q => 4 - q, 0, 4); if (Math.abs(x - 2) > 1e-6) throw new Error('cross gave ' + x);
KIT.V.cross = (f, g, a, b) => {
  let fa = f(a) - g(a), fb = f(b) - g(b);
  if (!(fa * fb <= 0)) return null;
  for (let i = 0; i < 60; i++) { const mid = (a + b) / 2, fm = f(mid) - g(mid); if (fa * fm <= 0) { b = mid; fb = fm; } else { a = mid; fa = fm; } }
  return (a + b) / 2;
};
