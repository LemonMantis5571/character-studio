# Using Claude

The skills work as instructions for Claude Code and as custom skill uploads for Claude chat. Visual testing has been performed with OpenAI image generation in Codex. Other generators and image generation through Claude remain unverified.

## Claude Code plugin

In Claude Code, register this repository's marketplace and install its plugin:

```text
/plugin marketplace add LemonMantis5571/character-studio
/plugin install character-studio@character-studio
```

Start a fresh session after installation. Attach your own source image and use a namespaced command:

```text
/character-studio:character-render ruins-at-dusk Apply this style to my attached image. Preserve its background, crop and colors.
/character-studio:character-references lantern-noir Build a reference set from my attached character.
```

To try a local checkout without installing it, launch Claude Code from the repository root:

```sh
claude --plugin-dir .
```

The manifest is in `.claude-plugin/plugin.json`; both complete skills stay in the root `skills/` directory. The marketplace points to this same plugin at `./`.

## Direct skill installation

Copy either complete folder from `skills/` into `~/.claude/skills/` for personal use, or `.claude/skills/` in a project. Keep its assets, references, scripts and templates together. Restart the session and use `/character-render` or `/character-references` without the plugin prefix. Choose either plugin installation or direct copies to avoid duplicate commands.

Each skill is self-contained. You can install just one, and Python is optional for normal use. The `agents/openai.yaml` file supplies Codex UI metadata; Claude uses the same `SKILL.md` and supporting files.

## Claude chat upload

Where custom skills are enabled in Claude, ZIP one complete skill folder at a time and upload it through **Customize > Skills**. The archive should have a single root folder, for example `character-render/`, with `SKILL.md` immediately inside it alongside `assets/`, `references/`, `scripts/` and the other packaged resources. Do not upload the whole repository as one skill.

Enable the uploaded skill, attach your source image and ask Claude to use `character-render` with `ruins-at-dusk` or `lantern-noir`. The plugin slash commands above apply to Claude Code; they are not required for a Claude chat upload. Custom skill availability depends on your account and organization settings.

## How image generation works

Installing Character Studio supplies instructions and rendering references. It does not install an OpenAI API client, MCP server or image-generation service.

If Claude already has an image-generation tool, the skill checks its actual capabilities and passes your source image first and the chosen bundled Limona rendering example last. The Limona image supplies rendering only. It must never replace your subject's identity or background. An integration that cannot send image inputs cannot preserve a supplied image reliably.

Without a suitable tool, ask for a handoff:

```text
Use character-render, ruins-at-dusk, prompt only. Prepare the OpenAI image-generation prompt and provide the source and style-reference attachments with their roles. Keep my original scene and facial proportions.
```

Claude prepares the prompt and actual reference files when file output is available, or identifies the files to attach manually. Open an OpenAI interface that accepts image generation and image inputs, paste the prompt and attach those files in the stated order. A local file path alone is not an attachment. Bring the result back for review if needed. The optional `studio.py` tools compile and export handoffs; they do not generate images.

## What has been tested

| Check | Scope |
|---|---|
| OpenAI image generation | Visually exercised through Codex's built-in image tool. Exact model identifier and seed were not exposed. Likeness and style can still vary. |
| Claude Code packaging | Plugin and marketplace checked with Claude Code's native validator. This does not establish live command execution or image generation. |
| Local utilities | Workspace, reference and portable-prompt tests run separately from visual review on Linux and Windows. |
| Claude chat upload and image-tool integrations | Installation instructions follow official documentation. Uploads and end-to-end generation have not been exercised here. |
| Other image generators | Portable handoff supported; visual output and consistency are unverified. |

The presets target a visual treatment associated with PS2-era game art. They do not produce console-rendered models or guarantee identical images across tools.

Official installation references: [Claude Code skills](https://code.claude.com/docs/en/skills), [plugin manifests](https://code.claude.com/docs/en/plugins/manifest-reference), [marketplaces](https://code.claude.com/docs/en/plugins/create-marketplace), and [custom skill uploads](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills).
