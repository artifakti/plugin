# Artifakti plugin

The plugin for AI tools that makes interactive learning visualizations for [Artifakti](https://artifakti.org) and uploads them. It has two skills:

- **artifakti-generate:** researches a topic and builds an explainer page for someone who meets it for the first time: plain-English text, interactive visualizations (realistic 3D three.js scenes by default, with sliders, toggles and play/pause) and a Learning center that explains every technical word. The page is a single HTML file that follows the site's upload and sandbox rules, and the skill suggests a title, description, category and tags for the upload form. It also converts Claude artifacts written as React components into plain HTML.
- **artifakti-upload:** uploads a page or a folder to Artifakti as a private draft, or a new version of one of yours, through the Artifakti connector (below). A folder is zipped and sent by its script, `scripts/upload-folder.mjs` (Node.js 18 or later).

Without the connector, upload what the plugin makes on the site's upload page.

## Installing

In Claude Code, add the marketplace, then install the plugin:

```
/plugin marketplace add artifakti/plugin
/plugin install artifakti@artifakti
```

Then ask, for example, "Make an Artifakti visualization of how binary search works", or use `/artifakti:artifakti-generate`.

The generate skill runs Python 3 scripts that build and check the page, and takes screenshots with Google Chrome or Chromium if it finds one (set `CHROME` to its path otherwise).

## Connecting to Artifakti

The connector is Artifakti's MCP server, at `https://artifakti.org/mcp`. In Claude Code:

```
claude mcp add --transport http artifakti https://artifakti.org/mcp
```

Then run `/mcp`, choose artifakti and sign in: the browser opens Artifakti, where you sign in with Google and approve the connection. In Claude.ai, add a custom connector (Settings, Connectors) with the same address; other AI tools that support MCP with OAuth connect the same way.

Then ask, for example, "Upload it to Artifakti as a draft". Everything arrives as a draft only you see, until you publish it on the site (or ask the AI tool to). The connection acts as your account; disconnect it at any time under Connected AI tools in the site's account menu.

Other AI tools that read the shared skill format (`SKILL.md`) can use the folders in `skills/` directly: each one is complete on its own.

## What's here

- `.claude-plugin/plugin.json`: the plugin. `.claude-plugin/marketplace.json`: a marketplace with just this plugin, so this folder can be installed on its own.
- `skills/artifakti-upload/`: the upload skill and its script, `scripts/upload-folder.mjs`, which zips a folder and sends it to the upload link the connector gives.
- `skills/artifakti-generate/`: the generate skill: the page shell (`assets/`), ready-made 3D and chart tools (`kit/`), the build and check scripts (`scripts/`), and its guides in `references/`, including the rules in `references/rules.md` and the guide to converting artifacts in `references/converting-artifacts.md`.
- `LICENSE`: the MIT license.

## Keeping the rules up to date

The rules come from the site's real checks: the upload checks (`core/upload.ts`, `core/file-types.ts`, `core/zip.ts`), the content sandbox (`core/content-headers.ts`) and saving progress (`core/progress.ts`). When any of these change, change `skills/artifakti-generate/references/rules.md`. The site's tests (`tests/unit/plugin.test.ts`) fail when the rules' limits, file types or library hosts no longer match the code. Raise the version in `plugin.json` with each change, so installed copies update.

## License

MIT, see [LICENSE](LICENSE).
