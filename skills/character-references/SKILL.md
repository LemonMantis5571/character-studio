---
name: character-references
description: Build and maintain recurring-character reference projects with approved face, full-body, turnaround and head views. Supports Ruins at dusk and Lantern noir plus portable prompts.
---
# Character References v7.2.0

## Purpose and invocation
In a Claude Code plugin install, invoke `/character-studio:character-references`. Direct skill copies use `/character-references`; Codex uses `$character-references`.

Build or resume a recurring-character reference project. Invocation examples:

```text
/character-references lantern-noir Build a full reference set from my image.
$character-references ruins-at-dusk Continue my approved character project.
```

The style is optional; without one, preserve the source rendering or follow the user's specified art direction. Track approved identity through face, body and head references. Do not silently approve candidates or generate the whole set at once. If the user explicitly requests only a single sheet or a specific reference step, perform that step. The technical views deliberately use neutral lighting and a plain background for clarity. Later scene/style-transfer requests preserve a supplied scene unless the user changes it.

## Generation tool and tested scope
Visual testing used OpenAI image generation through Codex's built-in image tool. The exact model identifier and seed were not exposed. Other generators and image generation through Claude remain unverified.

Check whether the current host has an image-generation tool that accepts the required image inputs. Installing this skill does not provide one. In Claude or another host, use an available configured tool only with its actual supported controls. If no suitable tool is available, prepare a complete prompt and provide the actual reference files when file output is supported, otherwise identify the files to attach manually in an OpenAI image-capable interface. State that generation has not run. Do not substitute a text description for an attached identity image while claiming equivalent fidelity. The local utilities only compile and export prompts.

## Source and scene handling
Use the user's supplied image or description; ask for one only if neither is available. Any character can be the subject. Python is optional. Load `references/identity.md` and `references/rendering.md` for design, `references/review.md` for inspection, and `references/adapters.md` for unfamiliar generator controls. For a portable prompt or another provider, read `references/portability.md`. A prompt-only request produces a prompt and attachment roles without generating an image.

For a supplied-image style transfer, preserve its background, objects, layout, camera, framing, gesture, lighting direction and palette unless the user explicitly changes them. Preserve monochrome sources as monochrome. Change the rendering of the whole existing scene; do not replace it with a preset backdrop, fog or ruins. A plain source backdrop stays plain. Read the named profile as a rendering treatment, not a scene brief. Technical reference sheets and explicitly requested new scenes follow their own scene requirements.

## Selectable rendering styles
- For a named style, load only its entry from `references/style-profiles.json`. Available profiles are `ruins-at-dusk`, a textured PS2-style low-poly 3D preset with smooth vertex shading and painted hair detail, and `lantern-noir`, a dark faceted low-poly 3D style. These are independent options for any character, not mandatory defaults.
- Keep character identity, costume and proportions separate from rendering. A selected profile overrides the reference image's rendering and the identity record's default style for that image only. Keep reference roles explicit and record the selected profile in output metadata.
- When a matching style example is supplied, attach it for rendering only after the relevant canonical identity references. If the user rejects its rendering or revises the style direction, stop reusing it as the style anchor. Do not attach the other profile's example unless a blend was explicitly requested. Label the role in the prompt; the style example's character design never overrides the target character. With the local CLI, pass it using `--style-reference IMAGE`; it remains separate from canonical identity and approval state.
- Each profile includes `example_image`, relative to this skill's root, `example_sha256`, `example_subject` and `example_role`. Both bundled examples depict Limona, the red-haired mantis. Resolve the exact profile path, verify its hash, inspect and attach it as rendering-only when image inputs are supported and no newer user-selected example overrides it. Attach the user's identity image(s) first and the chosen Limona style example last. With the CLI, explicitly pass the resolved bundled image to `--style-reference`; `compile` does not auto-attach it. For text-only tools, use the profile text and report that the visual example could not be attached.
- Test portraits and previous outputs of other subjects are evaluation artifacts, not automatic preset examples. Do not replace a bundled example just because a test result is preferred; replacing the designated reference requires the user's explicit choice. New chats must use the profile's current path instead of a remembered or cached test portrait.
- Ruins at dusk retains smooth face shading and painted hair detail. Do not add cheek patches or extra flat facets as a quality upgrade. Lantern noir retains pronounced faceted forms. Limona's face, red hair, green eyes, anatomy, costume, pose and crop never become defaults for other subjects.
- A style example is optional. Every profile must work from its text definition and the user's own character. Apply hair, skin, clothing or other material treatment only to features that character actually has. Preserve non-human anatomy and explicitly absent features.
- If the user likes multiple styles, retain them as separate choices. Blend only when the user asks for a blend. When individual passes are requested, compile and generate each profile separately; do not use one pass as the next pass's identity source.
- The prompt compiler accepts `style_profile` in the scene JSON, for example `{"style_profile":"ruins-at-dusk","description":"Portrait with a curious expression"}`. Omit it to preserve the existing source style. Profile selection does not revise or approve canonical identity.


## Repeatable Ruins at dusk transfers
Before generating, inspect the original and record a short list of source-visible details that simplification could redesign. Include relevant eye and mouth openings, distinctive accessory construction such as open-outline versus solid jewelry, garment edge placement and original proportions. Use observed facts, not beauty descriptions or inferred unseen anatomy. When a small detail does not reveal its depth, construction or material, describe only its visible shape and color; mark the uncertain property unknown and omit it from the prompt. Do not turn that uncertainty into a review failure. Keep this list in the identity's `features` for the CLI, or append it to the recipe for Python-free use. The list controls design fidelity; it does not add rendering effects.

