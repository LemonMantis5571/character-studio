# First image

Claude users can follow [Using Claude](claude.md) for plugin installation or skill uploads. Plugin installs use `/character-studio:character-render`; copying the individual folder uses `/character-render`. Generation requires an image tool in the host, otherwise the skill prepares a prompt and references for OpenAI.

1. Copy the complete `character-render` folder from `skills/` into your agent's supported skills directory.
2. Start a fresh chat and select `character-render` from the skill picker.
3. Attach your photo, illustration or generated character image.
4. Name a preset and the requested change.

```text
/character-render ruins-at-dusk Apply this rendering to my image.
Keep its original background, pose, crop and colors.
```

The agent inspects your image and the selected bundled Limona example, then attaches them in that order. The second image supplies rendering only. It must not supply your subject's face, costume, anatomy or scene.

If the host uses `$` to invoke a skill, use `$character-render` instead. Selecting a skill from a menu is preferable when the host supports it. A typed slash command requires the host to discover that skill folder; these are not subcommands hidden inside one entry point.

## A single new scene

```text
/character-render lantern-noir Use my attached character at a train station,
holding a folded map. Keep the established outfit and proportions.
```

This explicitly requests a new scene. The source establishes identity; the request establishes the new environment and action.

## Prompt only

```text
/character-render ruins-at-dusk prompt only: apply the style to my image
while preserving the original plain studio background and monochrome palette.
```

The agent returns a complete prompt plus the required images and attachment roles. It does not call an image generator. With the optional CLI, `export` creates a portable folder containing the prompt, handoff metadata and copied references.

## Optional local tracking

Copy `templates/character.json`, fill in the identity facts, then initialize a standalone workspace:

```sh
python skills/character-render/scripts/studio.py init ./my-portrait ./identity.json --source ./portrait.png --mode standalone
```

Use `preserve_source_scene: true` in the scene JSON for a supplied-image transfer. Keep it false or omitted for a new scene. Pass the matching bundled image explicitly with `--style-reference` when compiling or exporting; the CLI does not auto-attach it. The host still performs image generation.
