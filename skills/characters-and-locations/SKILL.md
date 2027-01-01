---
name: characters-and-locations
description: Building and storing 3D characters, objects and locations in Blender so they look the same in every episode. Use when the shooting plan needs a model that does not exist.
---

# Characters and locations

`python "${CLAUDE_PLUGIN_ROOT}/app/paths.py"` prints the path to Blender. Always run it with `-b --python-exit-code 3 -P script.py`.

## Rules

- First check what already exists in `characters/` and `locations/`. A locked character does not change.
- A character is stored as the collection `CHARACTER_<name>` in `characters/<name>/look.blend`, at the origin, facing -Y, with a single main object. Older files can use a different collection name; check it before loading.
- A location goes in `locations/<name>.blend`, with the script that builds it next to it.
- Everything is built by script, so it can be repeated. Use a fixed `random.seed`.
- **Bake the geometry** (`${CLAUDE_PLUGIN_ROOT}/tools/blender/example/bake.py`). Modifiers and curves slow down every frame.
- Keep scenes light enough for an ordinary graphics card: no huge textures, about 300 thousand polygons per scene at most.
- No recognisable characters or masks that belong to others. Download only with the user's permission and an entry in `LICENSES.md`.

## Required check

Read `look` in `series.json` and the section "Look" in `production-rules`, and load `${CLAUDE_PLUGIN_ROOT}/tools/blender/look.py` before you render. Use the Principled shader for every surface, because the looks are made from it.

Render and **look at** every model in three conditions: under the light it will be filmed in, as a silhouette, and from the distance in the shooting plan. Save `reference_*.png`. If a model looks rough under strong light, write that in `CHARACTER.md` as a limit.

Example: `${CLAUDE_PLUGIN_ROOT}/tools/blender/example/export_character.py` stores a character (adjust the paths).
