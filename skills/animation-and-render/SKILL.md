---
name: animation-and-render
description: Animating the camera, light and characters in Blender from the shooting plan and rendering the frames. Use when the models are ready.
---

# Animation and render

**Shape and duration:** read `shape` and `duration` in `series/<name>/series.json` and the section "Shape and duration" in the `production-rules` skill. The numbers in this skill are for a 30 s short; recalculate them for anything else. Set the resolution and the last frame from them instead of copying the example, which has 1080x1920 and 720 written in. Render time grows with the duration.

Start from `${CLAUDE_PLUGIN_ROOT}/tools/blender/example/scene_e01.py` (scene) and `anim.py` (render). Copy them to the episode folder; do not change the example. `python "${CLAUDE_PLUGIN_ROOT}/app/paths.py"` prints the path to Blender.

**Look:** read `look` in `series.json` and the section "Look" in `production-rules`. Load `${CLAUDE_PLUGIN_ROOT}/tools/blender/look.py` in every render, also for test frames, with `-P` after the `.blend` and before your own script. It prints `LOOK OK: <look>`; without that line the picture is not in the right look. Never save the `.blend` in that run. Set the normal full resolution: for `pixel` the script lowers it itself and saves the picture at full size. For `clay` it renders odd frames and copies each to the next one, so start every shot on an odd frame.

## Order

1. Build the scene from `SHOTS.md`, with the same frame numbers.
2. Render one test frame from **every** shot in the shooting plan and put them together in `test/preview.png`.
3. Look at it and answer for every shot: can you see what it says under "Intent"? If not, fix it before the full render.
4. Full render to `episodes/<episode>/frames/%04d.png`, in the background.

## Render

- Eevee, 24 samples. Time a few test frames first and tell the producer how long the full render will take.
- **Only one full render at a time**, because several stories can be in progress on the same graphics card. Start every full render from the episode folder, in the background, through the queue. It waits for its turn and then runs Blender with what follows the first `--`:

  ```
  python "${CLAUDE_PLUGIN_ROOT}/app/render.py" --series <series> --episode E01 -- -b scene_e01.blend --python-exit-code 3 -P "${CLAUDE_PLUGIN_ROOT}/tools/blender/look.py" -P anim.py -- frames 1 240
  ```

  If it prints `WAITING FOR THE RENDER`, report that you are waiting for another story's render and leave it running. Do not stop the other story's render. Test frames go straight through Blender, without the queue.
- Bake the geometry first; without it every frame takes noticeably longer.
- Finished frames are skipped. After an interruption delete the last frame, and after a scene change delete the frames it affects.
- If pictures repeat in the video, so there are fewer of them than video frames, write how many pictures have to be rendered to `render.total` in the episode folder before the full render, just the number. The app shows progress by it.
- When the render is done, create an empty file `render.done`.

## Common mistakes

- Numbers, signs and handles buried in the surface of a door: check up close.
- Light from the front exposes rough models. A silhouette needs light behind it.
- A character who is not in the scene is moved far away from it, not under the floor.
