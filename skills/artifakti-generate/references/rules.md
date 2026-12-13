# Artifakti's rules for visualizations

These are the site's real checks. The upload form refuses files that break the rules in "Files", and the content sandbox silently blocks what's listed under "Blocked", so a page that breaks those uploads fine but doesn't work.

## What a visualization is

- A page called `index.html` at the top of the folder, plus any files it uses: styles, scripts, images, fonts and data.
- A single HTML file is the simplest case. Uploaded on its own, it becomes `index.html` whatever it's called. Pasted code also becomes `index.html`.
- A folder or a zip with exactly one folder inside is unwrapped, so `my-page/index.html` counts as `index.html`.
- It's front-end only: everything runs in the visitor's browser. There's no server, no database and no account.

## Files

- At most **100 files** and **20 MB** in total.
- Allowed file types: `.html`, `.css`, `.js`, `.mjs`, `.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.avif`, `.svg`, `.woff2`, `.json`, `.csv`, `.txt`
- Refused:
  - audio (`.mp3`, `.wav`, `.ogg` and so on) and video (`.mp4`, `.webm` and so on): not supported yet. Make sound with the Web Audio API instead.
  - 3D model files (`.glb`, `.gltf`, `.obj`, `.stl` and so on): not supported yet. Build the shapes in code, for example with three.js geometry.
  - fonts other than WOFF2 (`.ttf`, `.otf`, `.woff`): convert them to WOFF2, or use Google Fonts.
  - `.htm` and `.xhtml`: pages must end in `.html`.
  - `.jsx`, `.tsx` and `.ts`: only plain JavaScript runs. Convert them first (see converting-artifacts.md in the create skill).
  - any other type.
- Hidden files and folders (starting with `.`, such as `.DS_Store` or `.git`), `__MACOSX`, `Thumbs.db` and `desktop.ini` are left out of the upload, so the page can't use them.
- Left out of the upload, with a short note naming them: leftovers that tools add and a page in a frame doesn't use. These are `favicon.ico` and other `.ico` icons, source maps (`.map`), Markdown notes (`.md`, such as `README.md`) and license files with no extension (`LICENSE`, `LICENCE`, `COPYING`). There's no need to delete them, but they aren't uploaded, so the page can't use them. To keep a license notice in the upload, name it `LICENSE.txt`.
- Any other file with no extension or of another type refuses the whole upload, so leave it out or rename it, such as notes as `.txt`.
- Paths:
  - relative, such as `images/diagram.png` or `./main.js`: never starting with `/`, and never with `..` going above the folder
  - the same in the code: a reference that goes above the folder, such as an import map's `"../build/three.module.js"` in a copied three.js example, finds nothing and the page stays blank. Copy the files into the folder and point to them there, such as `"./build/three.module.js"`, or load the library from a library host.
  - at most 200 characters, with no control characters, no `#`, `?` or `%`, and no folder name ending in `:` (such as `C:`)
  - matching the file names exactly, including upper and lower case. Lowercase names with hyphens (`step-2.png`) avoid mistakes.
  - each file once.

## What works in the sandbox

The page runs in a sandboxed frame on a separate domain, with no origin of its own. These work:

- its own files, by relative path: `<img src>`, `<link href>`, `<script src>`, `@font-face`, script modules (`import "./lib.js"`), and `fetch("data.json")` for its own JSON, CSV and text files
- inline `<script>` and `<style>`, and `style` attributes
- scripts, styles and fonts from these library hosts only:
  - `https://cdnjs.cloudflare.com`
  - `https://cdn.jsdelivr.net`
  - `https://unpkg.com`
  - `https://esm.sh`
- Google Fonts: styles from `https://fonts.googleapis.com` and font files from `https://fonts.gstatic.com`
- images from its own files, and images the page makes itself (`data:` and `blob:` URLs, canvas). The page has no origin of its own, so its own images count as coming from another website when it reads their pixels: to draw one on a canvas and read it back (`getImageData`, `toDataURL`) or use it as a WebGL texture, set `crossOrigin = "anonymous"` on the image (or `crossorigin="anonymous"` on the `<img>`) before its `src`. Without it, reading the pixels and `texImage2D` throw a `SecurityError`. three.js's `TextureLoader` and p5's `loadImage` already do this.
- canvas, SVG, WebGL, CSS animations, pointer, touch and keyboard events
- forms: the `submit` event fires, so a `<form>` with a submit handler that calls `event.preventDefault()` works, on Enter and on a submit button. Nothing is ever sent anywhere: a form that isn't stopped with `preventDefault()` sends nothing, and if its `action` is another website, the visualization is replaced by the browser's error page. Always handle `submit` and call `preventDefault()` first.
- running text as code: `eval`, `new Function`, `setTimeout` or `setInterval` with a string, and libraries that compile code or templates in the browser, such as Vue's full build, Alpine.js, lodash's `_.template` and d3's `d3.csv`, `d3.tsv` and `d3.csvParse`
- WebAssembly compiled from bytes in the page's own code (`WebAssembly.instantiate`), such as a library that includes its WebAssembly in its JavaScript (for example Rapier's `@dimforge/rapier3d-compat` from jsDelivr, which three.js's `RapierPhysics` uses). A `.wasm` file can't be uploaded, and can't be fetched from a library host, so libraries that download one (such as Pyodide, ammo.js's `ammo.wasm.js` or Babylon.js's Havok physics) don't work: pick a build that includes its WebAssembly, or a library in plain JavaScript.
- sound made with the Web Audio API, started from a click or tap
- full screen (the site has a Full screen button, and `element.requestFullscreen()` works)
- `localStorage` and `sessionStorage`, for small saved progress (see "Saving progress")

