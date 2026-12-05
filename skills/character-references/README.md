# Character References 7.2.0

Copy this entire folder into your agent's supported skills directory. It is self-contained, including its scripts, templates, reviews and two Limona rendering examples. Invoke `character-references` from the host's skill picker, or use `$character-references` in an ordinary request. Slash presentation depends on the host; the actual entry point is this folder's `SKILL.md`.

Build or resume a recurring-character reference project. Invocation examples:

```text
/character-references lantern-noir Build a full reference set from my image.
$character-references ruins-at-dusk Continue my approved character project.
```

The style is optional; without one, preserve the source rendering or follow the user's specified art direction. Track approved identity through face, body and head references. Do not silently approve candidates or generate the whole set at once. If the user explicitly requests only a single sheet or a specific reference step, perform that step. The technical views deliberately use neutral lighting and a plain background for clarity. Later scene/style-transfer requests preserve a supplied scene unless the user changes it.


Both `ruins-at-dusk` and `lantern-noir` are rendering choices. Resolve their bundled `example_image` and hash from `references/style-profiles.json`, and attach the matching Limona example after the user's identity image. Never transfer Limona's face, anatomy, costume, pose or environment to another subject. Test images never replace these examples automatically.

Use the user's supplied image or description; ask for one only if neither is available. Any character can be the subject. Python is optional. Load `references/identity.md` and `references/rendering.md` for design, `references/review.md` for inspection, and `references/adapters.md` for unfamiliar generator controls. For a portable prompt or another provider, read `references/portability.md`. A prompt-only request produces a prompt and attachment roles without generating an image.

For a supplied-image style transfer, preserve its background, objects, layout, camera, framing, gesture, lighting direction and palette unless the user explicitly changes them. Preserve monochrome sources as monochrome. Change the rendering of the whole existing scene; do not replace it with a preset backdrop, fog or ruins. A plain source backdrop stays plain. Read the named profile as a rendering treatment, not a scene brief. Technical reference sheets and explicitly requested new scenes follow their own scene requirements.


Python is optional. The stdlib utility `scripts/studio.py` prepares manifests, prompts and portable exports; Pillow is needed only for sheet assembly. For this workflow use `init WORKSPACE IDENTITY.json --source IMAGE`. Preserve a supplied scene with `preserve_source_scene: true`; keep it false or omitted for a new scene or neutral technical view. Pass the bundled example explicitly through `--style-reference IMAGE` when compiling/exporting. See `references/portability.md` for handoffs.

The generator must be called separately. Exact likeness and cross-provider consistency remain visual checks; software validation cannot establish them. Runtime/manifest schema is 6.0; skill release is 7.2.0.

## Claude and generation availability

Copy this complete folder into `~/.claude/skills/` or project `.claude/skills/`, then invoke `/character-references`. Through the Character Studio plugin, invoke `/character-studio:character-references`. For Claude chat custom skills, ZIP this folder with `SKILL.md` immediately inside the root skill folder, then upload and enable it.

Visual testing used OpenAI image generation in Codex. This skill does not install an image tool or API client. Claude can use an existing configured image tool or prepare a prompt and references for an OpenAI image-capable interface. Claude image-tool integrations, chat uploads and other generators have not been visually tested.

For a new pose or camera angle, see [Pose references](references/posing.md). The optional `--pose-reference IMAGE` flag exports a separate pose guide without changing canonical identity. Pose generation is evaluated separately from style transfer.
