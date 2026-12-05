# Character Studio

**Turn your character images into PS2-informed art, or build a reference set you can reuse.**

Two commands. Two rendering presets. Use your own photos, illustrations, generated images or character descriptions. The image generator runs in your agent; this repository supplies the instructions, references and portable prompt tools.

**Visually tested with OpenAI image generation in Codex.** Claude can use the skills to prepare prompts and references, or call a configured image tool. Installing the skills does not add an image generator. Other generators and generation through Claude have not been visually tested.

## Choose a command

| Command | Use it for |
|---|---|
| [`/character-render`](skills/character-render/SKILL.md) | Individual illustrations, style transfers and scenes |
| [`/character-references`](skills/character-references/SKILL.md) | Approved face, body, turnaround and head references for a recurring character |

```text
/character-render ruins-at-dusk Apply this style to my attached image.
/character-render lantern-noir prompt only: a portrait in the original setting.
/character-references lantern-noir Build a full reference set from this character.
```

Choose the skill from your agent's skill picker and add your request. Hosts that use `$` invocation accept `$character-render` and `$character-references`. Menu presentation depends on the host.

## The presets

| Ruins at dusk | Lantern noir |
|---|---|
| Smooth vertex shading, simple textured meshes and limited-resolution diffuse detail | Deliberate polygon planes, matte surfaces and restrained graphic shadows |
| ![Limona in Ruins at dusk](skills/character-render/assets/styles/limona-ruins-at-dusk.png) | ![Limona in Lantern noir](skills/character-render/assets/styles/limona-lantern-noir.png) |

Limona is the rendering example, not a required character. The agent attaches your subject as the identity source and the selected Limona example as rendering-only. Her face, red hair, anatomy, outfit and environment must not transfer to your subject.

**Style transfers preserve the supplied scene.** Background, objects, crop, pose, lighting direction and color palette stay recognizable unless you ask to change them. Black-and-white images stay black-and-white. A preset name does not add ruins, fog or props.

## Install

### Claude Code plugin

Run these commands inside Claude Code:

```text
/plugin marketplace add LemonMantis5571/character-studio
/plugin install character-studio@character-studio
```

Start a fresh session, attach your source image and invoke either skill:

```text
/character-studio:character-render ruins-at-dusk Apply this style to my attached image.
/character-studio:character-references lantern-noir Build a reference set from my character.
```

For Claude chat uploads, direct skill installation, and the image-tool requirement, see [Using Claude](docs/claude.md).

### Individual skill folders

Download this repository or clone it:

```sh
git clone https://github.com/LemonMantis5571/character-studio.git
```

Copy either or both complete folders from `skills/` into a supported skills directory:

| Host | User skills directory |
|---|---|
| Codex | `~/.codex/skills/` |
| Cursor | `~/.cursor/skills/` |
| Claude Code | `~/.claude/skills/` or project `.claude/skills/` |

Keep each folder's scripts, templates and images together. Open a fresh chat or refresh the host's skill discovery, then select the command. For a host with a different skills directory, use that host's supported location.

The repository includes generic, Cursor and Claude Code plugin manifests. The Claude marketplace above is maintained in this repository; no official marketplace listing is claimed. [Installation and first image →](docs/quickstart.md)

## What stays consistent

- Identity, apparent age, anatomy, costume motifs and proportions remain anchored to your source.
- A style example changes rendering; it does not replace the subject or scene.
- Reference projects advance through reviewed candidates. A one-off render does not require turnarounds.
- Prompts and actual attachment roles can be exported for another image-capable generator.

## New poses and camera angles

Use your character as the identity source and another image as a pose guide. Keep the guide's posture separate from its character, outfit and rendering:

```text
/character-render ruins-at-dusk Use image 1 as my character and image 2 only as a pose guide.
Keep my character's proportions, outfit and background. Match the guide's low camera angle.
```

The skill plans body support, joint chains, contacts, overlap and foreshortening before rendering. It supports reclining or bent-leg poses and half-turns with requested props. It does not copy a prop automatically from the guide. The optional local tools accept `--pose-reference IMAGE`; see [Pose references](skills/character-render/references/posing.md).

Each skill is self-contained. You can install or share one folder independently. No Python is required for normal agent use. Optional local tools use Python 3.9+; Pillow is needed only for assembling sheets. No image-generation API key is stored or required by those tools.

## Guides

- [Pose and camera references](skills/character-render/references/posing.md)
- [PS2 first-generation evaluation](docs/ps2-evaluation.md)
- [Using Claude and tested generation scope](docs/claude.md)
- [First image and installation](docs/quickstart.md)
- [Preset selection and reference roles](docs/styles.md)
- [Recurring-character workflow](docs/reference-workflow.md)
- [Portable prompts and local utilities](skills/character-render/references/portability.md)
- [Contributing and reporting a visual problem](CONTRIBUTING.md)

## Limits

The latest Ruins at dusk confirmation batch had **9/10 first-generation agreed passes across seven source images**, reviewed independently by two AI reviewers. One stage image still changed body proportions. This small, reused test suite does not establish a 90% success rate on unseen images or on new poses. [Method, history and limits](docs/ps2-evaluation.md).

Visual testing used the built-in OpenAI image-generation tool in Codex. The tool did not expose an exact model identifier or seed. Claude Code package validation checks installation metadata and skill structure, not generated images. No end-to-end OpenAI image-tool integration in Claude or visual results from other providers have been verified.

Generated likeness, hands and geometry can drift. These presets are visual targets, not a claim that the output was rendered on console hardware. Repeatability varies by generator; exact cross-provider consistency has not been established. A saved seed or precise model setting is recorded only when the host actually exposes it. Visual examples are evaluated separately from code tests.

## Development

```sh
python -m pip install -r requirements-dev.txt
python scripts/validate.py --unit-tests
```

Validation checks plugin metadata, skill entry points, packaged Limona assets, local documentation links and Python syntax. `--unit-tests` runs the existing workspace and prompt-tool tests for both independent skill packages. CI runs the same command on Linux and Windows. It does not generate images or measure visual quality.

MIT licensed. See [LICENSE](LICENSE).
