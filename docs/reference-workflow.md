# Build a reusable character

```text
/character-references lantern-noir Build a complete reference set
from my attached character image.
```

Start from your image or description. The project keeps confirmed facts, proposed completions and unknown details distinct. An image selected by you can serve as the original anchor without regenerating it first.

The standard sequence is:

1. Establish the face and identity.
2. Produce a neutral front full-body view.
3. Produce front, left, back and right body views.
4. Produce the head views.
5. Add only the optional expressions, details, outfits or poses you need.

Reference views use neutral light and plain backgrounds for clarity. This is a technical reference requirement; ordinary style transfers preserve their supplied scene. Quick sheets are available, while individual views can be used when a sheet fails or production control is needed.

Review each candidate before advancing. Check identity, apparent age, anatomy, costume continuity, view angles and left/right placement. A known critical defect blocks ordinary approval unless you explicitly accept that defect. Rejected outputs remain historical evidence and must not become identity sources for the next retry.

Existing approved references can support later scenes without changing canonical clothing or identity. A new scene request changes staging and action; a canonical design revision requires an explicit request.

## Local tracking

```sh
python skills/character-references/scripts/studio.py init ./my-character ./identity.json --source ./original.png
python skills/character-references/scripts/studio.py status ./my-character
```

The local tools prepare manifests, prompts, exports and deterministic sheet assembly. They do not generate images. Python is optional for normal agent use. See the skill's `references/workflow.md` and `references/portability.md` for detailed steps.
