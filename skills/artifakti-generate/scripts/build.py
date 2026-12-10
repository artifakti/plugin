#!/usr/bin/env python3
"""Build one explainer page from its source folder and check it.

Usage: python3 -I build.py <src-dir> <out.html>

<src-dir> holds:
  meta.json      {"title": "...", "search": "2-4 sentences", "fonts": "<Google Fonts css URL or empty>", "libs": ["<script URL>"]}
  theme.css      the page look (plan comment + CSS variables + page-only rules)
  body.html      the sections; terms are written [[id]] or [[id|shown text]]
  glossary.json  [{"id", "term", "short", "example"?, "see"?: [ids]}]
  viz.js         V.viz('<figure id>', fig => {...}) blocks

The kit tools (kit/*.js) that viz.js calls are added to the page, with their @uses; kit/INDEX.md is rewritten on every build.
Exit 1 on any error. Warnings do not stop the build.
"""
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kitlib  # noqa: E402

SHELL = Path(__file__).resolve().parent.parent / "assets" / "shell.html"
LIB_HOSTS = ("https://cdnjs.cloudflare.com/", "https://cdn.jsdelivr.net/npm/", "https://unpkg.com/")
THREE_URL = "https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"  # last UMD build on cdnjs; V.scene3d uses its API
TERM = re.compile(r"\[\[([a-z0-9-]+)(?:\|([^\]]+))?\]\]")

errors, warnings = [], []


