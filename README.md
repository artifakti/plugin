# Artifakti plugin

The plugin for AI tools that makes interactive learning visualizations for [Artifakti](https://artifakti.org) and reviews them before they're published. It has two skills:

- **artifakti-generate:** researches a topic and builds an explainer page for someone who meets it for the first time: plain-English text, interactive visualizations (realistic 3D three.js scenes by default, with sliders, toggles and play/pause) and a Learning center that explains every technical word. The page is a single HTML file that follows the site's upload and sandbox rules, and the skill suggests a title, description, category and tags for the upload form. It also converts Claude artifacts written as React components into plain HTML.
- **review-visualization:** checks a visualization for broken rules, bugs and factual mistakes, and reports them privately to you. Nothing is sent to the site.

The plugin doesn't connect to Artifakti: you upload what it makes on the site's upload page.

## Installing

In Claude Code, add the marketplace, then install the plugin:

```
/plugin marketplace add artifakti/plugin
/plugin install artifakti@artifakti
```

Then ask, for example, "Make an Artifakti visualization of how binary search works", or use `/artifakti:artifakti-generate` and `/artifakti:review-visualization`.

The generate skill runs Python 3 scripts that build and check the page, and takes screenshots with Google Chrome or Chromium if it finds one (set `CHROME` to its path otherwise).

Other AI tools that read the shared skill format (`SKILL.md`) can use the folders in `skills/` directly: each one is complete on its own.

## What's here

- `.claude-plugin/plugin.json`: the plugin. `.claude-plugin/marketplace.json`: a marketplace with just this plugin, so this folder can be installed on its own.
- `skills/artifakti-generate/`: the generate skill: the page shell (`assets/`), ready-made 3D and chart tools (`kit/`), the build and check scripts (`scripts/`), and its guides in `references/`, including the rules in `references/rules.md` and the guide to converting artifacts in `references/converting-artifacts.md`.
- `skills/review-visualization/`: the review skill, with a copy of the same `references/rules.md`.
- `LICENSE`: the MIT license.

## Keeping the rules up to date

The rules come from the site's real checks: the upload checks (`core/upload.ts`, `core/file-types.ts`, `core/zip.ts`), the content sandbox (`core/content-headers.ts`) and saving progress (`core/progress.ts`). When any of these change, change `skills/artifakti-generate/references/rules.md` and copy it over the review skill's copy. The site's tests (`tests/unit/plugin.test.ts`) fail when the rules' limits, file types or library hosts no longer match the code, or the two copies differ. Raise the version in `plugin.json` with each change, so installed copies update.

## License

MIT, see [LICENSE](LICENSE).
