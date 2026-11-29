---
name: create-visualization
description: Creates an interactive learning visualization ready to upload to Artifakti, as a single HTML file or a folder with index.html, following the site's upload and sandbox rules, and suggests its title, description, category and tags. Also converts Claude artifacts written as React components into plain HTML for Artifakti. Use when the user wants to make, convert or fix a visualization, explainer or simulation for Artifakti.
---

# Create a visualization for Artifakti

Artifakti hosts interactive visualizations that explain things. Each one runs in a strict sandbox, and the upload form checks its files. Make a visualization that uploads without errors and works there.

## Before you start

1. Read [references/rules.md](references/rules.md). It's the full list of the site's rules, and everything you make must follow it.
2. If you're converting a Claude artifact written as a React component (JSX or TSX), also read [references/converting-artifacts.md](references/converting-artifacts.md).
3. If the user hasn't said, ask briefly what it should explain and who it's for. Otherwise, go ahead.

## Making it

- **Choose the format:**
  - **a single HTML file** with inline CSS and JavaScript, for most visualizations. It's the easiest to upload: drag it in or paste its code.
  - **a folder** with `index.html` at the top, when it needs images, data files or a lot of code. Keep the files few and small, and refer to them by relative paths.
- **Teach one idea well.** Let the visitor change something and see the effect at once. Short labels and explanations in the page, a clear first step, and sensible starting values.
- **Everything in the page or the folder:** data, images and text. Libraries only from the allowed hosts, pinned to exact versions. No outside calls of any kind. Data as JSON is the simplest to load.
- **Show the visualization on the first screen** before any click, since the thumbnail is a screenshot of it.
- **Phones:** the viewport tag, a layout that works from 375 px wide, touch as well as mouse, and a button for every keyboard shortcut.
- **Saving progress,** if it helps (a quiz, a game, settings): `localStorage` with a small JSON object, a format version, and `try`/`catch` around saving.
- **Accessible:** real buttons and labels, enough contrast, and text alternatives for important images.
- **Correct:** check the facts, formulas and numbers, and that the simulation behaves the way the real thing does. Name the sources in the page.

## Checking it

Before you hand it over, go through rules.md once more and check, by searching the files:

- `index.html` is at the top, every file type is allowed, there are at most 100 files and 20 MB in total. Leftovers such as `favicon.ico`, `.map` and `.md` files and `LICENSE` are left out of the upload on their own, so the page mustn't need them.
- Every path is relative and matches a file exactly, including case.
- Every `http://` or `https://` address in the code is one of the allowed library or font hosts. No `fetch` or image from anywhere else.
- No workers, iframes, `<audio>`/`<video>`, pointer lock, `alert`/`confirm`/`prompt`, `window.open`, `target="_blank"`, cookies or IndexedDB, no `.wasm` files, and no library or function known to need them. `eval`, `new Function`, `d3.csv` and WebAssembly built from the page's own code are fine.
- Every `<form>` has a `submit` handler that calls `event.preventDefault()`. Forms never send anything anywhere.
- Images whose pixels the code reads, or that become WebGL textures, have `crossOrigin = "anonymous"`.
- Saved data stays well under 500 KB, and the page still works with nothing saved.

If you can, open the page in a browser to check that it runs without errors in the console. Opened from your computer, it isn't sandboxed, so outside calls, sending forms, pointer lock and reading image pixels may work there that won't work on the site: rely on the checks above for those.

## Handing it over

1. Save the file or the folder where the user asked, or in the current folder, named after the topic (`binary-search.html`, or a `binary-search/` folder).
2. Tell the user how to upload it: on Artifakti's upload page, drag in the file, the folder, or a zip of the folder, or paste a single page's code. It's saved as a private draft to preview before publishing.
3. Suggest the upload form's details, within its limits:
   - **Title:** under 100 characters
   - **Description:** two or three sentences on what it explains and who it's for
   - **Category:** a path such as `Mathematics › Geometry`, to search for in the form's category list
   - **Tags:** three to six, lowercase
   - **Made with:** the AI tool used
4. Mention anything the user should check themselves, such as facts you couldn't verify, and suggest running the review-visualization skill before publishing.
