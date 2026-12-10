# Visualizations: how to pick them and how to build them

## Contents
1. Pick the idea first, then the picture
2. Concept shape → picture → knobs (table)
3. Rules that keep a viz simple
4. Markup for one figure
5. The `V` helpers
6. Touch and drag
7. When another library earns its place

## 1. Pick the idea first, then the picture

**Draw in 3D by default.** Every viz that shows a thing, a place, a mechanism or a motion is a realistic three.js scene made with `V.scene3d` (viz-3d.md): real materials, studio light, soft shadows, and a camera the reader turns and zooms. Use a flat `V.stage` drawing only for a chart with axes (a curve, a trade-off, a distribution) or a still `data-static` diagram. One page can mix them: a 3D anchor and mechanism, then a 2D chart for the numbers.

Write down the 2-4 ideas a newcomer must get. One viz per idea that is easier to *see* than to *read*. An idea that is only a definition gets text, not a viz.

Ask for each idea: "What would a teacher draw on the whiteboard, and what would they wiggle?" The thing they wiggle is the knob. The thing that moves in reply is the lesson.

The first viz is the **real-life anchor**: the everyday thing the reader already knows, drawn as that thing (an arm that lifts a cup, a ball thrown off a tower, a phone that loads a page). The reader moves it directly — drag the hand, the ball, the slider for the thing they would really change — and a linked inset beside it shows the hidden mechanism change at the same moment (the sarcomere shortens as the arm bends). It must teach the core idea by itself, even if the reader skips all the text. Topic with no physical thing (an algorithm, a law, a protocol)? Draw the everyday situation where people meet it (a login for hashing, a queue at a shop for TCP), with the same "move it, see the inside" link. The deeper viz below then zoom into what the inset showed.

## 2. Concept shape → picture → knobs

| The concept is... | Draw | Give the reader |
|---|---|---|
| A process over time (a request, a signal, a reaction) | Stations on one route, a token that travels | Play/pause, speed, a toggle that adds or removes one step |
| A cause and its effect (more X → more Y) | The thing itself changing, plus a small live chart of Y vs X with a dot at the current X | One slider for X, the Y value read out large |
| A trade-off (two forces pull against each other) | Two curves that cross, the sweet spot marked | A slider that moves the operating point; the cost of each side read out |
| Randomness, probability, statistics | Many small dots or runs that pile up into a shape | "Run 1", "Run 100", a slider for the odds, Reset |
| Structure, parts of a system | The system drawn as the real thing, layers you can switch on and off | Toggles for each layer or part; tap a part to name it |
| Geometry, space, motion, orbits | The object in space, to scale where it helps | Drag a handle, sliders for the 1-2 key quantities |
| Comparing options or methods | The same input shown side by side through each option | A segmented switch for the option, the same input slider for both |
| Growth, compounding, exponential | Stacked blocks or a curve that climbs, beside a straight-line version | Rate and time sliders, a toggle "linear vs compound" |
| An algorithm (sort, search, hashing) | The data as boxes, the step that runs now in the accent | Step, Play, speed, a new random input |
| Before vs after (a fix, a transform) | One drawing, a switch that flips it | One toggle, and the difference read out |
| Structure across scales (body → cell → molecule, galaxy → star → atom) | Nested zoom: each level drawn inside the last, the next level's box marked, a scale bar in everyday sizes ("a hair is 70 µm") | A zoom slider or level steps; the level name and its real size read out |
| A switch or control chain (signal → messenger → lock that opens) | The lock drawn at its own scale, closed and open; the chain as 3-4 stations above it | One toggle or slider for the signal; the lock opens and the effect starts |
| A chain of 3+ named steps (a signal relay, a pathway) | Stations on one route, each labelled with the name the text uses, a token that travels | Step / Play, and a toggle that breaks one link so the reader sees the chain stop there |

Not on the list? Use the whiteboard question from section 1.

### Cover every level
A mechanism usually has levels: **where** (the scales the page names), **how** (the mechanism), **what turns it on** (the switch), **how much** (the control or dose). Give each level the page explains its own viz, one idea per viz. The anchor viz is the top level; the levels below it explain its inset. A zoom starts at the scale the reader can see (the arm, the city) and gives each level an everyday size or a scale bar. A level that gets text only must not carry new names; if it needs 3+ new names, it needs a viz.

## 3. Rules that keep a viz simple

