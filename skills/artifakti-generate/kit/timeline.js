// @kit V.timeline(fig, steps[], {name = 'step', ms = 1800, start = 0, label}) -> {go(i)}
// Step buttons for a process: a radio row (one per step name) plus a "Play steps" button that moves on every ms and stops at the end. Call it BEFORE V.controls; the value key is `${fig.id}-${name}` ("0".."n-1"), and try.json sets that key.
// @status stable
// @tags generic steps
// @by kit v4 2026-12-08
// @demo-kind fig
// @demo const tl = V.timeline(fig, ['Ride', 'Shift', 'Climb']); let got; V.controls(fig, v => { got = v[fig.id + '-step']; }); tl.go(2); if (got !== '2') throw new Error('timeline value ' + got);
KIT.V.timeline = (fig, steps, {name = 'step', ms = 1800, start = 0, label = 'Step'} = {}) => {
  const ctrls = fig.querySelector('.ctrls'), key = `${fig.id}-${name}`;
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const wrap = document.createElement('div');
  wrap.className = 'seg'; wrap.setAttribute('role', 'radiogroup'); wrap.setAttribute('aria-label', label);
  // the radio name starts with the figure id: two figures with the same name would form one browser group
  wrap.innerHTML = steps.map((s, i) => `<label><input type="radio" name="${esc(key)}" value="${i}"${i === start ? ' checked' : ''}> ${esc(s)}</label>`).join('');
  const btn = document.createElement('button');
  btn.type = 'button'; btn.className = 'btn ghost'; btn.dataset.act = 'steps';
  btn.textContent = V.reduce ? 'Next step' : 'Play steps';
  const first = ctrls.querySelector('button');
  ctrls.insertBefore(wrap, first); ctrls.insertBefore(btn, first);
  const radios = [...wrap.querySelectorAll('input')];
  const cur = () => radios.findIndex(r => r.checked);
  const go = i => {
    const r = radios[Math.max(0, Math.min(radios.length - 1, i))];
    r.checked = true; r.dispatchEvent(new Event('input', {bubbles: true}));
  };
  let timer = 0;
  const stop = () => { clearInterval(timer); timer = 0; btn.textContent = V.reduce ? 'Next step' : 'Play steps'; };
  btn.addEventListener('click', () => {
    if (V.reduce) { go(cur() + 1); return; }                          // reduced motion: one step per press, no auto play
    if (timer) { stop(); return; }
    if (cur() >= radios.length - 1) go(0);
    btn.textContent = 'Pause steps';
    timer = setInterval(() => { if (cur() >= radios.length - 1) stop(); else go(cur() + 1); }, ms);
  });
  wrap.addEventListener('pointerdown', stop);
  return {go};
};
