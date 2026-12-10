#!/usr/bin/env python3
"""Test kit tools: run each tool's @demo in its own figure in headless Chrome.

Usage: python3 -I kit-test.py [name ...]      (no name: every tool in kit/)

Builds a temporary page from the shell with one figure per tool and the kit files the demos need, then runs the
demos one after another. Per tool it prints OK or FAIL. FAIL when the header has a problem, the @demo is missing or
still TODO, any JS error happens while that demo runs (thrown, console.error, unhandled rejection, a demo that does
not finish in 8 s), or, for a k tool, the demo adds nothing to k.scene. Exit 1 on any FAIL.
"""
import html
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kitlib  # noqa: E402

HERE = Path(__file__).resolve().parent
SHELL = HERE.parent / "assets" / "shell.html"
THREE_URL = "https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"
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

# runs before the V script: every error goes to the tool whose demo runs now
HOOK = """<script>
window.__kt = {res: {}, cur: null, page: []};
const __rec = m => { const c = __kt.cur; m = String(m).slice(0, 300); if (c) (__kt.res[c] = __kt.res[c] || {errs: []}).errs.push(m); else __kt.page.push(m); };
addEventListener('error', e => __rec(e.message || e));
addEventListener('unhandledrejection', e => __rec('unhandled rejection: ' + ((e.reason && e.reason.message) || e.reason)));
{ const ce = console.error; console.error = (...a) => { __rec(a.map(x => (x && x.message) || String(x)).join(' ')); ce.apply(console, a); }; }
</script>"""

FIG = """<figure class="viz" id="t-{n}"><div class="stage"><canvas></canvas><p class="read">{n}</p></div>
<div class="ctrls"><button class="btn ghost" type="button" data-act="reset">Reset</button></div><figcaption>{n}</figcaption></figure>"""

RUN = {
    "scene": "async fig => {{ const k = V.scene3d(fig, {{radius: 5, target: [0, 0.3, 0]}}); const n0 = __count(k.scene);\n{demo}\n; k.render(); return __count(k.scene) - n0; }}",
    "draw": "async fig => {{ const cv = fig.querySelector('canvas'), W = cv.clientWidth, H = cv.clientHeight; cv.width = W; cv.height = H; const c = cv.getContext('2d');\n{demo}\n; return null; }}",
    "fig": "async fig => {{\n{demo}\n; return null; }}",
}

HARNESS = """
const __count = s => { let n = 0; s.traverse(() => n++); return n; };
const __tests = [__TESTS__];
setTimeout(async () => {
  for (const [name, run] of __tests) {
    __kt.cur = name;
    const r = __kt.res[name] = __kt.res[name] || {errs: []};
    try {
      r.added = await Promise.race([run(document.getElementById('t-' + name)), new Promise((_, no) => setTimeout(() => no(new Error('the demo did not finish in 8 s')), 8000))]);
    } catch (e) { r.errs.push(String((e && e.stack) || e).split('\\n').slice(0, 2).join(' ').slice(0, 300)); }
    await new Promise(ok => setTimeout(ok, 250));   // late errors (animation frames, timers) still count for this tool
  }
  __kt.cur = null;
  const pre = document.createElement('pre'); pre.id = '__kt'; pre.textContent = JSON.stringify(__kt); document.body.append(pre);
}, 400);
"""


def main():
    all_tools = kitlib.tools()
    names = sys.argv[1:] or list(all_tools)
    unknown = [n for n in names if n not in all_tools]
    if unknown:
        print(f"ERROR  no such kit tool: {', '.join(unknown)}")
        sys.exit(2)
    fails, runnable = {}, []
    for n in names:
        t = all_tools[n]
        if t["problems"]:
            fails[n] = "header: " + "; ".join(t["problems"])
        elif not t["demo"] or t["demo"].startswith("TODO"):
            fails[n] = "no @demo (or still TODO)"
        else:
            runnable.append(n)
    if runnable:
        demos = " ".join(all_tools[n]["demo"] for n in runnable)
        need = kitlib.select(demos + " " + " ".join(f".{n}(" for n in runnable), all_tools)
        tests = ",\n".join(f"[{json.dumps(n)}, {RUN[all_tools[n]['kind']].format(demo=all_tools[n]['demo'])}]" for n in runnable)
        page = (SHELL.read_text(encoding="utf-8")
                .replace("{{TITLE}}", "kit test").replace("{{SEARCH}}", "kit test").replace("{{FONTS}}", "")
                .replace("{{THEME_CSS}}", "").replace("{{GLOSSARY_JSON}}", "[]")
                .replace("{{LIBS}}", f'<script src="{THREE_URL}"></script>')
                .replace("{{KIT}}", kitlib.block(need, all_tools))
                .replace("{{VIZ_JS}}", HARNESS.replace("__TESTS__", tests))
                .replace("{{BODY}}", HOOK + "\n" + "\n".join(FIG.format(n=n) for n in runnable)))
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as prof:
            f = Path(tmp) / "kit-test.html"
            f.write_text(page, encoding="utf-8")
            p = subprocess.run([CHROME] + FLAGS + [f"--user-data-dir={prof}", "--virtual-time-budget=120000", "--window-size=1000,1400",
                                "--dump-dom", f.as_uri()], capture_output=True, text=True, timeout=300)
        m = re.search(r'<pre id="__kt">(.*?)</pre>', p.stdout, re.S)
        if not m:
            print("ERROR  the test page did not finish; a demo may hang or the page threw at load")
            for line in p.stderr.splitlines():
                if "CONSOLE" in line:
                    print("  " + line.strip()[:300])
            sys.exit(1)
        res = json.loads(html.unescape(m.group(1)))
        for e in res.get("page", []):
            print("PAGE   " + e)
        for n in runnable:
            r = res["res"].get(n, {"errs": ["no result"]})
            if r["errs"]:
                fails[n] = "JS error: " + " | ".join(r["errs"][:3])
            elif all_tools[n]["kind"] == "scene" and not (r.get("added") or 0) > 0:
                fails[n] = "the demo added nothing to k.scene"
            else:
                extra = f"  (+{r['added']} objects in the scene)" if all_tools[n]["kind"] == "scene" else ""
                print(f"OK     {all_tools[n]['ns']}.{n} [{all_tools[n]['status']}]{extra}")
    for n, why in fails.items():
        print(f"FAIL   {n}: {why}")
    print(f"\n{'FAIL' if fails else 'OK'}    {len(names) - len(fails)} of {len(names)} tools pass")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
