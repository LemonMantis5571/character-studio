# Pose references and body planning

Use this guide when the user requests a new posture, action or camera angle. A style transfer that keeps the source pose does not need a new pose guide.

## Separate the references

The identity source fixes the target's face, proportions, anatomy and clothing. A pose guide fixes posture, joint relationships, visible contacts and overlap. A rendering example fixes surface treatment. Attach identity first, the chosen pose guide next and the rendering example last. Never substitute the guide's character for the target.

Choose one pose guide per candidate. When the user gives several examples while discussing capability, explain the alternatives; do not combine them into one body or generate a candidate without a target brief. A camera angle is a separate instruction. Transfer the guide's low angle, crop or composition only when requested. Keep the source environment and lighting unless the user changes them.

Props are scene content. Do not inherit a clipboard, weapon, jewelry or furniture simply because it appears in the pose guide. If an exact grip depends on a missing prop, use an explicitly requested prop or resolve that contact in the brief before generating. Preserve apparent age, target proportions, clothing coverage and established design density while reposing.

## Plan the body before details

Write a short plan from the visible evidence:

- Identify the torso and pelvis orientation and what supports the body's weight. Do not infer a standing stance when the legs are outside the crop.
- Trace each visible limb from shoulder or hip through its elbow or knee to the hand or foot. Preserve the target's limb and digit counts, including nonhuman anatomy.
- State the important contacts, such as a hand touching a cheek, holding an ankle or gripping an existing object. Check that the contact exists on the target: a guide hand in a pocket does not authorize a new pocket. Describe a compatible replacement positively, such as a visible palm on the existing belt with fingers outside the garment, rather than repeating the incompatible gesture with a negation.
- State the depth order. Separate a bent leg behind the torso from a nearer thigh, and keep hair, wings, sleeves and stockings distinct from anatomy.
- Describe the camera height, viewing direction and foreshortening separately from body proportions. A nearer hand or knee can appear larger through perspective without enlarging the character's anatomy.
- Fit the important contact points and silhouette into the requested crop. Do not add unseen limbs merely to fill the frame.

Record uncertain occluded joints as unknown. Choose a coherent completion where necessary, without treating an inferred joint position as an observed fact. Use the source silhouette and visible landmarks rather than inventing measurements. Ask only when a missing choice materially changes the requested action.

Examples of distinct pose plans include a diagonal reclining body with bent knees and raised feet, a hand reaching toward an ankle, and a low-angle half-turn with one arm holding a requested object. These are alternatives, not default poses. Garment and accessory designs come from the target.

## Compile and review

The local utility accepts `--pose-reference IMAGE` on `compile` and `export`. It records that actual file as a pose-only reference with a hash and exports it separately from canonical identity. The flag does not install pose/depth conditioning, a skeleton rig, a mask editor or any other provider control. Use such controls only when the selected generator actually supports them.

For a new pose, the source-locked Ruins transfer recipe is bypassed. `preserve_source_scene: true` can still retain the source background and palette while an explicit pose, camera or framing request changes composition. Neutral technical reference tasks keep their required layouts and reject arbitrary pose guides. Text-only mode omits the pose image and must describe posture in ordinary language instead of claiming an attachment.

Review pose fidelity, identity and rendering separately. Check joint connectivity, support, contacts, limb counts, overlap and the requested perspective, then verify costume and face continuity. A dramatic silhouette alone does not pass anatomy. A partially hidden limb need not be drawn fully. Keep the existing one-candidate rule unless the user authorized a batch; do not retry automatically.

The reviewed style-transfer success rate does not establish pose-generation success. Complex poses and new camera angles need their own visual evaluation.
