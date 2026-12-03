# Contributing

Describe the user-visible problem before proposing a change. Keep changes scoped to the relevant command, rendering preset or local utility.

## Report a visual issue

Include the command, preset, exact prompt and source/output images you can share. State which image supplied identity, which supplied style, and whether the background should have been preserved. Include the provider/model/settings only when actually known. Explain the specific failure: likeness, anatomy, rendering, scene preservation or reference selection.

Do not include private chat exports, local account paths, API keys or personal test portraits in this repository. The bundled preset examples are the designated Limona images. A new test result must not silently replace them.

## Develop

```sh
python -m pip install -r requirements-dev.txt
python scripts/validate.py --unit-tests
```

Each folder under `skills/` is independently distributable. Shared fixes currently need to be applied to both folders. Verify profile text, asset hashes, templates and local-tool behavior remain aligned where they describe the same functionality. Do not introduce dependencies on a sibling skill folder.

Software tests do not establish visual fidelity. If a change is intended to improve generation, retain the actual prompt, attachment roles and reviewed output in your issue or pull request. Separate observed results from untested expectations. Document provider limits and unavailable controls accurately.
