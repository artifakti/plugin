---
name: artifakti-upload
description: >-
  Uploads a visualization to Artifakti as a private draft, or a new version of
  one of the user's visualizations, through the Artifakti connector (the MCP
  server at https://artifakti.org/mcp). One HTML page goes straight in the
  tool call; a folder goes as a zip with this skill's script. Use when the user
  asks to upload, send, post or update a visualization on Artifakti, or says
  yes to "upload it as a draft?" after the generate skill.
---

# Upload to Artifakti

Artifakti's connector has the tools for this (`upload_visualization`, `update_visualization`, `get_upload_status`, `list_categories` and more). If they aren't available, the user hasn't connected it yet: tell them how (below), or to upload on the site's upload page instead.

Uploads are always **drafts** (or, for an update, an unpublished version) that only the user sees. Never call `publish` unless the user asks for it in so many words.

## 1. Details

`upload_visualization` needs a title (under 100 characters), a description (two or three sentences), a category ID and tags (three to six, lowercase). Take them from what the generate skill suggested, or from the folder's `meta.json` or a `.json` file next to the page if there is one. Find the category's ID with `list_categories`. Set `made_with` to the AI tool used.

## 2. The files

- **One page** (one self-contained HTML file, such as the generate skill's `<topic-slug>.html`): send its whole text as `html`.
- **A folder** (an `index.html` at the top with its scripts, styles, images or data): call the tool with `send_folder: true`. It answers with an upload link that works once, for 10 minutes. Send the folder with this skill's script:

  ```
  node <this skill's folder>/scripts/upload-folder.mjs <folder> "<upload link>"
  ```

  It zips the folder (leaving out hidden files and `node_modules`) and sends it. Don't send a work folder with notes, screenshots or sources: only what the page needs. Then call `get_upload_status` with the `upload_id` to see the result.

For a new version of one of the user's visualizations, use `update_visualization` with its ID (`list_my_visualizations` lists them) in the same two ways.

## 3. Tell the user

Give the draft's address from the tool's answer, and say that they can preview it, change its details and publish it on the site (or ask you to publish it). Pass on any note about files the site left out, and anything the tool refused, in its own words.

## Connecting

In Claude Code, the user runs `claude mcp add --transport http artifakti https://artifakti.org/mcp`, then `/mcp` to sign in with Google and approve the connection. In Claude.ai, they add a custom connector with the address `https://artifakti.org/mcp`. They can disconnect it at any time on the site, under Connected AI tools in the account menu.
