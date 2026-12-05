# Visual style consistency checks

Use this protocol when claiming a profile produces a consistent look. Unit tests verify prompt and workspace behavior only.

## Controlled run

For each profile, render at least three subjects with different silhouettes or media inputs. Include a repeated generation with the same source, prompt, attachment order and provider settings to measure run-to-run variation. Attach a style exemplar only if the workflow explicitly supports one, and identify it as rendering guidance. Keep the target subject's source first and the style exemplar second when that is the provider's accepted order. Store the exact prompt, source hashes, attachment roles/order and reported provider settings with each output.

## Lantern noir style checks

Score each item as pass or fail:

1. Subject reads as a modeled low-poly 3D game character, rather than a 2D painting or glossy photoreal render.
2. Broad, deliberate polygon planes shape the subject's main forms; facets are visible on the character, not only the backdrop or props.
3. Surfaces are matte with hand-painted diffuse color; light and shadow follow the polygon planes instead of looking like triangle patterns painted on smooth forms.
4. The source scene, lighting direction, backdrop and palette survive a style transfer. A dark charcoal backdrop is only a fallback for original images without a source or requested environment.
5. Surface detail stays selective, with small bright accents on existing luminous elements, gems or metal.
6. The target's identity, anatomy, proportions, costume and local colors remain recognizable; no features from a style example migrate to the target.

An image passes only with at least 5 of 6 checks, with checks 1, 2, 3 and 6 mandatory. The repeated outputs must both pass and agree on the style's defining features: faceted 3D geometry, matte surfaces and restrained warm lighting. A style-transfer batch is consistent only when every distinct subject passes. If any fails, revise one relevant style instruction, rerun that case and the repeated sample, then preserve the failed output in the record.

## Separate likeness gate for image-based identities

For Ruins at dusk, apply the same identity gate below. Assess economical geometry through angular silhouette edges, simple fingers and sparse hair mesh sections/cards; skin should have smooth vertex shading rather than a triangular mosaic. Eyes, lips, fabric motifs and hair streaks should read as limited-resolution diffuse texture detail. Check for restrained game-like lighting and texture softness rather than polished PBR materials or an all-over blur filter. A supplied scene remains unchanged. Do not add haze or a preset backdrop; introduce atmospheric effects only when the user requests them. Local colors and facial geometry must remain recognizable. Any glow must come from an existing luminous feature. Do not apply Lantern noir's pronounced flat facets to this profile. One successful image does not establish repeated consistency across subjects or providers.

For photo or character-image transfers, also compare face silhouette, eye shape/spacing, nose, lips, expression and signature marking placement against the identity source. Record each as pass, fail or not observable with concrete evidence. Hair, outfit and color recognition alone cannot pass this gate. An unresolved change the user specifically asked to correct fails the likeness gate even when all rendering checks pass. For text-defined subjects, mark exact visual likeness not observable and assess only described design facts.

Review corrections against both the source and the user's best previous candidate. Report whether the requested feature improved, stayed the same or regressed; do not use a successful style score as evidence of improved likeness. Keep user preference, reviewer findings and canonical approval separate.

## Reviewer record

Have two reviewers assess the outputs independently when available. Record disagreements instead of averaging away a failure. Keep style fidelity separate from identity fidelity and anatomy. Never describe a profile as cross-provider validated unless it has been generated and reviewed on each named provider.

## Background fidelity
Supplied-image transfers must preserve the source background, object layout, crop, viewpoint and color/monochrome treatment unless the user explicitly changes them. Review this independently from style and likeness. The preset name is not authorization to add scenery. Default backgrounds apply only when neither the source nor the user supplies a scene.

## Local corrections
Check that the named component improved without changing already accepted face, hair, pose, scene or composition. An under-stylized hand does not justify a global increase in facets. For hands compare digit count, finger overlaps, gesture, nail design and accessories as well as mesh/material treatment.

For framing compare source-relative subject scale, placement, top/bottom crop and negative space. Matching aspect ratio or background color alone cannot establish framing fidelity.

## Ruins at dusk first-generation benchmark

Before testing, choose the source suite, repeat cases, target success rate, exact recipe, attachment order, source-visible identity facts and reviewer criteria. Keep a user-approved rendering as the positive control. Freeze the complete submitted prompts and reference hashes before producing the confirmation outputs. Development and calibration outputs do not enter the confirmation numerator or denominator.

For each image, both reviewers independently check all seven mandatory gates:

1. The output reads as a textured 3D game model rather than a photograph or a 2D illustration.
2. Materials use painted diffuse detail and restrained game-like lighting and reflections.
3. Silhouettes, grouped hair and any visible hands show economical geometry with a consistent treatment.
4. Facial shading stays continuous and soft, with no drawn mesh grid, tiled skin or flat face patches.
5. Likeness and expression remain within the degree of simplification accepted in the positive control. Material changes to eye or mouth openings, proportions, apparent age or signature markings fail.
6. Source background, palette or monochrome treatment, pose, crop, scale and placement remain recognizable without invented scenery.
7. Anatomy, clothing edges and signature accessory construction remain intact. A hollow pendant becoming a solid plate or a gem-centered ring becoming flowers is a design change, not material simplification.

An image passes only when every mandatory gate passes. Report each reviewer's findings and any disagreement. Use the conservative agreed-pass count when reporting a jointly reviewed rate. A blocked or failed generation is not a successful delivery. Missing outputs or reviews leave a batch incomplete. Keep all attempts; retries never replace first-generation samples. If the user requires first-generation success, correction passes cannot count toward that target.

Record the exact numerator, denominator, unique source count, repeats, generator and recipe revision. A result on a fixed source suite is not universal accuracy, hardware authenticity, cross-provider validation or proof of performance on unseen subjects. When revising a failed configuration, retain its results and freeze a fresh confirmation batch for the revised configuration. Do not keep drawing unchanged batches until one happens to pass and report only that batch.