Pin each library to an exact version, such as `https://cdn.jsdelivr.net/npm/d3@7.9.0/dist/d3.min.js`, so it never changes under the page.

## Blocked

These fail, usually without any message the visitor sees:

- **Any outside connection:** `fetch`, `XMLHttpRequest`, `WebSocket`, `EventSource` and `navigator.sendBeacon` to anything but the page's own files. No APIs, AI models, analytics, maps or tile servers, and no loading data from another website. Put the data in the page or in a JSON or CSV file uploaded with it.
- **Images, audio and video from other websites,** including image CDNs and hot-linked pictures. Upload the image with the page, or draw it with SVG or canvas.
- **Scripts, styles and fonts from any host not listed above,** such as `cdn.tailwindcss.com`, `code.jquery.com`, `ajax.googleapis.com`, `cdn.plot.ly` or `cdn.babylonjs.com`. Load the same library from jsDelivr, unpkg, cdnjs or esm.sh instead.
- **Web Workers**, including workers made from a `blob:` URL. Do the work on the main thread, in small pieces if it's slow.
- **Frames:** `<iframe>`, `<embed>` and `<object>`.
- **`<audio>` and `<video>`,** including `new Audio()`, even from `data:` and `blob:` URLs: they never play. Make sound with the Web Audio API.
- **`alert`, `confirm` and `prompt`:** they're ignored and return at once (`confirm` returns `false`). Show messages and questions in the page.
- **Sending a form anywhere:** a form is never submitted to any address, its own page included (see "Forms" above).
- **Pop-ups and new tabs:** `window.open` and links with `target="_blank"` do nothing. Links to other websites can't be opened from the page, so name the source in text instead.
- **Changing the site's page:** redirecting or navigating the page around the frame.
- **Downloads** (`<a download>`, saving files), **the clipboard**, **cookies** and **IndexedDB**.
- **Pointer lock** (`requestPointerLock`, three.js's `PointerLockControls`): use dragging instead, such as three.js's `OrbitControls`.
- **Camera, microphone, location, notifications, device motion and orientation** and other permissions.

## The frame's height

- On its page, the site's frame grows to show the whole visualization when it's up to **20 screens** tall, so the site's page scrolls and the frame doesn't. A taller page gets a frame 20 screens tall and scrolls inside it.
- A page sized to the screen (`height: 100vh`) stays one screen tall. A page whose height grows with the screen's (a `100vh` or `min-height: 100vh` section plus more below it) keeps a frame about one screen tall and scrolls inside it: give long pages heights that don't depend on `vh`.

## Saving progress

- `localStorage` and `sessionStorage` work as usual in code, but the site stores the data for the page: up to **500 KB** per visualization, counted as the keys and values written as JSON text. Above that, `setItem` throws a `QuotaExceededError`, as a real browser does, so wrap saving in `try`/`catch`.
- Only the page the visualization opens with (`index.html`) saves. Other pages it links to start empty each time and keep their changes in memory only.
- `sessionStorage` is kept in memory only, until the visitor leaves.
- No IndexedDB, no cookies.
- Saved data is kept per visualization, not per version, so it survives new versions: store a format version with the data, and ignore or update data the page doesn't recognize instead of breaking.
- Visitors have a "Reset progress" button, so the page must also start well with nothing saved.
- Don't rely on the page's address (the part after `#`, or the query string) when it opens: the site uses it to pass the saved data.

## Phones and the frame

- On the site the page fills a frame about as wide as the content area and nearly as tall as the screen, and scrolls inside it if it's taller. Embeds on other websites are often 16:9. It must work from 375 px wide.
- Add `<meta name="viewport" content="width=device-width, initial-scale=1">`.
- Use pointer events (or both mouse and touch), make tap targets at least 44 px, and never hide something behind hover alone.
- Keyboard shortcuts work only after the visitor clicks into the frame, so every action needs a button too.
- Use relative sizes (`%`, `vw`, `vh`, `rem`, flexbox, grid) and size canvases to their container, also when the window is resized or goes full screen.
- The site's thumbnail is a 1280 × 720 screenshot of the page about a second after it loads, with no clicks, so the first screen should show the visualization, not only a Start button. It must finish loading within 15 seconds.

## The upload form

The author fills these in when uploading:

- **Title:** required, at most 100 characters.
- **Description:** optional, at most 5,000 characters: what it explains and who it's for.
- **Category:** required, chosen from the site's list by searching its name, shown as a path such as `Computer science › Algorithms › Sorting`.
- **Tags:** at most 10, each at most 30 characters, stored in lowercase.
- **Made with:** Claude, ChatGPT, Gemini or Other, with an optional note of up to 100 characters.

## Content

- Everything visitors read and see must be correct: facts, numbers, formulas, code and the way the simulation behaves. Name the sources of data and facts in the page.
- No personal data, no tracking, nothing that asks visitors for passwords or payment details.
- Only images, data and code the author may share: their own, public domain, or under a license that allows it, credited in the page.
- The site's terms of use apply, including its content rules.
