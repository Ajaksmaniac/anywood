---
name: video-review
description: Final check of a finished video through the eyes of someone seeing the story for the first time, then against the script and the technical requirements. Use before sending the video to the user.
---

# Video review

**Shape and duration:** read `shape` and `duration` in `series/<name>/series.json` and the section "Shape and duration" in the `production-rules` skill. The numbers in this skill are for a 30 s short; recalculate them for anything else. Check the duration, frame count and dimensions of the finished mp4 against them. Also check that the whole video is in the chosen `look`, and that nothing crosses the limits under "Who it is for" in `production-rules`.

**Story format:** read `format` in `series/<name>/series.json` and the section "Formats" in the `production-rules` skill. Everything about the A/B choice in this skill applies only to `voting`. For `serial` check that the ending makes you want the next episode, and for `single` that the story is finished. Options A and B in those two formats are a mistake.

**Genre:** with free logic (section "Logic and genre" in the `production-rules` skill) magic, impossible physics and unexplained things are not a mistake in the video. A mistake is only what cannot be followed or does not match the script.

## 1. Watching blind

**Before you read the script** take one frame for every second (30 frames, with subtitles) and look at them in order. Write down:

1. Where does it take place and who is there?
2. What happened, step by step?
3. What does the character have to decide, and why?
4. Where were you confused?

Do not change this later, not even after reading the script.

## 2. Comparison

Now read the episode in `STORY.md` and `SHOTS.md`. A difference between what you understood and what is written is a **mistake in the video**, not in the viewer.

## 3. Technical check

- 720 frames, 24 fps, 1080x1920, sound to the end
- Subtitles correct, readable and inside the safe area
- Choice visible for at least 5 seconds
- No holes in the geometry, floating parts or black stretches longer than 12 frames

## 4. Decision

Write in `episodes/<episode>/REVIEW.md`: what you understood blind, the findings and the decision **PASS** or **RETURNED**, with the name of the agent it goes back to and the exact frames. Do not fix anything yourself.
