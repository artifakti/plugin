# Converting Claude artifacts

An artifact that's already a whole HTML page only needs the checks in rules.md. An artifact written as a React component (`.jsx` or `.tsx`, with `export default function App()`) has to become a plain HTML page, because the site runs no build step and refuses `.jsx`, `.tsx` and `.ts` files.

## The approach

Keep one `index.html` with React from esm.sh and the JSX rewritten as `htm` tagged templates, which need no compiler:

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Title of the visualization</title>
    <!-- Only if the artifact uses Tailwind classes -->
    <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4.1.13"></script>
    <script type="importmap">
      {
        "imports": {
          "react": "https://esm.sh/react@19.1.1",
          "react-dom/client": "https://esm.sh/react-dom@19.1.1/client",
          "htm": "https://esm.sh/htm@3.1.1"
        }
      }
    </script>
  </head>
  <body>
    <div id="root"></div>
    <script type="module">
      import { createElement, useState } from "react";
      import { createRoot } from "react-dom/client";
      import htm from "htm";
      const html = htm.bind(createElement);

      function App() {
        const [count, setCount] = useState(0);
        return html`<button className="p-4" onClick=${() => setCount(count + 1)}>
          Clicked ${count} times
        </button>`;
      }

      createRoot(document.getElementById("root")).render(html`<${App} />`);
    </script>
  </body>
</html>
```

## Step by step

1. **Imports:** list every package the component imports in the import map, from `https://esm.sh/<package>@<exact version>`. Add `?external=react,react-dom` to packages that use React (`https://esm.sh/recharts@2.15.4?external=react,react-dom`) so they share the page's one copy of React, and put `react-dom` in the import map too.
2. **JSX to `htm`:**
   - `<div className="a">` becomes `` html`<div className="a">` ``
   - `{value}` becomes `${value}`, also in attributes: `onClick=${handle}`
   - components: `<Chart data={d} />` becomes `<${Chart} data=${d} />`, and `</Chart>` becomes `<//>`
   - fragments `<>…</>`: return an array, or a single wrapping element
   - lists: `${items.map((item) => html`<li key=${item.id}>${item.name}</li>`)}`
3. **TypeScript:** remove types, interfaces, `as` casts and generic parameters, so it's plain JavaScript.
4. **`export default`:** remove it, and render the component with `createRoot`.
5. **Tailwind classes:** keep them, and add the `@tailwindcss/browser` script above. Never use `cdn.tailwindcss.com`, which isn't an allowed host.
6. **Common artifact imports:**
   - `lucide-react`: `https://esm.sh/lucide-react@0.544.0?external=react`, used as `<${Heart} size=${16} />`
   - `recharts`: `https://esm.sh/recharts@2.15.4?external=react,react-dom`
   - `d3`, `three`, `lodash`, `mathjs`: from esm.sh by their package names, at exact versions
   - shadcn/ui (`@/components/ui/...`): these aren't packages. Write small plain elements with Tailwind classes in their place.
7. **`window.storage` and other artifact-only APIs:** replace them with `localStorage`, within the limits in rules.md, or remove them.
8. **Forms:** a `<form onSubmit=${…}>` works if its handler calls `event.preventDefault()` first. Forms never send anything anywhere in the sandbox, so a form that expects to post its data needs that part removed.
9. **Outside calls:** artifacts may call `window.claude.complete` or other APIs. They can't run on the site: remove the feature, or replace it with data written into the page.

## Alternatives

- **Vanilla JavaScript:** for a small component, rewriting it as plain DOM code is often simpler and faster to load than React.
- **In-browser Babel** (`@babel/standalone` from unpkg with `<script type="text/babel">`) works in the sandbox, but it's slow on phones and heavy to load. Prefer `htm`.
- **A build step on the author's computer** (such as Vite) works too, if its output is plain JavaScript and every path in it is relative: set `base: "./"` in Vite's config, and upload the `dist` folder.
