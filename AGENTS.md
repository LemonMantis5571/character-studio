# Repository guidance

- `skills/character-render` and `skills/character-references` are independently distributable. Keep each package self-contained, including its rendering examples, templates and scripts.
- Preserve the user's source identity and scene during style transfers. Preset rendering must not replace the background, crop or monochrome palette unless the user requests that change.
- The bundled style examples depict Limona and supply rendering only. Do not replace them with a test portrait or import their identity, clothing or environment into the target subject.
- Keep software validation, reviewed visual results and untested expectations distinct. Do not claim cross-provider consistency from local code tests.
- Apply common runtime or profile changes to both packages where appropriate. Keep workflow-specific instructions distinct.
- Run `python scripts/validate.py --unit-tests` after runtime or packaging changes. For documentation-only edits, `python scripts/validate.py` checks the package and local links.
- Keep credentials, private chat exports, real user paths and personal test portraits out of the repository. Use the public issue template to collect only evidence the reporter can share.