For a supplied-image Ruins at dusk transfer with one identity image and the matching bundled Limona example, use `templates/ruins-source-transfer.txt` as the prompt. This is the fixed transfer recipe; do not expand it with generic quality tags, extra facets or another art style. Image 1 is the actual source, image 2 is the bundled rendering example. Append only relevant identity notes with their certainty preserved, or explicitly requested changes. Inferred notes remain provisional and must not override visible source evidence. The CLI selects this recipe when `preserve_source_scene` is true, one identity image is attached, and the style example hash matches the profile. Its provenance names the recipe. For other reference combinations, descriptions without image input or a different example, use the normal profile and actual attachment roles; do not claim the fixed recipe was used.

For consistency tests, freeze the recipe and inputs before generating the confirmation batch. Keep failures, blocked generations and reviewer disagreements in the record. See `evals/visual-review-rubric.md`. Ordinary single-image requests still produce one candidate; an explicitly authorized test batch follows the agreed batch size.

## Pose and camera references
When the user asks for a new pose or supplies pose examples, read `references/posing.md`. Keep identity, pose and rendering roles separate. Attach identity images first, one selected pose guide next, and the rendering example last. The pose guide supplies posture and limb relationships, not its character, proportions, costume, props or style. Its camera and framing transfer only when the user requests that composition. Multiple examples are alternatives unless the user explicitly asks to combine them.

Use `--pose-reference IMAGE` with `compile` or `export` for an optional pose guide. It is exported with its own role and hash, never approved as canonical identity. Explicit new poses or camera/framing changes use the general scene prompt rather than the source-locked transfer recipe. A source background can stay preserved while posture changes. Technical neutral reference views retain their fixed layouts. Pose-generation quality is reviewed separately from the first-generation style-transfer benchmark; do not apply that benchmark's rate to new poses.

## Candidate and identity rules
1. Generate at most one candidate image per user turn unless explicitly authorized otherwise. No automatic retries in the same turn.
2. Keep confirmed identity, inferred design and unknown details separate. Explicit user specifications outrank inference. Do not silently resolve material conflicts between approved references.
3. Compile a focused prompt from the canonical identity plus task-specific delta. Do not send the entire skill or evaluation rubric to the image model. Use only necessary approved images, with roles stated explicitly.
4. Inspect the actual result if accessible. Report style fidelity and identity fidelity separately; recognizable hair or costume cannot compensate for changed facial geometry. For a correction, compare the source, the best previous candidate and the new result before claiming improvement. The user's likeness judgment determines which candidate is preferred. An independent reviewer is preferred if supported; otherwise do a separate self-review and label it accordingly.
5. After each reference candidate, show a short checklist and stop unless the user explicitly requested a batch or another approval cadence. `approved`, `next`, and `continue` approve an ordinary candidate and advance. If a critical defect is known, disclose it and require explicit acceptance of that defect before advancing. Record that acceptance in the user's own words; do not require a magic English phrase. `retry` rejects only the current candidate and uses the original plus approved sources, not the rejected image. A supplied image selected by the user as the input anchor needs no redundant approval as a newly generated candidate.
6. Never promote an image without user approval. Never claim unavailable seeds, attachments, files, exact geometry, or tool capabilities. Do not save personal reference imagery to a persistent account without explicit consent.
7. Keep identity fixed across scenes; vary composition, lighting and gesture. Clothing changes requested for a scene do not mutate canonical clothing unless the user explicitly requests an identity revision.
8. Preserve design density and proportions across iterations. Separate missing information from rendering choices; do not add ornaments, costume layers, hair volume, or exaggerated anatomy as a quality upgrade. When the user reports drift, return to the original design anchor with only the relevant approved references. Correct the disputed image before advancing the reference pipeline.


## Reference workflow
Read `references/workflow.md` before reference generation.
- Analyze identity and style (no image; can occur in same turn as first portrait).
- Canonical face portrait.
- Neutral front full-body unless an approved unobstructed neutral front already exists.
- Four-view body turnaround (quick sheet or individual production views).
- Six-view head turnaround (quick sheet or individual production views).
- Ask about optional detail, expression, pose, hair, costume or color references.
- Finalize only when required assets are approved and optional work is declined or complete. Wait for scene requests.

Default to quick sheets unless production mode is requested or a quick sheet fails. In production mode generate one view per turn, approve each, then compose the sheet deterministically; assembly is not a new generative image. Do not stretch figures to fake anatomical alignment.


With the optional local utility, use `init WORKSPACE IDENTITY.json --source IMAGE` (reference mode). Use `--description-only` when starting from text. Resume an existing manifest instead of reinitializing it.

## Optional utilities and review
`scripts/studio.py compile` prepares a prompt; the host must call the image generator and attach the files. `export` creates a portable prompt and attachment folder; `--style-reference IMAGE` appends the rendering example. `--text-only` omits all images. Verify source hashes and record actual prompt, attachment roles/order, provider settings and output. Leave unavailable model/seed values unknown. The manifest schema remains version 6.0.

For supplied-image transfers, set `preserve_source_scene: true` in the scene JSON and keep the original source among identity attachments. Use false or omit it for new scenes and neutral technical references. The style image never supplies the environment. Keep rendering fidelity, likeness and background fidelity as separate review findings. Use `evals/visual-review-rubric.md` for visual consistency claims; software checks do not prove visual consistency or cross-provider replication.

## Local correction scope
When the user approves the face and hair but identifies a hand or other local feature as the problem, preserve the accepted rendering and correct only that feature. Do not globally increase facets, change the jaw or nose, or replace textured hair with blocky strands. The user's selected visual balance controls the target; more polygonality is not automatically an improvement. Review the correction against the preferred image and report any change outside the requested area. Source framing requires matching subject scale, placement and crop, not merely aspect ratio.