- One viz shows one idea. If the caption needs "and also", split it or cut it.
- At most 3 controls on one viz. Every control must change something you can see at once.
- Open in a state that already shows the point. The reader must learn something before they touch anything. An animated viz pre-runs its model for a few seconds at load (call `tick` in a loop before `V.anim`), so the first frame, a reader who has not scrolled to it yet, and a reduced-motion reader all see the effect, not a 0 or an empty graph.
- Set each knob's range to show where the simple rule breaks (too short as well as too long, too little as well as too much), or say the limit in the caption. Play must not teach a false trend.
- Read out the number that matters, large, in `.read` on the stage. Give the unit: one the text already explained, or an everyday one. A ratio or a made-up unit ("× one twitch") gets one worked example in the Try line. Every percent or ratio says "of what" in words, not in brackets: "24% of the strongest pull".
- A read-out or Try outcome that jumps more than the knob moved ("4 units on: about 10× the force") gives the reason in a few words ("because each new unit is bigger than the last").
- Label the parts on the drawing with real words ("server", "Earth"), not with letters that need a legend. Use the same words as the text. Keep the key words on a phone too: shorten other labels first.
- Every word, abbreviation or unit drawn on a stage is explained in the text before the figure or in its caption. No bare abbreviations ("ADP+P", "ACh"): write the plain word, or drop the label. The build warns on abbreviations that only the viz uses.
- Every mark type on the stage (each kind of line, dot, colour, state such as attached/free) has a name in a label or a short legend. Count the mark types in `draw` and the legend items: they match.
- A number the viz shows and a number the text gives agree, or the text says why ("the picture starts stretched, at 2.6 µm"). Write the `.read` HTML with the value of the opening state.
- Each "Try:" step must change what the reader sees from the state that the step before it leaves, and must name the result ("…force drops to zero"). Name each control as it reads at that step ("Pause" while it runs, not "Play"). Walk the steps in order in `viz.js` before you write them.
- Try-step wording:
  - A step that relies on a value an earlier step left says "keep X". A step that returns says "back to X".
  - A step after an option switch names the option and gives the change as before → after.
  - A step uses only rules that the text explained before it, or that the same caption explains.
  - A result that changes by a different factor than the knob, or crosses a number the text gave, has its because in the caption.
  - A threshold that the body names is reachable on the slider.
- Animate only when time is part of the idea. Otherwise draw still, and redraw on input.
- Give every viz a Reset when it has more than one control or a random run.
- The caption starts with `<b>Try:</b>` and names one thing to do and what to notice: "Try: push the speed past 8 km/s. The ball stops falling back."
- Use the theme colours by name: `V.color('--accent')`. One accent for the thing the knob moves; the rest stays quiet in `--ink` and `--muted`.
- Draw for a 360 px wide stage first. Below `W < 520`, use fewer labels and shorter words.
- In 3D: build the thing with true proportions and inner detail (fins, bolts, rims, flanges, seals), from real finishes (`k.mat`). Cut it open where the mechanism hides: a see-through `ghost` casing, or a cut-away with a switch to close it. Show flow and motion with `k.drops` particles, coloured by the quantity the caption names.
- In 3D: the opening camera frames the whole thing at 390 px and at 1280 px. Labels are `k.label` tags pinned to parts, at most 4-5, placed where no other label or the read-out box sits at 390 px. The zoom buttons, wheel and pinch come with `V.scene3d`; the caption says once "drag to turn, scroll or pinch to zoom".
- A simplification in the viz gets the same "Simplified" tag as the text (see writing.md).

## 4. Markup for one figure

Put this in `body.html`. Ids are `<figure id>-<knob>`, so they stay unique on the page.

```html
<figure class="viz" id="v1">
  <div class="stage">
    <canvas aria-label="A ball thrown sideways from a tall tower above the Earth"></canvas>
    <p class="read">Speed <b id="v1-out">6.0 km/s</b></p>
  </div>
  <div class="ctrls">
    <label class="ctl">Speed <input type="range" id="v1-speed" name="speed" min="2" max="11" step="0.1" value="6"><output for="v1-speed" data-dp="1" data-unit=" km/s"></output></label>
    <label class="sw"><input type="checkbox" role="switch" id="v1-air" name="air"> Air drag</label>
    <button class="btn" type="button" data-act="play">Pause</button>
    <button class="btn ghost" type="button" data-act="reset">Reset</button>
  </div>
  <figcaption><b>Try:</b> push the speed to 7.9 km/s. The ball falls all the way around.</figcaption>
</figure>
```

Other controls:

```html
<div class="seg" role="radiogroup" aria-label="Method">
  <label><input type="radio" name="method" value="a" checked> Method A</label>
  <label><input type="radio" name="method" value="b"> Method B</label>
</div>
```

- `data-static` on the `<figure>` marks a viz that has no control on purpose.
- Change the stage height on one figure with `style="height:..."` on `.stage`, for example `clamp(220px,40vw,320px)` for a flat timeline.
- Put two figures side by side only inside `.duo`; they stack on a phone.

## 5. The `V` helpers (defined in the shell)

