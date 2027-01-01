---
name: sound-and-editing
description: Character voices, sound effects, subtitles, image processing and assembling the finished mp4. Use when the shooting plan is ready.
---

# Sound and editing

**Shape and duration:** read `shape` and `duration` in `series/<name>/series.json` and the section "Shape and duration" in the `production-rules` skill. The numbers in this skill are for a 30 s short; recalculate them for anything else. Set the dimensions, the end of the video and the subtitle position from them instead of copying the example.

**Story format:** read `format` in `series/<name>/series.json` and the section "Formats" in the `production-rules` skill. Everything about the A/B choice in this skill applies only to `voting`. For the other formats the last 5 s carry only the text from the script, without options.

Start from `${CLAUDE_PLUGIN_ROOT}/tools/blender/example/speech_e01.py` and `finish_e01.py`. Copy them to the episode folder.

## Speech

- `${CLAUDE_PLUGIN_ROOT}/tools/voice/speech.py`, run with the Python that `python "${CLAUDE_PLUGIN_ROOT}/app/paths.py"` prints as `voice_python`. The voice and settings are in `characters/<character>/voice/settings.md` and are locked.
- Make the speech and measure it first, and only then place the subtitles. Lines do not overlap.
- Speech is at least 2.5 times louder than the background. A hit must not cover a word.

## Sound

- Sound supports the picture. It must not carry an important event alone.
- Silence before an important moment. No clipping: peak at 0.89 at most.
- Effects are made by script, or downloaded with the user's permission and an entry in `LICENSES.md`.

## Picture

For `look` other than `3d` (see `production-rules`) do not add grain, blur, colour shift or scan lines from the example, and do not scale the frames: they would spoil the look.

## Subtitles and choice

- Everything spoken is also written, at most 4–5 words at a time, in the language of the video.
- The choice stays for the last 5 seconds over the image of what is being decided, darkened so it is readable.
- Call to action: "Comment A or B. You decide what happens next."

## Output

`episodes/<episode>/<episode>_<Title>.mp4`: 720 frames, 24 fps, 1080x1920, H.264 + AAC. Next to it `POST.md` with the description, without giving away the ending.

You cannot hear the sound. Check it by measuring and say clearly what the user should listen to themselves.
