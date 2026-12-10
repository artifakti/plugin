# Screenshot check subagent brief

The main session (or the build agent) reads only `shots/phone.png` (the first phone screen) and `shots/laptop.png`. A Sonnet subagent reads all the other shots and returns text. Read another shot yourself only to confirm one reported problem, at most 2 extra images per round.

Start one subagent with `model: "sonnet"` and `effort: "low"`, in the foreground, with this prompt (fill only the <...> parts):

```
Check the screenshots of an explainer page. Folder: <W>/shots. Read with the Read tool: phone-dark.png and every
phone-N.png tile (the whole page at 390 px, top to bottom). Do not read other files. Do not write files.
Known, not page faults (do not report): a grey strip at the right of the phone shots (the screenshot tool
frames the 390 px page in a wider window), blank space after the last section (shell padding), and the
floating "Learning center" button at the bottom right.
The page has these figures, in order: <id: one-line description of what each viz should show, for each figure>.

For each image, check and report only failures, as "image | figure or section | problem | where (top/middle/bottom, left/right)":
1. Anything runs off the right edge, or the page scrolls sideways.
2. A label crosses a mark, a line, another label, the read-out box or the zoom buttons; or the read-out box runs under the zoom buttons.
3. A 3D scene is blank, black, cut off, or its subject is too small to see the parts (under about 1/3 of the stage).
4. A figure does not show what its description says.
5. Text is hard to read: low contrast (dark theme too), text on a busy pattern, text under 13 px.
6. A control or button is cut, overlaps another, or a slider has no visible value.
7. The Learning center button covers text or a control.
8. Empty holes: a large blank area in a section or a figure.
End with one line: "N problems" (0 if none). Keep the whole answer under 300 words.
```


Then fix each reported problem in one round. Read a tile yourself only to confirm a problem you cannot place from the text.
