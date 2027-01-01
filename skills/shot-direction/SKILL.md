---
name: shot-direction
description: Turning an approved script into a shooting plan with shots, camera, light and timing. Use after the script is approved and before the 3D work.
---

# Shot direction

**Shape and duration:** read `shape` and `duration` in `series/<name>/series.json` and the section "Shape and duration" in the `production-rules` skill. The numbers in this skill are for a 30 s short; recalculate them for anything else. The frames have to add up to `duration × 24`, and the composition follows the shape. Plan for the `look` too (section "Look" in `production-rules`).

**Story format:** read `format` in `series/<name>/series.json` and the section "Formats" in the `production-rules` skill. Everything about the A/B choice in this skill applies only to `voting`. For the other formats the last 120 frames are a closing image with a short text, as written in the script.

The result is `episodes/<episode>/SHOTS.md`. The animator works from it without further questions.

## For every shot

| Field | What you write |
|---|---|
| Frames | from–to, at 24 fps, exactly 720 in total |
| Intent | what the viewer has to understand from this shot |
| Camera | place, height, direction, movement, lens |
| Characters | where they stand, where they look, what they do |
| Light | which source is on, what is in shadow |
| Sound and speech | the exact line and the frame it starts on |
| Transition | cut, black or movement, and why |

## Rules

- **Space first, tension second.** The viewer has to know where they are before something happens.
- Every entrance, exit, closing door and change of place is **seen**.
- A black screen lasts 12 frames at most, unless it carries readable text.
- The shot before the choice shows what is being decided. The choice is written over that image, not on an empty background.
- An important detail stays in the shot for at least 24 frames.
- The last 120 frames are the choice.
- Check that the shot is understandable without sound.
- Keep important things out of the top 220 and bottom 350 pixels.
- Plan for what is available: simple models work as silhouettes, in shadow and in short shots. Read the limits in `CHARACTER.md`.

End with a list of everything that does not exist yet: models, locations, objects and sounds.
