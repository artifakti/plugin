"""Kit library helpers: read the kit/*.js headers, pick the tools a page uses, write kit/INDEX.md.

Used by build.py and kit-test.py. One tool per file, kit/<name>.js, with this header:
  // @kit k.<name>(<args>) -> <returns>
  // One line: what it is and how to use it.
  // @status stable|draft
  // @tags generic ...
  // @uses k.other              (optional)
  // @by <page or kit version>
  // @demo-kind scene|draw|fig (optional; k tools: scene, V tools: fig)
  // @demo <code>
"""
import re
from pathlib import Path

KIT_DIR = Path(__file__).resolve().parent.parent / "kit"
NAME = re.compile(r"[a-z][a-zA-Z0-9]*")
# names the shell already defines on k or V; a kit tool must not take them
CORE = {"k": {"T", "scene", "cam", "renderer", "sun", "labels", "before", "render", "label", "ray", "reset", "color", "mat", "box", "cyl",
              "ball", "setTube", "tube", "path", "at", "shadows", "drops", "view", "W", "H"},
        "V": {"color", "stage", "anim", "controls", "viz", "drag", "scene3d", "clamp", "lerp", "rand", "fmt", "reduce", "niceStep"}}


def parse(path):
    """Header of one kit file as a dict, with 'problems' listing what is wrong with it."""
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    t = {"name": path.stem, "file": path, "ns": "", "sig": "", "desc": "", "status": "", "tags": [], "uses": [], "by": "",
         "demo": "", "kind": "", "problems": [], "code": text}
    m = re.match(r"//\s*@kit\s+(k|V)\.([A-Za-z0-9]+)(.*)$", lines[0] if lines else "")
    if not m:
        t["problems"].append("line 1 is not '// @kit k.<name>(...) -> ...' or '// @kit V.<name>(...)'")
        return t
    t["ns"], t["sig"] = m.group(1), f"{m.group(1)}.{m.group(2)}{m.group(3).rstrip()}"
    if m.group(2) != path.stem:
        t["problems"].append(f"header names {m.group(2)} but the file is {path.name}")
    demo = []
    for ln in lines[1:]:
        if not ln.startswith("//"):
            break
        body = ln[2:].strip()
        tag = re.match(r"@([a-z-]+)\s*(.*)$", body)
        if not tag:
            if not t["desc"]:
                t["desc"] = body
            continue
        key, val = tag.group(1), tag.group(2).strip()
        if key == "status":
            t["status"] = val.split()[0] if val else ""
        elif key == "tags":
            t["tags"] = val.split()
        elif key == "uses":
            t["uses"] = [u.split(".", 1)[-1] for u in re.findall(r"[kV]\.[A-Za-z0-9]+", val)]
        elif key == "by":
            t["by"] = val
        elif key == "demo":
            demo.append(val)
        elif key == "demo-kind":
            t["kind"] = val
    t["demo"] = "\n".join(demo).strip()
    t["kind"] = t["kind"] or ("scene" if t["ns"] == "k" else "fig")
    if t["status"] not in ("stable", "draft"):
        t["problems"].append("@status must be stable or draft")
    if not t["desc"]:
        t["problems"].append("no one-line description on line 2")
    if not re.search(r"^KIT\." + t["ns"] + r"\." + re.escape(t["name"]) + r"\s*=", text, re.M):
        t["problems"].append(f"the file never sets KIT.{t['ns']}.{t['name']} = ...")
    if t["kind"] not in ("scene", "draw", "fig"):
        t["problems"].append("@demo-kind must be scene, draw or fig")
    return t


def tools():
    """All kit tools by name."""
    return {p.stem: parse(p) for p in sorted(KIT_DIR.glob("*.js"))}


def select(viz, all_tools=None):
    """Names of the tools a page's viz.js calls ('.<name>('), plus their @uses, transitively. Drafts included."""
    all_tools = all_tools if all_tools is not None else tools()
    want = [n for n in all_tools if re.search(r"\." + re.escape(n) + r"\(", viz)]
    out, todo = [], list(want)
    while todo:
        n = todo.pop(0)
        if n in out or n not in all_tools:
            continue
        out.append(n)
        todo.extend(all_tools[n]["uses"])
    return sorted(out)


def block(names, all_tools=None):
    """One <script> with the chosen kit files, each in its own block scope; empty string when none."""
    if not names:
        return ""
    all_tools = all_tools if all_tools is not None else tools()
    parts = [f"/* explain-viz kit: {', '.join(names)} */"]
    for n in names:
        parts.append("{\n" + all_tools[n]["code"].rstrip() + "\n}")
    parts.append("for (const [n, f] of Object.entries(KIT.V)) V[n] = f;")
    return "<script>\n" + "\n".join(parts) + "\n</script>"


def order_key(t):
    return (t["status"] != "stable", "generic" not in t["tags"][:1], t["name"].lower())


def write_index(all_tools=None):
    all_tools = all_tools if all_tools is not None else tools()
    rows = sorted(all_tools.values(), key=order_key)
    out = ["# Kit index",
           "",
           "Generated from the kit/*.js headers on every build; do not edit by hand.",
           "",
           "- Call a `k.` tool as `k.<name>(...)` on the `k` that `V.scene3d(fig, ...)` returns; call a `V.` tool as `V.<name>(...)`.",
           "- The build adds to the page only the tools that `viz.js` calls.",
           "- `draft` tools work, but no other page has tested them yet.",
           "- Missing a tool? Write a page-only helper in viz.js. Never edit the kit.",
           ""]
    for t in rows:
        if t["problems"] and not t["sig"]:
            out.append(f"- `{t['name']}` (broken header: {'; '.join(t['problems'])})")
            continue
        out.append(f"- `{t['sig']}` — {t['desc']} [{t['status'] or '?'}; {' '.join(t['tags']) or 'no tags'}]")
    (KIT_DIR / "INDEX.md").write_text("\n".join(out) + "\n", encoding="utf-8")
