#!/usr/bin/env python3
"""Self-test a built page in headless Chrome: run each figure's Try steps, sweep every slider, check the caption numbers.

Usage: python3 -I try.py <page.html> [<try.json>]

try.json (optional, next to the page sources) gives the Try steps of each figure, in the caption's order:
  {"v1": [{"set": {"speed": 60}, "expect": ["7.2 m", "No flow"]},
          {"set": {"height": 4}, "expect": ["41 L/min"]},
          {"click": "reset"}]}
  set     control name -> value (range/number: a number; checkbox: true/false; radio group: the option value)
  click   a data-act of the figure (reset, play)
  expect  strings that must appear in the figure's read-out (.read) or <output> text after the step
  wait    ms to let animations run before reading (default 400)

For every figure it prints: the opening read-out, each step and its read-out, each slider at its min and max,
and the numbers in the caption that no read-out, output or control value showed. It flags JS errors, a missing
expectation, a control name that does not exist, and NaN / Infinity / undefined in any read-out.
Exit 1 on a flag. Steps run in order from the opening state, like a reader; a step does not reset by itself.
"""
import html
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

def _find_chrome():
    import os, shutil
    for c in (os.environ.get("CHROME"), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/Applications/Chromium.app/Contents/MacOS/Chromium",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe"):
        if c and Path(c).exists():
            return c
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"):
        if shutil.which(name):
            return shutil.which(name)
    return ""


CHROME = _find_chrome()
FLAGS = ["--headless=new", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist",
         "--no-first-run", "--no-default-browser-check", "--enable-logging=stderr", "--v=0"]

PROBE = r"""<script>
window.__errs = [];
addEventListener('error', e => __errs.push(String(e.message || e)));
setTimeout(async () => {
  const plan = __PLAN__, out = {figs: [], errs: __errs};
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const clean = s => (s || '').replace(/\s+/g, ' ').trim();
  const readOf = f => clean([...f.querySelectorAll('.read')].map(e => e.innerText.replace(/\n+/g, ' · ')).join(' | '));
  const outsOf = f => clean([...f.querySelectorAll('output')].map(o => o.textContent).join(' '));
  const fire = i => { i.dispatchEvent(new Event('input', {bubbles: true})); i.dispatchEvent(new Event('change', {bubbles: true})); };
  const setv = (f, name, val) => {
    const ins = [...f.querySelectorAll('input,select')].filter(i => (i.name || i.id) === name || i.id === f.id + '-' + name);
    if (!ins.length) return 'no control "' + name + '"';
    const i = ins[0];
    if (i.type === 'radio') { const r = ins.find(x => x.value === String(val)); if (!r) return 'no option "' + val + '" in "' + name + '"'; r.checked = true; fire(r); }
    else if (i.type === 'checkbox') { i.checked = !!val; fire(i); }
    else { i.value = val; fire(i); }
    return null;
  };
  for (const f of document.querySelectorAll('figure.viz')) {
    const rec = {id: f.id, open: readOf(f), outs: outsOf(f), caption: clean(f.querySelector('figcaption')?.textContent), steps: [], sweep: []};
    const init = [...f.querySelectorAll('input,select')].map(i => [i, i.type === 'checkbox' || i.type === 'radio' ? i.checked : i.value]);
    const restore = () => { init.forEach(([i, v]) => { if (i.type === 'checkbox' || i.type === 'radio') i.checked = v; else i.value = v; }); if (init.length) fire(init[0][0]); };
    for (const st of plan[f.id] || []) {
      const errs = [];
      if (st.click) { const b = f.querySelector('[data-act="' + st.click + '"]'); if (b) b.click(); else errs.push('no button data-act="' + st.click + '"'); }
      for (const [k, v] of Object.entries(st.set || {})) { const e = setv(f, k, v); if (e) errs.push(e); }
      await wait(st.wait || 400);
      const read = readOf(f), outs = outsOf(f);
      rec.steps.push({step: st, read, outs, errs, missing: (st.expect || []).filter(x => !read.includes(x) && !outs.includes(x))});
    }
    restore(); await wait(300);
    // sweep every slider to both ends, in the opening state and with each other option of each switch and radio group
    const states = [[]];
    const groups = {};
    f.querySelectorAll('input[type=radio]').forEach(r => { (groups[r.name] = groups[r.name] || []).push(r); });
    Object.values(groups).forEach(g => g.filter(r => !r.checked).slice(0, 6).forEach(r => states.push([[r, true]])));
    f.querySelectorAll('input[type=checkbox]').forEach(c => states.push([[c, !c.checked]]));
    for (const st of states) {
      restore(); await wait(100);
      st.forEach(([i, v]) => { i.checked = v; fire(i); });
      const tag = st.length ? st.map(([i, v]) => i.type === 'radio' ? (i.name + '=' + i.value) : ((i.name || i.id) + '=' + (v ? 'on' : 'off'))).join(',') : 'opening';
      for (const i of f.querySelectorAll('input[type=range]')) {
        const v0 = i.value, row = {name: (i.name || i.id) + ' [' + tag + ']'};
        for (const end of ['min', 'max']) { i.value = i[end]; fire(i); await wait(300); row[end] = i[end] + ' → ' + readOf(f); }
        i.value = v0; fire(i); await wait(100);
        rec.sweep.push(row);
      }
      if (!f.querySelector('input[type=range]') && st.length) { await wait(300); rec.sweep.push({name: tag, min: readOf(f), max: ''}); }
    }
    restore();
    out.figs.push(rec);
  }
  const pre = document.createElement('pre'); pre.id = '__try'; pre.textContent = JSON.stringify(out); document.body.append(pre);
}, 2500);
</script>"""