| Call | What it does |
|---|---|
| `V.viz('v1', fig => {...})` | Runs one viz. An error shows "This picture did not load" in that figure only, and logs `explain-viz: v1 failed`. |
| `V.stage(el, draw)` | Sizes a `<canvas>` or `<svg>` to its box (device pixels for canvas). Calls `draw(ctxOrSvg, W, H)` on resize and theme change. Returns `s` with `s.redraw()`, `s.W`, `s.H`. |
| `V.controls(fig, onChange)` | Reads every input in the figure as `{name: value}` (range → number, checkbox → boolean, radio group → value). Calls `onChange(values)` once at start, on every input and on Reset. Fills each `<output for>`. |
| `V.anim(fig, tick, autoplay=true)` | rAF loop. `tick(dt)` gets seconds. Runs only while on screen and playing. Wires `[data-act=play]`. Starts paused under reduced motion. |
| `V.scene3d(fig, opts)` | A three.js scene in the figure's `<canvas>`: light, reflections, shadows, orbit camera, zoom buttons. Returns the kit `k` (parts, particles, labels). See viz-3d.md. |
| `V.chart(ctx, W, H, spec)` | A 2D chart inside `V.stage`'s draw: axes, grid, curves, lines, points, labels placed where they hit nothing. Returns `{X, Y}`. See viz-2d.md. |
| `V.cross(f, g, a, b)` | The x in [a, b] where curves f and g cross (bisection), or `null`. Use it for the working point; never type it by hand. |
| `V.legend(fig, {stops, min, max, unit, label})` | A colour-scale key in the bottom-left of the stage, for `k.colorMap`. Returns `{set(min, max)}`. |
| `V.timeline(fig, steps, {name, ms, start, label})` | Step buttons plus "Play steps" for a process. Call it before `V.controls`; the value key is `` `${fig.id}-${name}` ``. Returns `{go(i)}`. |
| More tools | `kit/INDEX.md` lists every kit tool, 3D and 2D, one line each. |
| `V.drag(el, {hit, move, end})` | Drag on a stage. `hit(x, y)` says if a press starts on the handle; only then the page stops scrolling and `move(x, y)` gets stage coordinates. |
| `V.color('--accent')` | The resolved colour string for canvas. Call it inside `draw`, so a theme change picks the new colour. |
| `V.clamp`, `V.lerp`, `V.fmt(n, dp)`, `V.rand(seed)` | Small maths helpers. `V.rand` is a seeded random, so a "Run" is repeatable after Reset. |

Rules for `viz.js`:
- Only `V.viz(...)` blocks at the top level. Declare every variable inside its block.
- `onChange` stores the values and calls `s.redraw()`. It never draws directly, because the stage size can be 0 at that moment.
- `draw` must be cheap: an animated viz calls `s.redraw()` from `tick`.

## 6. Touch and drag

- Use Pointer Events (`pointerdown`, `pointermove`, `pointerup`) and `el.setPointerCapture(e.pointerId)`. They cover mouse and touch.
- The stage has `touch-action: pan-y`, so a vertical swipe still scrolls the page on a phone. For a drag handle, set `touch-action: none` on the handle only.
- A drag target is at least 44 px. Draw a visible handle (a ring) so the reader knows it moves.
- Also give the same quantity a slider. Some readers never discover a drag.
- In a 3D scene a drag on empty space turns the camera; use `grab`/`drag` in `V.scene3d` (viz-3d.md) for a part the reader moves. Touch: a horizontal drag turns, a vertical swipe still scrolls the page, two fingers zoom.
- When the knob is a place, an angle or a length on the drawing (a joint, a stretch, a position), the reader must be able to drag the thing itself with `V.drag`. Keep the slider as a second way, and sync it (see below). Draw a ring on the handle and say "drag" in the Try step. Keep the ring and a short "drag" cue at phone width: a phone reader needs it most.
- The handle carries a label with the name its Try step uses ("drag the hand"), so the reader finds the thing the caption names.

```js
const slider = fig.querySelector('#v1-k');
V.drag(s.el, {
  hit: (x, y) => Math.hypot(x - hand.x, y - hand.y) < 30,        // 44 px target or more
  move: (x, y) => { slider.value = toValue(x, y); slider.dispatchEvent(new Event('input', {bubbles: true})); }
});
```

## 7. When another library earns its place

Plain canvas covers the 2D charts. Load another library only when it does real work:
- A real map or a force layout: d3 from cdnjs, pinned (`https://cdnjs.cloudflare.com/ajax/libs/d3/7.8.5/d3.min.js`).

Add the URL to `meta.json` `libs`. The build refuses other hosts and unpinned versions. Remote images, fetch to other sites, alert/confirm/prompt and window.open do not work in Artifakti's sandbox (see rules.md).

## Where the rest is

- `viz-3d.md`: `V.scene3d` and a worked example. Read it when the plan has a 3D viz (almost always).
- `kit/INDEX.md`: every kit tool (gears, cut-aways, arrows, colour maps, step buttons, charts), one line each.
- `viz-2d.md`: `V.chart`, a canvas example and an SVG example. Read it when the plan has a chart or a flat drawing.
- Never read `assets/shell.html`, `scripts/build.py` or `kit/*.js`. These tables and `kit/INDEX.md` are the full API. If a call is missing, write a page-only helper in `viz.js`.
