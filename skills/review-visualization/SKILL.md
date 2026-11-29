---
name: review-visualization
description: Reviews a visualization made for Artifakti before it's published, checking it against the site's upload and sandbox rules and for broken behavior and factual mistakes, and reports the problems privately to the author. Use when the user asks to review, check or proofread a visualization, HTML page or folder for Artifakti, or before uploading one.
---

# Review a visualization for Artifakti

Check a visualization before its author uploads or publishes it, and report what's wrong. The review is private: it's only for the user. Don't send anything to Artifakti or anywhere else, and don't upload anything.

## What to review

The user names a single HTML file, a folder with `index.html`, or a zip. If they don't, ask which one. Read every file in it: the pages, scripts, styles and data. List the images and fonts without reading them.

Read [references/rules.md](references/rules.md) first. It's the full list of the site's rules.

## What to check

1. **Upload rules,** which make the upload fail:
   - an `index.html` at the top (or a single HTML file)
   - only the allowed file types, at most 100 files and 20 MB in total (watch for files with no extension such as `README`; a build's `favicon.ico` and `.map` files, `.md` notes and `LICENSE`, `LICENCE` or `COPYING` are left out of the upload on their own, so mention them only if the page uses them)
   - safe relative paths, at most 200 characters
2. **Sandbox rules,** which make the page break on the site even though it uploads. Search the code, including inline scripts and styles:
   - every `http://`, `https://` and `//` address: scripts, styles and fonts only from the allowed library hosts and Google Fonts; images, audio, video and data never from outside
   - `fetch`, `XMLHttpRequest`, `WebSocket`, `EventSource` and `sendBeacon` to anything but the page's own files
   - `Worker`, `<iframe>`, `<embed>`, `<object>`, `<audio>`, `<video>`, `new Audio(`, `requestPointerLock` and `PointerLockControls`, and `.wasm` files or libraries that download one (such as Pyodide). `eval`, `new Function` and WebAssembly built from the page's own code work
   - `alert`, `confirm`, `prompt`, `window.open`, `target="_blank"`, `download` links, the clipboard
   - any `<form>` whose `submit` handler doesn't call `event.preventDefault()`, or that expects to send its data somewhere: forms never send anything in the sandbox
   - `document.cookie` and `indexedDB`
   - images drawn on a canvas whose pixels are read back (`getImageData`, `toDataURL`), or used as WebGL textures, without `crossOrigin = "anonymous"`
   - `localStorage` data that could grow past 500 KB, saving without `try`/`catch`, saving from a page other than `index.html`, code that breaks with nothing saved or with data from an older version, and code that reads the address's `#` or query string at startup
3. **Paths:** every relative path in the code points to a file that's there, with the same upper and lower case.
4. **Broken behavior:** read the code for bugs: errors on load, controls that do nothing, values that can go out of range, division by zero, animations that never stop or speed up, resizing, and state that isn't reset. If you can run it in a browser, do, and check the console. Remember that a page opened from the computer isn't sandboxed, so what's in step 2 may work there and still fail on the site.
5. **Phones:** the viewport tag, a layout that works at 375 px wide, touch support, no hover-only controls, and a button for every keyboard shortcut. The first screen should show the visualization before any click, since the thumbnail is a screenshot.
6. **Facts:** check every claim, number, formula, date, name and code sample shown to visitors, and whether the simulation behaves like the real thing. Say how sure you are, and which ones the author should check in a source.
7. **Clarity and accessibility:** whether a newcomer would understand what to do and what it shows; labels, contrast and text alternatives.

## Reporting

Report in the conversation, not in a file unless the user asks. Start with a one-line verdict: **ready to upload**, **ready after small fixes**, or **needs fixes before uploading**. Then list the problems, most serious first, grouped as:

- **Won't upload:** breaks an upload rule.
- **Won't work on the site:** blocked by the sandbox.
- **Bugs**
- **Factual mistakes**
- **Phones, clarity and accessibility**
- **Suggestions:** optional improvements, at most five.

For each problem, give the file and line, what's wrong in plain words, and the fix. Leave out empty groups. Don't change the files unless the user asks; if they do, fix them and review the changed parts again.