BAD = re.compile(r"\bNaN\b|Infinity|undefined|null\b")
NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")


def nums(s):
    return {n.replace(",", "").rstrip(".") for n in NUM.findall(s or "")}


def main():
    if len(sys.argv) not in (2, 3):
        print(__doc__)
        sys.exit(2)
    page = Path(sys.argv[1]).resolve()
    tj = Path(sys.argv[2]) if len(sys.argv) == 3 else page.parent / "src" / "try.json"
    plan = json.loads(tj.read_text()) if tj.is_file() else {}
    if not tj.is_file():
        print(f"WARN   no {tj}: Try steps not tested, only sliders and caption numbers")
    src = page.read_text(encoding="utf-8")
    probe = PROBE.replace("__PLAN__", json.dumps(plan).replace("<", "\\u003c"))
    with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as prof:
        t = Path(tmp) / page.name
        t.write_text(src.replace("</body>", probe + "\n</body>", 1), encoding="utf-8")
        # 120 s budget of virtual time: steps and sweeps wait on timers, which virtual time fast-forwards
        p = subprocess.run([CHROME] + FLAGS + [f"--user-data-dir={prof}", "--virtual-time-budget=120000", "--window-size=1280,1600",
                            "--dump-dom", t.as_uri()], capture_output=True, text=True, timeout=300)
    m = re.search(r'<pre id="__try">(.*?)</pre>', p.stdout, re.S)
    if not m:
        print("ERROR  the self-test did not finish; the page may hang or throw at load")
        sys.exit(1)
    res = json.loads(html.unescape(m.group(1)))
    flags = 0
    for line in p.stderr.splitlines():
        if "CONSOLE" in line and "chrome-extension://" not in line and "browser is shutting down" not in line and not ("fetching the script" in line and "source:  (0)" in line) and re.search(r"error|Uncaught|explain-viz", line, re.I):
            print("JSERR  " + line.strip()[:300]); flags += 1
    for e in res["errs"]:
        print("JSERR  " + e[:300]); flags += 1
    for f in res["figs"]:
        print(f"\n#{f['id']}  open: {f['open'] or '(no .read)'}")
        seen = nums(f["open"]) | nums(f["outs"])
        for i, s in enumerate(f["steps"], 1):
            st = s["step"]
            what = ", ".join(f"{k}={v}" for k, v in (st.get("set") or {}).items()) or ""
            if st.get("click"):
                what = (what + ", " if what else "") + "click " + st["click"]
            print(f"  step {i}: {what} → {s['read']}")
            seen |= nums(s["read"]) | nums(s["outs"]) | nums(json.dumps(st.get("set") or {}))
            for e in s["errs"]:
                print(f"  FLAG   step {i}: {e}"); flags += 1
            for x in s["missing"]:
                print(f"  FLAG   step {i}: expected \"{x}\" not in the read-out"); flags += 1
            if BAD.search(s["read"]):
                print(f"  FLAG   step {i}: read-out shows NaN/Infinity/undefined/null"); flags += 1
        for r in f["sweep"]:
            print(f"  sweep {r['name']}: min {r['min']}" + (f"  |  max {r['max']}" if r['max'] else ""))
            for end in ("min", "max"):
                if BAD.search(r[end]):
                    print(f"  FLAG   {r['name']} at {end}: read-out shows NaN/Infinity/undefined/null"); flags += 1
        if BAD.search(f["open"]):
            print("  FLAG   opening read-out shows NaN/Infinity/undefined/null"); flags += 1
        cap = f["caption"]
        if f["steps"]:
            unseen = sorted(n for n in nums(cap) if n not in seen)
            if unseen:
                print(f"  WARN   caption numbers no step showed: {', '.join(unseen)} (check them, or add the step to try.json)")
        elif "Try:" in cap and f["id"] in plan:
            pass
        elif "Try:" in cap:
            print("  WARN   the caption has a Try line but try.json has no steps for this figure")
    print(f"\n{'FAIL' if flags else 'OK'}    self-test: {flags} flag(s). Read the sweep lines: a read-out that cannot happen in the real world is a bug.")
    sys.exit(1 if flags else 0)


if __name__ == "__main__":
    main()
