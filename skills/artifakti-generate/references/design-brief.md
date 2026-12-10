# Design brief for an explainer page

This brief holds the design rules for this skill. The page must also follow Artifakti's rules in `rules.md`.

The shell already does these, so do not redo them: viewport meta, `<title>` and search meta (from meta.json), the light/dark/system theme, the 16 px side gutter, no sideways scroll at 360 px, the Learning center drawer, the styled controls (44 px targets, focus states), the zoom buttons on 3D scenes.

## The plan: six lines at the top of theme.css

```
/* VOICE everyday (learning): the idea shows in colour fields, type and the picture; working parts stay clear
   IDEA the real thing from this subject's world the page behaves like (a pump-room gauge, a field notebook)
   PICTURE the first viz: the mechanism working, large, its parts drawn as the recognisable things they are
   COLOUR ground, ink, two or three working colours
   TYPE display face + text face
   LAYOUT first screen on a laptop and on a phone */
```

## Picture

- The first viz is the picture. It takes 35-55% of the first screen and fills its box. Its opening state already shows the point.
- Every step of the explanation below gets its own drawing beside its text.
- It explains itself without a legend or a paragraph.

## Colour

- If the subject has colours of its own (water, sky, blood, rust, circuit boards), they lead, pushed to a clear, particular shade.
- Commit: pure white, a deep tone or a real colour. Not pale blue-grey with a timid blue or teal.
- One colour dominates, one supports, one sharp accent marks what matters. Neutrals lean toward the dominant hue.
- Use it in large flat fields that reach the screen edges, and carry it to the last section.
- Text is plainly dark on light or light on dark, small labels too, with no pattern behind it.
- The dark theme is the same idea at night: every colour is `light-dark(light, dark)`.
- If the subject brings no colours (software, business, data), use: Geist 500 + Geist, aluminium #e9eaec, black, orange #ff4f00 pointer, night #141517.

## Type

- Take it from the subject's own lettering, from Google Fonts, with a fallback.
- Four sizes. Title 32-52 px, line-height 1.05, tracking -.02em. Body 16-17 px, under 70 characters a line. Nothing below 13 px. Labels in sentence case.

## Layout

- The first screen is one balanced composition with no holes. On a phone the order is title, picture, controls, with the picture inside the first screen.
- Do not default to title left, picture right. Prefer the title across the top and the picture full width beneath it.
- Each section below uses the full width (text beside its graphic, or the graphic full width). No narrow column next to emptiness.
- Content up to 1240 px. At 720 px keep two columns where they fit; below 600 px stack.

## Drawing

- Every label has its own clear space, with no mark over it. A 2D chart: one scale that the data fills, direct labels, one series in the accent and the rest quiet, few gridlines, axis text at 14 px.
- 2D shapes: few confident shapes, each with a base, a shadow plane and a light edge. Repeat detail with a loop.
- One purposeful motion, tied to the picture or the reader's action, complete at rest, off under prefers-reduced-motion (the shell handles the pause).

## Leave out

Tracked capitals or monospace eyebrows, 01/02/03, a coloured or italic word in the title, accent bars on cards, big soft shadows, cream with a serif and rust, navy or black with amber or neon, purple gradients, Bricolage Grotesque, emoji icons, slogans, em-dash asides, everything centred.

## Substance

A striking page thinner than a plain one loses. Cover the topic at the depth an expert would teach a newcomer: real terms and units, typical numbers with "about" or a source, the step that makes it click. Check every number, sum and plural.
