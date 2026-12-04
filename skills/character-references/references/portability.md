# Use your own character on another generator

The two style profiles include text definitions and bundled rendering examples of Limona under `assets/styles/`. The user's own source image is the identity anchor; a Limona example never supplies that subject's face, clothing or anatomy. Resolve a profile's exact `example_image` relative to the skill root, verify `example_sha256`, inspect it and attach it after identity images. Do not substitute a test portrait or remember a superseded generic asset path. An explicitly user-selected replacement rendering example takes precedence. With the CLI, pass the resolved example using `--style-reference IMAGE`; compile does not select it automatically. For text-only tools, omit attachments and use the text definition. Preparing a handoff requires no original workspace paths or paid account. Running it requires a separate image-generation service and any access that service needs. Visual testing used OpenAI image generation in Codex; other generators remain unverified.

## Python-free quick path

1. Use the supplied image or write a short identity record from the user's description. Keep confirmed facts, proposed completions and unseen details separate. Preserve explicit absences and non-human anatomy.
2. Select one rendering profile, or preserve the source style when none is requested. In a supplied-image style transfer preserve background, layout, crop, lighting direction and palette, including monochrome. Change scene elements only when requested. New scenes and technical views follow their explicit requirements.
3. Produce one complete prompt in ordinary language. Include identity, the selected profile's relevant rendering treatment and the scene delta. Do not paste JSON bookkeeping, file paths, source IDs or the whole skill into the image prompt.
4. For an image-capable generator, say exactly which provided file to attach for identity and whether a separate rendering example is needed. Describe attachment roles instead of relying on provider-specific reference syntax. Refer to image numbers only when that interface actually supports them and they were attached in that order.
5. For a text-only generator, include the visible identity facts in the prompt and omit attachment claims. Explain once that visual identity matching is less reliable without an image input. Do not stall on unavailable uploads or require Python.
6. Inspect the actual result if supplied, distinguish identity drift from style mismatch and propose one focused correction. Never claim that an unseen image passed review.

## Optional local utility

`init WORKSPACE IDENTITY.json --source INPUT.png --mode standalone` registers the user-selected input anchor and supports a one-off image lifecycle. Omit `--mode standalone` for a reference project. `--description-only` starts a new reference project from text; standalone text requests can go directly to the requested scene.

`compile WORKSPACE portrait SCENE.json` returns the prompt, verified references and selected profile. `export WORKSPACE portrait SCENE.json OUTPUTDIR` writes a complete handoff. Use a fresh output directory. Add `--text-only` for a recipient without image inputs. Optional `--refs ID ...` selects specific approved references when a closer view is needed. Neither command performs generation.

The handoff contains `prompt.txt`, `handoff.json` and the required reference files. Image paths inside the package are relative to the package, not the author's machine. Keep the folder together, paste the prompt into the recipient's generator and attach only the listed references. Treat provider settings as separate from identity. A local image path is not a usable remote attachment URL.

Scene example, applied to the user's own character:

```json
{"description":"Repairing a pocket watch at a tidy wooden bench","style_profile":"ruins-at-dusk","expression":"quiet concentration"}
```

Use `ruins-at-dusk` for textured low-poly 3D with smooth shading and painted diffuse detail, or `lantern-noir` for dark faceted low-poly 3D. Use `source`, `auto` or omit the field to keep the source style. Do not combine profiles unless a blend is requested.

## Reproducibility record

Record the exact submitted prompt, source-file hashes, attachment order and roles, profile ID, and provider/model/settings actually used or reported. Leave unknown values null. Bundled rendering examples have hashes in `style-profiles.json`; include the selected example in the exported handoff when image inputs are supported. If the selected interface exposes image weights, masks, seeds or separate negative conditioning, use only controls relevant to the request and actually supported. Same inputs improve repeatability but do not guarantee pixel-identical outputs or identical interpretation across providers.

## Transfer scene preservation
For a supplied-image style transfer, set `preserve_source_scene: true` and attach the source image as identity and environment authority. This preserves background objects, plain backdrops, framing, lighting direction, and monochrome palettes. A style-only image supplies none of these. Keep this option false or omitted for newly requested scenes or neutral technical reference views. Without an identity image, exact source-scene preservation cannot be promised.
