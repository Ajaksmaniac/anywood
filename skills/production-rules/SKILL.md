---
name: production-rules
description: The general rules for every Anywood video - formats, shape and duration, rhythm, what a new series needs, and where the files go. Load before writing, filming, reviewing or publishing any Anywood story.
---

# Production rules

Anywood makes 3D videos locally in Blender, for **any story and genre**: a vertical short or a horizontal video. The user chooses the shape and duration (see "Shape and duration"). How a video ends depends on the story format (see "Formats"). Talk to the user in the language they write in.

**Names are in English:** files, folders, functions, variables, fields and commands.

**Videos are in English** unless the user says otherwise: speech, subtitles, text in the picture, the A/B choice and the post description. Scene descriptions in the script and everything the agents report are in the user's language.

These are general rules. Everything that belongs to one story is in `series/<name>/` in the workspace. `python "${CLAUDE_PLUGIN_ROOT}/app/paths.py"` prints where the workspace is; the program folder is replaced by updates, so never write anything into it.

## Formats

The format is in `series/<name>/series.json`, field `format`. **Read it before writing, filming and publishing.** Only the user changes it.

| `format` | What it is | Last 5 s (frames 601–720) |
|---|---|---|
| `voting` | a series where the audience chooses what happens next | the question, options A and B, a call to vote |
| `serial` | a series with a story decided in advance, episodes in order | a tense image that opens a question and a short text such as "Part 2 is next." No options, and do not ask the audience what should happen |
| `single` | one standalone video | the end of the story: a twist or an image that explains everything. No teaser for a sequel |

Where the rules below and the skills mention the A/B choice, voting, branches and points, that applies **only to `voting`**. If the field is missing, the format is `voting`.

- `serial`: `STORY.md` has a single line, without variants. The episode folder is `E0X`. Every episode resolves one thing and opens the next.
- `single`: only `E01`. The beginning, twist and end fit into the chosen duration. No season question, and every clue has to be resolved in the video. `episode` in `series.json` is 1.

## Shape and duration

They are in `series/<name>/series.json`, fields `shape` and `duration` (seconds of one video or episode). **Read them together with the format.** Only the user changes them. If the fields are missing: `short`, 30.

| `shape` | Picture | Important text |
|---|---|---|
| `short` | vertical, 1080x1920 | outside the top 220 and bottom 350 pixels |
| `video` | horizontal, 1920x1080 | outside the outer 5%, subtitles in the bottom fifth |

**All numbers in this skill and in the others (30 s, 720 frames, 45 words, frames 601–720) are written for a 30 s short.** For another duration recalculate:

- Total frames: `duration × 24`, exactly.
- Ending: the last 5 s. Up to 15 s it is 3 s, and over 60 s it can be up to 10 s. With voting the choice always stays for at least 5 s.
- The hook is always the first 2 s. The other parts of the "Rhythm" table stretch in proportion.
- Speech: about 1.5 words per second at most.
- The story grows with the duration: one change up to 30 s, and beyond that roughly one new fact or turn for every 15–20 s. Do not stretch a short story with empty shots.
- For `video` frame for the width. Do not crop a vertical shot into a horizontal one.

## Look

`look` in `series.json`. Only the user changes it, and it is the same in every episode. If the field is missing: `3d`.

| `look` | In the app | What it means for the work |
|---|---|---|
| `3d` | Classic 3D | realistic light and materials |
| `pixel` | Pixel art | the picture has only 216 pixels on the short side: large simple shapes, clear silhouettes, strong colour differences, closer shots. Nothing small may carry the story. |
| `toon` | Cartoon | flat colours in three steps of light with dark outlines: plain colours instead of detailed textures, light from one clear side |
| `clay` | Clay | soft rounded shapes, slightly uneven, no thin parts. Movement goes in steps of two frames, so avoid fast camera moves. |

Characters and places are built and animated in Blender for every look. `${CLAUDE_PLUGIN_ROOT}/tools/blender/look.py` turns the scene into the chosen look at render time. **Every picture that is judged or shown is rendered with it**: test frames, reference images, the full render and the thumbnail. Subtitles and titles are added later and stay sharp in every look.

## Who it is for

`adult` in `series.json`: `true` only if the user chose 18+. Only the user changes it. If the field is missing, the story is for everyone: no explicit violence and no strong language.

With `adult: true` the story may have strong horror, visible violence with blood and its consequences, strong language and heavy themes, when the story needs them. Shock alone is not a story. These stay out of every video, also with 18+:

- sexual content and nudity
- violence against children, or children in scenes made for adults
- real people, and glorifying hatred, terrorism or self-harm, or instructions for it
- torture or gore as the only point of a scene

The title, thumbnail, description and cover are seen by everyone, so they stay without graphic detail.

## Logic and genre

