// @kit V.legend(fig, {stops, min, max, unit, label}) -> {set(min, max)}
// A colour-scale key in the bottom-left of fig's stage for k.colorMap: a gradient bar of the same stops with the min and max values; 3D labels and V.chart labels keep off it.
// @status stable
// @tags generic fields
// @by kit v4 2026-12-08
// @demo-kind fig
// @demo const lg = V.legend(fig, {min: 20, max: 90, unit: '°C', label: 'Heat'}); lg.set(10, 80);
KIT.V.legend = (fig, {stops = [0x2b6cb0, 0xf2d24b, 0xc53030], min = 0, max = 1, unit = '', label = ''} = {}) => {
  if (!document.getElementById('kit-legend-css')) document.head.insertAdjacentHTML('beforeend', '<style id="kit-legend-css">'
    + '.legend{position:absolute;left:12px;bottom:10px;z-index:1;margin:0;pointer-events:none;font:600 12px/1.25 var(--text);color:var(--ink);background:color-mix(in srgb,var(--bg) 86%,transparent);padding:5px 8px;border-radius:8px;width:min(150px,40%)}'
    + '.legend i{display:block;height:9px;border-radius:5px;margin:3px 0}.legend span{display:flex;justify-content:space-between;gap:8px;font-variant-numeric:tabular-nums;color:var(--muted)}.legend em{font-style:normal}</style>');
  const hex = n => '#' + (typeof n === 'number' ? n.toString(16).padStart(6, '0') : String(n).replace('#', ''));
  const st = fig.querySelector('.stage'), el = document.createElement('div');
  el.className = 'legend';
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const u = unit ? ' ' + unit : '';
  const set = (a, b) => {
    el.innerHTML = (label ? `<b>${esc(label)}</b>` : '') + `<i style="background:linear-gradient(90deg,${stops.map(hex).join(',')})"></i>`
      + `<span><em>${esc(V.fmt(a, a % 1 ? 1 : 0) + u)}</em><em>${esc(V.fmt(b, b % 1 ? 1 : 0) + u)}</em></span>`;
  };
  set(min, max); st.append(el);
  return {el, set};
};