def err(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def read(src, name):
    p = src / name
    if not p.is_file():
        err(f"missing {name}")
        return ""
    return p.read_text(encoding="utf-8")


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    src, out = Path(sys.argv[1]), Path(sys.argv[2])

    meta_raw, theme, body, gloss_raw, viz = (read(src, n) for n in
                                             ("meta.json", "theme.css", "body.html", "glossary.json", "viz.js"))
    try:
        meta = json.loads(meta_raw or "{}")
    except ValueError as e:
        err(f"meta.json does not parse: {e}")
        meta = {}
    try:
        gloss = json.loads(gloss_raw or "[]")
    except ValueError as e:
        err(f"glossary.json does not parse: {e}")
        gloss = []

    title = str(meta.get("title", "")).strip()
    if not title:
        err("meta.json: title is empty")
    elif len(title.split()) > 6:
        warn(f"title has {len(title.split())} words; keep it to 2-6")

    search = str(meta.get("search", "") or "").strip()
    if not search:
        warn("meta.json: search is empty; write 2-4 plain sentences for <meta name=\"description\">")
    elif len(search) > 600:
        warn(f"meta.json: search has {len(search)} characters; keep it under 600")

    fonts = str(meta.get("fonts", "") or "").strip()
    if fonts and not fonts.startswith("https://fonts.googleapis.com/"):
        err("meta.json: fonts must be a https://fonts.googleapis.com/ URL")
    libs = list(meta.get("libs", []) or [])
    if re.search(r"V\.scene3d\(|\bTHREE\.", viz) and not any("three" in str(u) for u in libs):
        libs.insert(0, THREE_URL)   # 3D viz: load the pinned three.js build that V.scene3d is written for
    for u in libs:
        if not str(u).startswith(LIB_HOSTS):
            err(f"lib not on an allowed host: {u}")
        if re.search(r"@latest|/latest/", str(u)):
            err(f"lib must pin an exact version: {u}")

    # glossary
    ids = {}
    for i, g in enumerate(gloss):
        if not isinstance(g, dict):
            err(f"glossary[{i}] is not an object")
            continue
        for f in ("id", "term", "short"):
            if not str(g.get(f, "")).strip():
                err(f"glossary[{i}] has no {f}")
        gid = str(g.get("id", ""))
        if not re.fullmatch(r"[a-z0-9-]+", gid):
            err(f"glossary id '{gid}' must be lowercase letters, digits and hyphens")
        if gid in ids:
            err(f"glossary id '{gid}' appears twice")
        ids[gid] = g
        if len(str(g.get("short", "")).split()) > 45:
            warn(f"glossary '{gid}': short meaning has more than 45 words")
    for g in gloss:
        for s in g.get("see", []) or []:
            if s not in ids:
                err(f"glossary '{g.get('id')}': see-also '{s}' is not a glossary id")

    # terms in the body, in order of first use
    order = []

    def term(m):
        gid, shown = m.group(1), m.group(2)
        if gid not in ids:
            err(f"body uses [[{gid}]] but the glossary has no such id")
            return html.escape(shown or gid)
        if gid not in order:
            order.append(gid)
        t = str(ids[gid]["term"])
        text = shown if shown else (t if re.search(r"[A-Z]", t[1:]) else t.lower())  # keep ATP, DNA
        return f'<button type="button" class="t" data-t="{gid}">{text}</button>'

    # new-word budget: first uses per paragraph (<p>/<li>/caption) and per section; Deeper boxes are exempt
    seen, para_new, sec_new = set(), {}, {}
    block_re = re.compile(r"<(p|li|figcaption|h[1-3])\b|<(section|header|footer)\b|<details[^>]*\bdeeper\b|</details>")
    marks = [(m.start(), m) for m in block_re.finditer(body)] + [(m.start(), None) for m in TERM.finditer(body)]
    para, sec, in_deeper, para_txt, sec_txt = 0, 0, False, "", ""
    for pos, m in sorted(marks, key=lambda x: x[0]):
        if m is not None:
            if m.group(2):
                sec += 1
                h = re.search(r"<h[12][^>]*>([\s\S]*?)</h[12]>", body[pos:pos + 600])
                sec_txt = re.sub(r"<[^>]+>|\[\[[^|\]]+\|?|\]\]", "", h.group(1))[:50] if h else f"section {sec}"
            elif m.group(0).startswith("<details"):
                in_deeper = True
            elif m.group(0) == "</details>":
                in_deeper = False
            else:
                para += 1
                para_txt = re.sub(r"<[^>]+>|\[\[[^|\]]+\|?|\]\]", "", body[pos:pos + 200])[:60].strip()
            continue
        gid = TERM.match(body, pos).group(1)
        if gid in seen:
            continue
        seen.add(gid)
        if in_deeper:
            continue
        para_new.setdefault(para, [para_txt, []])[1].append(gid)
        sec_new.setdefault(sec, [sec_txt, []])[1].append(gid)
    for txt, g in para_new.values():
        if len(g) > 2:
            warn(f"{len(g)} new terms in one paragraph ({', '.join(g)}): '{txt}...'; keep 2, draw a chain, or move it to a Deeper box")
    for txt, g in sec_new.values():
        if len(g) > 4:
            warn(f"{len(g)} new terms in section '{txt.strip()}' ({', '.join(g)}); keep 4 at most")
    # a section (h2 to the next h2) that brings 3+ new terms and no figure: the reader gets names without a picture
    first_pos = {}
    for m in TERM.finditer(body):
        first_pos.setdefault(m.group(1), m.start())
    h2s = [m.start() for m in re.finditer(r"<h2\b", body)]
    for i, a in enumerate(h2s):
        b = h2s[i + 1] if i + 1 < len(h2s) else len(body)
        new = [g for g, p in first_pos.items() if a <= p < b]
        if len(new) >= 3 and "<figure" not in body[a:b]:
            h = re.sub(r"<[^>]+>|\[\[[^|\]]+\|?|\]\]", "", re.search(r"<h2[^>]*>([\s\S]*?)</h2>", body[a:b]).group(1))[:50]
            warn(f"section '{h.strip()}' brings {len(new)} new terms ({', '.join(new)}) and has no figure; draw them, or move some to the glossary")
    lede = re.search(r'class="lede"[^>]*>([\s\S]*?)</p>', body)
    if lede and re.search(r"<(b|strong|em)\b|style=", lede.group(1)):
        warn("the lede has bold, italic or coloured words; readers think they are tappable. Use [[term]] or plain text")

    # an aside or Deeper box refines the body, never contradicts it (writing.md)
    for aside in re.findall(r'<div class="aside">([\s\S]*?)</div>|<details[^>]*\bdeeper\b[^>]*>([\s\S]*?)</details>', body):
        hit = re.search(r"\b(not directly|actually|in fact|debate)\b", aside[0] or aside[1], re.I)
        if hit:
            warn(f"aside or Deeper box says '{hit.group(1)}': make the body fit the deeper fact")

    body_out = TERM.sub(term, body)
    if "[[" in body_out:
        err("body has a [[...]] that is not a valid term reference")
    if not order:
        err("body links no glossary term; the learning center would be empty")
    unused = [g for g in ids if g not in order]
    used_by_see = {s for gid in order for s in (ids[gid].get("see") or [])}
    for g in unused:
        if g not in used_by_see:
            warn(f"glossary '{g}' is never used in the body or in a see-also; remove it or link it")
    gloss_sorted = [ids[g] for g in order] + [ids[g] for g in unused]

    # visualizations
    figs = re.findall(r'<figure[^>]*class="[^"]*\bviz\b[^"]*"[^>]*>', body)
    fig_ids, static_ids = [], set()
    for tag in figs:
        m = re.search(r'\bid="([^"]+)"', tag)
        if not m:
            err(f"a figure.viz has no id: {tag}")
            continue
        fig_ids.append(m.group(1))
        if "data-static" in tag:
            static_ids.add(m.group(1))
    if not fig_ids:
        err("body has no <figure class=\"viz\">")
    for fid in fig_ids:
        if not re.search(r"V\.viz\(\s*['\"]" + re.escape(fid) + r"['\"]", viz):
            err(f"figure #{fid} has no V.viz('{fid}', ...) block in viz.js")
        block = body.split(f'id="{fid}"', 1)[1].split("</figure>", 1)[0]
        if fid not in static_ids and not re.search(r"<input|<select|data-act=", block):
            warn(f"figure #{fid} has no control; add one, or mark it data-static if it must stay still")
        if "<figcaption" not in block:
            warn(f"figure #{fid} has no figcaption telling the reader what to try")
    for f in fig_ids:
        chunk = next((c for c in viz.split("V.viz(")[1:] if c.lstrip()[1:].startswith(f + c.lstrip()[0])), "")
        if "V.scene3d(" not in chunk and "V.stage(" in chunk and not re.search(r"axis|chart|curve|plot", chunk, re.I):
            warn(f"figure #{f} is flat (V.stage); a 3D scene (V.scene3d) is the default unless it is a chart with axes")
    for m in re.finditer(r"V\.viz\(\s*['\"]([^'\"]+)['\"]", viz):
        if m.group(1) not in fig_ids:
            err(f"viz.js has V.viz('{m.group(1)}') but the body has no such figure")
    # radios with one name in two figures form ONE browser group: checking one unchecks the other figure's
    radio_figs = {}
    for fid in fig_ids:
        block = body.split(f'id="{fid}"', 1)[1].split("</figure>", 1)[0]
        for nm in set(re.findall(r'<input[^>]*type="radio"[^>]*\bname="([^"]+)"|<input[^>]*\bname="([^"]+)"[^>]*type="radio"', block)):
            radio_figs.setdefault(nm[0] or nm[1], []).append(fid)
    for nm, fs in radio_figs.items():
        if len(fs) > 1:
            err(f"radio name '{nm}' is used in figures {', '.join('#' + f for f in fs)}; they form one group. Prefix each name with the figure id")
    for ctl_id in re.findall(r'<(?:input|select)[^>]*\bid="([^"]+)"', body):
        if body.count(f'id="{ctl_id}"') > 1:
            err(f"id '{ctl_id}' appears more than once")

    prose_txt = re.sub(r"<[^>]+>", " ", body)
    for lit in re.findall(r"(['\"`])((?:(?!\1).){1,40})\1", viz):
        for ab in re.findall(r"\b[A-Z][A-Za-z]*[A-Z][A-Za-z]*\b|\b[A-Z]{2,}\b", lit[1]):
            if not re.search(r"\b" + re.escape(ab) + r"\b", prose_txt):
                warn(f"viz.js draws '{ab}' but the body text never explains it; explain it in the text or caption, or drop the label")

    # page rules
    for bad, why in ((r"\b(alert|confirm|prompt)\s*\(", "alert/confirm/prompt are blocked in Artifakti's sandbox"),
                     (r"\bfetch\s*\(\s*['\"]https?:", "fetch to other hosts is blocked"),
                     (r"window\.open\s*\(", "window.open fails for most viewers")):
        if re.search(bad, viz):
            err(f"viz.js: {why}")
    if re.search(r"<script", body, re.I):
        err("body.html has a <script>; put code in viz.js")
    if re.search(r'<a[^>]+href\s*=\s*["\']?(https?:)?//', body, re.I) or re.search(r'target\s*=\s*["\']?_blank', body + viz, re.I):
        err("links to other websites do not open in Artifakti's sandbox; name the source as plain text")
    if re.search(r'<img[^>]+src="https?:', body):
        err("remote images do not load; draw it or use a data: URI")
    if "{{" in body or "{{" in theme:
        err("an unfilled {{placeholder}} is left")
    if "/*" not in theme.split("{", 1)[0]:
        warn("theme.css should open with the design plan comment")

    # prose = body text outside figures; block ends become line breaks so a heading never joins the next sentence
    blocks = re.sub(r"</(h[1-6]|p|li|summary|figcaption|div|td|th)>", "\n", body_out)
    text = re.sub(r"<(script|style|svg|figure)[\s\S]*?</\1>", " ", blocks)
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    words = len(text.split())
    if words > 1300:
        warn(f"prose is {words} words; writing.md asks for 500-1300. Cut, or move detail into Deeper boxes or the glossary")
    long_sents = [x for line in text.split("\n") for x in re.split(r"(?<=[.!?])\s+", re.sub(r"[ \t]+", " ", line).strip()) if len(x.split()) > 28]
    if long_sents:
        warn(f"{len(long_sents)} sentence(s) over 28 words, first: '{long_sents[0][:90]}...'")

    # a word typed twice ("pump pump"), often next to a [[term]] link
    plain_all = html.unescape(re.sub(r"<[^>]+>", " ", blocks))
    for m in re.finditer(r"\b([A-Za-z]{3,})[ \t]+\1\b", plain_all, re.I):
        warn(f"word repeated: '{m.group(0)}'")

    # words the reader meets in a caption, read-out, control, recap or drawn label but that no prose or glossary entry introduces
    intro = text.lower() + " " + " ".join((str(g.get("term", "")) + " " + str(g.get("short", ""))) for g in gloss).lower()
    shown = " ".join(re.findall(r"<figcaption[\s\S]*?</figcaption>|<p class=\"read\"[\s\S]*?</p>|<label[\s\S]*?</label>", body))
    shown += " " + " ".join(re.findall(r'<ul class="recap">([\s\S]*?)</ul>', body))
    shown += " " + " ".join(m.group(2) for m in re.finditer(r"(?:label|fillText|textContent\s*=)\s*\(?\s*(['\"`])((?:(?!\1).){1,60})\1", viz))
    shown = html.unescape(re.sub(r"<[^>]+>|\[\[[a-z0-9-]+\||\]\]|\[\[|\$\{[^}]*\}", " ", shown)).lower()
    ui = {"try", "drag", "slide", "slider", "tap", "click", "press", "turn", "switch", "pick", "watch", "zoom", "scroll", "pinch",
          "pause", "play", "then", "notice", "move", "raise", "lower", "open", "close", "show", "shows", "back", "again", "until",
          "each", "every", "your", "from", "with", "into", "onto", "over", "under", "that", "this", "there", "their", "when", "what",
          "keep", "look", "find", "same", "more", "less", "most", "much", "very", "just", "only", "also", "both", "half", "full",
          "stop", "stops", "goes", "gets", "makes", "comes", "view", "side", "here", "near", "past", "above", "below", "about", "after",
          "before", "first", "next", "last", "high", "higher", "low", "lower", "fast", "faster", "slow", "slower", "left", "right",
          "blue", "green", "amber", "orange", "yellow", "purple", "grey", "gray", "black", "white", "dark", "light", "none", "zero"}
    unknown = sorted({w for w in re.findall(r"[a-z]{4,}", shown) if w not in ui and w[:5] not in intro})
    if unknown:
        warn(f"word(s) in captions, read-outs, controls, recap or drawn labels that no prose or glossary entry introduces (plain everyday words are fine): {', '.join(unknown[:12])}")

    # a 2D chart needs a sentence before it that says how to read it (what across and up mean)
    for fid in fig_ids:
        chunk = next((c for c in viz.split("V.viz(")[1:] if c.lstrip()[1:].startswith(fid + c.lstrip()[0])), "")
        if "V.chart(" in chunk or ("V.stage(" in chunk and "V.scene3d(" not in chunk and re.search(r"axis|chart|curve|plot", chunk, re.I)):
            before = body.split(f'id="{fid}"', 1)[0][-1500:]
            before = html.unescape(re.sub(r"<[^>]+>", " ", before)).lower()
            if not re.search(r"\b(axis|axes|across|horizontal|vertical|along the bottom|up the side|left to right|bottom edge)\b", before):
                warn(f"figure #{fid} is a chart, but the text before it never says how to read it (what goes across, what goes up, what the crossing means)")

    if errors:
        for e in errors:
            print("ERROR  " + e)
        for w in warnings:
            print("WARN   " + w)
        sys.exit(1)

    kit_all = kitlib.tools()
    kitlib.write_index(kit_all)
    for n, t in kit_all.items():
        if t["problems"]:
            warn(f"kit/{n}.js header: {'; '.join(t['problems'])}")
    kit_used = kitlib.select(viz, kit_all)
    shell = SHELL.read_text(encoding="utf-8")
    gl_json = json.dumps(gloss_sorted, ensure_ascii=False).replace("<", "\\u003c")
    page = (shell
            .replace("{{TITLE}}", html.escape(title))
            .replace("{{SEARCH}}", html.escape(search or title))
            .replace("{{FONTS}}", f'<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link rel="stylesheet" href="{html.escape(fonts)}">' if fonts else "")
            .replace("{{THEME_CSS}}", theme)
            .replace("{{GLOSSARY_JSON}}", gl_json)
            .replace("{{LIBS}}", "\n".join(f'<script src="{html.escape(u)}"></script>' for u in libs))
            .replace("{{KIT}}", kitlib.block(kit_used, kit_all))
            .replace("{{VIZ_JS}}", viz)
            .replace("{{BODY}}", body_out))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    for w in warnings:
        print("WARN   " + w)
    print(f"OK     {out}  ({len(page) // 1024} KB, {words} words, {len(order)} terms, {len(fig_ids)} viz, kit: {', '.join(kit_used) or 'none'})")


if __name__ == "__main__":
    main()