How strictly a story has to make sense depends on `genre` in `series/<name>/series.json` (written in the user's language) and on the tone in `BIBLE.md`.

- **Free logic:** fantasy, fairy tale, surreal or absurd story, cartoon-like comedy, and any mix with one of these. Magic, physics, objects and characters do not have to be logical or explained. "It is magic" or "it is funnier that way" is reason enough, and a rule of the world may be bent for a joke, a surprise or a good picture.
- **Realistic logic:** everything else, such as crime, drama, thriller or horror in our world. If something supernatural exists in it, that part is free and the rest is realistic.

In every genre the audience has to be able to **follow** the story: who is there, what happened and, with `voting`, what they are choosing. If the genre is not clear, choose free logic for anything with magic or impossible beings. What the user says about the logic of their story comes before these rules.

## Team of agents

Stories and episodes are made by the agents of this plugin: `writer`, `editor`, `director`, `artist3d`, `animator`, `sound`, `reviewer`, `thumbnail`, and optionally `publisher` (only when YouTube is connected). You are the producer. **The flow and rules are in the `make-episode` skill; always start from it.** A user who asks for a video is asking for this team, so start the agents for this work without asking again.

The user follows the work in the app (http://localhost:3070; the `open` skill starts it). It shows only what is reported through `app/report.py`. If `report.py` answers `STORY DELETED`, the user has deleted the story: stop at once, write nothing more in its folder and finish.

**No filming without an approved script.** The editor has to pass it, and then the user has to approve it. Exception: when the user has turned on autonomous mode in the app, the editor's pass is enough. Only the user changes that switch, and publishing and replies to the audience always need their approval.

## When the user asks for a video

**If it is not clear whether they are continuing an existing series or want a new one, ask only that.**

### New series

Ask everything at once, in one short message. Offer a suggestion for every question and mention that they can say "you choose". First ask about the format (voting, serial or a single video), the shape (short or video), the duration (a short in seconds, a video in minutes; `series.json` always stores seconds), the look and whether it is 18+. If the request comes from the app's home screen, the format, shape, duration, look, genre and audience are already chosen, so choose the rest yourself.

1. Genre and mood
2. Story: their idea or your suggestion
3. Characters: who they are, how they look, how they sound
4. Place and time
5. Number of episodes (suggestion: 7)
6. A narrator or only subtitles

Whatever they leave to you, choose yourself and do not ask again. If they say "choose everything", start writing at once. Then:

1. Create `series/<name>/` with the structure below.
2. Write the **whole script in advance**, with all branches and endings, in `STORY.md`.
3. Write `CHARACTER.md` for every character and the style of the series in `STYLE.md`.
4. Show the user a short overview. Filming starts when they approve it.

### Continuing a series

Read `STATUS.md`, `STORY.md`, `STYLE.md` and the cards of the characters who appear. Ask only which choice won, if that is not written yet.

## Rules for every video

- **Exactly the chosen duration and shape**, 24 fps, H.264 + AAC. For a 30 s short that is 720 frames, 1080x1920.
- **The last 5 s (frames 601–720) depend on the format.** With voting it is the choice: the question, options A and B and a call to vote, over the image of what is being decided. Always exactly two options.
- **Everything important has to be visible.** At every moment the viewer knows who is where and why there is a choice.
- **The story does not change along the way** without agreement with the user.
- **The look and voice of characters are locked** once the user approves them. A character is loaded from `look.blend`, not built again. Changes only on request, recorded in `CHARACTER.md`.
- Locations are stored and reused.
- About 45 spoken words per video at most. Everything spoken is also subtitled.
- Keep important text out of the top 220 and bottom 350 pixels, because phone apps cover them.
- No recognisable characters, masks or music that belong to others. No explicit violence unless the story is 18+ (see "Who it is for").
- A real person's voice only with their consent.
- Record the source and licence of everything downloaded in `LICENSES.md`. Only what may be used commercially. Ask the user before downloading.
- Nothing is published and no reply is sent to the audience until the user approves exactly that video and text in the app (agent `publisher`, only when YouTube is connected).

## Rhythm

| Time | Frames | What happens |
|---|---|---|
| 0–2 s | 1–48 | Hook: an image or a line that stops the viewer |
| 2–10 s | 49–240 | The situation and the first sign of change |
| 10–20 s | 241–480 | Tension grows, one new fact |
| 20–25 s | 481–600 | Climax, then a cut |
| 25–30 s | 601–720 | Ending by format: the A/B choice, a teaser for the sequel or the end |

Do not repeat the same trick in two videos in a row.

## Writing a story with voting

- Only the variant that wins is filmed, but both are written in advance.
- Both variants of an episode end in the **same place and with the same question**. That keeps the story from growing out of control.
- Choices still have to matter: some carry a hidden point, and the points and the last vote decide the ending.
- Both options have to be tempting. No obviously "right" answer.

## Steps for one video

1. Create `episodes/E0X_<variant>/` with that episode's scripts.
2. Load the location and characters, then animate from the script.
3. Render 4–6 test frames, look at them and fix them before the full render.
4. Full render, processing, sound, editing.
5. Check the finished mp4: duration, sound, frames from every part, subtitles and spelling.
6. Send the video and suggest a post description (with the A/B question only for voting).
7. Write in `STATUS.md` what was done.

## Technical notes

- Blender 5.3, Eevee render. `python "${CLAUDE_PLUGIN_ROOT}/app/paths.py"` prints the paths to Blender, the Python for speech and the workspace.
- Starting scripts are in `${CLAUDE_PLUGIN_ROOT}/tools/blender/example/` (scene, baking, render, speech, editing). Copy them to the episode folder; do not change the example.
- **Bake the geometry before rendering.** It shortens every frame considerably.
- **Only one full render at a time**, for all stories together: `app/render.py` keeps the queue. Test frames and processing on the processor can run alongside it.
- Speech: Kokoro (`${CLAUDE_PLUGIN_ROOT}/tools/voice/`), free and local. Claude cannot hear sound, so the user chooses the voice.
- The render skips finished frames. After an interruption delete the last frame, and after a scene change delete all old frames of that episode.

## Workspace

```
data/                         app data: messages, decisions, settings
deleted/                      stories the user deleted in the app; do not use them and do not empty it yourself
series/<name>/
  series.json  cover.jpg      title, genre, description and picture for the app's home screen
  BIBLE.md  STORY.md  LOGIC_CHECK.md  STYLE.md  STATUS.md  LICENSES.md
  characters/<character>/     CHARACTER.md, look.blend, reference_*.png, voice/
  locations/                  stored scenes
  sounds/                     sounds shared by the episodes
  episodes/E0X_<variant>/     scripts, frames, finished video
```
