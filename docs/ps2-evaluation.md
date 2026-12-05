# PS2 first-generation evaluation

The latest Ruins at dusk confirmation batch recorded 9 agreed passes out of 10 first-generation outputs across seven source images. Two AI reviewers independently checked the actual outputs against their original sources and a user-approved rendering control. This meets the agreed 9-of-10 target for this batch. It does not establish 90% reliability on arbitrary or unseen images.

## Configuration

Each case used one source image for identity and scene authority, the original bundled Limona Ruins at dusk example for rendering only, and the fixed [source-transfer recipe](../skills/character-render/templates/ruins-source-transfer.txt). Source-visible identity details were recorded before generation. Uncertain accessory construction was not treated as known source geometry.

The recipe edits the existing composition into a soft textured game treatment, with continuous face shading, simple hair sections and painted diffuse materials. It preserves the source forms rather than asking for a newly designed game character. The compiler records the recipe in provenance and exports actual attachment files with roles and hashes.

Generation used the built-in OpenAI image tool in Codex. The tool did not report an exact model identifier or seed. Ten prompts and their input hashes were frozen before generation. Repeated cases used the same source bytes, prompt and attachment order. No corrected output or retry replaced a first-generation sample.

## Scoring and history

Every output needed all seven gates to pass: game-model appearance, diffuse materials, economical geometry, smooth facial shading, likeness, scene preservation and anatomy/design continuity. A disagreement counted as a failure in the combined rate. The detailed protocol is in the [visual review rubric](../skills/character-render/evals/visual-review-rubric.md).

| Configuration | Recorded outcome |
|---|---|
| Concise rendering recipe without source-detail notes | 7/10 agreed passes |
| Same recipe with source-detail notes | 7/10 agreed passes; the reviewers failed different cases |
| Surface-edit recipe with overconfident accessory assumptions | Stopped after six attempts and two agreed failures; no complete-batch rate claimed |
| Surface-edit recipe with corrected visible-only source notes | 9/10 agreed first-generation passes |

A blind, original-only source audit exposed an evaluation error during development: a small pendant's visible star shape and pale center could be established, but hollow versus backed construction could not. The earlier reports were retained. The final source notes and review evidence use visible details without asserting uncertain construction.

The final suite contained a wide portrait on black, a hand/jewelry portrait, a monochrome studio portrait, a blue-background portrait, a fringe/nail close-up, a stage photo and a fantasy character illustration. The first, second and third sources were each repeated once, giving ten outputs from seven sources. All three repeat pairs passed both reviews. The stage case still changed torso proportions and neckline and remained the sole failure.

Private source photos, generated test portraits and the human rendering control are not bundled in this public repository. The [sanitized result record](ps2-evaluation.json) includes counts, artifact hashes and the scope of the claim. Full prompts, actual files, failed attempts and independent review records were retained locally for the user.

## Limits

The source set was reused during development. This is a small, subjective visual evaluation by AI reviewers, calibrated to a user's chosen example. It is not an unseen-subject study, a hardware authenticity measurement or a population estimate. Outputs can still drift, and the known stage failure remains unresolved.

This result covers source-preserving transfers with one identity image, the designated Limona rendering example and no new pose or camera request. The new pose-reference path has software and real-file handoff checks. One separate Limona pose demonstration transferred a low-angle half-turn and clipboard gesture, but self-review found an unwanted pocket-like hand contact and garment-pattern drift. That candidate remains unapproved and excluded from this batch; pose generation has not been validated at this rate. Lantern noir, Claude-hosted generation and other image providers were not part of this confirmation batch.

Unit tests check workspace, prompt and export behavior separately. Passing software tests does not establish visual fidelity. Repeating unchanged batches until one happens to pass and reporting only that batch would not establish consistency.
