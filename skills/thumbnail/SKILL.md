---
name: thumbnail
description: Making the thumbnail (cover picture) of a finished video in Blender, so people understand it at a glance and want to watch. Use after the video has passed the review and before publishing.
---

# Thumbnail

**Read first:** `shape`, `look` and `adult` in `series/<name>/series.json`, the sections about them in the `production-rules` skill, `POST.md` of the episode and the finished frames.

You deliver one file, `episodes/<episode>/thumbnail.jpg`:

| `shape` | Size | Where it is used |
|---|---|---|
| `video` | 1280x720, JPEG, at most 2 MB | YouTube gets it together with the video |
| `short` | 1080x1920, JPEG, at most 2 MB | for the user; it is not sent to YouTube with a Short |

## Order

1. Look at the video and choose three moments that raise a question. Prefer one large face or object over a whole room.
2. Make each as a new still from the episode's `.blend` when a better angle or light helps, otherwise from a finished frame. Load `look.py` before rendering, as in the `animation-and-render` skill, so the picture matches the video. Do not save changes to the `.blend`, and do not start while the animator is rendering.
3. Put the draft pictures into `test/thumbnails.png` next to each other, and also at 160 pixels wide. Choose the one that is clear when small.
4. Finish it: one subject, strong contrast with the background, at most four words.

## Rules

- **The picture must be true.** Nothing that does not happen in the video, and nothing that gives away the ending.
- Text in the language of the video, large enough to read at 160 pixels, and not a copy of the title. Often no text is better. Keep the bottom right corner free, because YouTube writes the duration there.
- **In a series** (`format` is not `single`) every thumbnail has `PART 1`, `PART 2` and so on, by the episode number, always in the same place, font and colour, so the episodes are recognised as one series. This does not count towards the four words, and it stays when the user asks for a picture without text.
- The characters look exactly as in the video.
- No blood, wounds or other graphic detail, **also when the story is 18+**: everyone sees the thumbnail, including people who cannot open the video.
- No logos, real people or characters that belong to others. Fonts only ones already on the computer.
- Make it by script, so a change is quick. Look at the finished file before you hand it over.

## Approval

The producer asks the user in the name of the `thumbnail` agent, and the app shows the picture next to the question:

```
python "${CLAUDE_PLUGIN_ROOT}/app/report.py" thumbnail waiting "Is this thumbnail good?" --series <series> --episode E01 --file <episode>/thumbnail.jpg --subject "thumbnail of episode 1" --yes "Use it" --no "Another moment" --no "Different text" --no "Without text"
```

After a change the question is asked again. If the picture changes after `YOUTUBE.md` was prepared, `youtube.py` refuses the upload until it is prepared and approved again.
