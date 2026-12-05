# Rendering presets

| Preset | Rendering decisions |
|---|---|
| `ruins-at-dusk` | Economical meshes, smooth vertex shading, painted hair detail and limited-resolution diffuse textures |
| `lantern-noir` | Broad modeled planes, matte materials, selected highlights and grouped graphic shadows |

For supplied images, both presets preserve the existing background, layout, framing and palette. A plain backdrop stays plain, a room remains the same room, and a monochrome portrait remains monochrome. Simplify the rendering of the existing environment instead of replacing it. Explicit requests for a new setting take precedence.

Ruins at dusk keeps the face smoothly shaded. Do not add flat cheek patches or an all-over triangle mosaic as a quality upgrade. Visible economy comes from silhouettes, simple mesh sections and texture limits. Lantern noir uses stronger facets deliberately.

## Two image roles

1. **Your image:** subject identity and, during a transfer, its pose, composition and environment.
2. **The selected Limona example:** rendering only.

A requested new pose can add a pose-only guide between identity and rendering inputs. It supplies posture and limb relationships; identity and clothing stay with the target. Camera and framing transfer only when requested. The original background can remain while posture changes. See [Pose references](../skills/character-render/references/posing.md). New poses bypass the source-locked transfer recipe and have not been validated at the style-transfer benchmark's rate.

The exact example path, subject, role and SHA-256 hash are recorded in each skill's `references/style-profiles.json`. Examples are included in both skill folders so either folder can be shared independently.

The agent should attach the designated Limona example, not a portrait produced during a previous test. A replacement style example must be explicitly selected by the user. Limona's red hair, green eyes, ears, wings, antennae, jewelry and clothing are not design defaults.

## Assess an output

Review rendering, likeness and scene fidelity separately. A convincing style can still have the wrong face or background. Compare corrections with the original and the best previous candidate before calling them improvements. A preferred image does not become an approved canonical reference automatically.

When a result already has the desired face and hair, correct a mismatched hand locally. Simplify its mesh/material detail while preserving gesture, nails and accessories. Do not make the whole image more angular. Compare subject scale, placement and crop as well as aspect ratio when assessing framing.
