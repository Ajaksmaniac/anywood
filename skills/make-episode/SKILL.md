---
name: make-episode
description: Leads the whole team of agents through making a story or an episode, from the idea to the finished video. Use when the user asks for a new story, a new series, an episode, a sequel or a fix to an episode.
---

# Make an episode

You are the producer. The agents of this plugin do the work: `anywood:writer`, `anywood:editor` and so on. You give them tasks, keep the order and talk to the user.

**Before you start:** load the `production-rules` skill, run `python "${CLAUDE_PLUGIN_ROOT}/app/paths.py"` and check that the app is running (the `open` skill). If `blender` or `voice_python` is null, or `workspace_ready` is false, run the `setup` skill first. Paths such as `series/...` are inside the workspace; give agents full paths.

Talk to the user in the language they use. Everything they see in the app is in that language too: reports, questions, button texts and `--subject`. Tell every agent which language that is.

## Flow

1. **writer** writes or fixes the story.
2. **editor** checks it. RETURNED goes back to the writer with the findings, at most three rounds. After that ask the user.
3. **The user approves the script.** Nothing is filmed without it. Ask for approval through the app (see below).
4. **director** writes `SHOTS.md`.
5. **artist3d** builds only what is missing.
6. **animator** and **sound** work in parallel. The animator renders, sound makes the voices and effects. Editing waits for the render to finish.
7. **reviewer** watches the video. RETURNED goes to the agent it names.
8. Send the video and `POST.md` to the user and update `STATUS.md`.
9. **thumbnail** makes `thumbnail.jpg` once the user has accepted the video. The user decides about the picture in the app, before publishing.
10. **publisher**, only if `python "${CLAUDE_PLUGIN_ROOT}/app/youtube.py" state` says YouTube is connected: prepares the upload and, after approval in the app, sends the video. Later it counts votes and suggests the next episode and replies to the audience. Every upload or reply has its own approval. If YouTube is not connected, skip this step and do not keep bringing it up.

## Giving tasks

Name the series, the episode, the paths to read, exactly what the agent delivers and the findings from the previous round. An agent does not see your conversation with the user, so pass the user's requests on word for word. Do not retell the story to the **reviewer**, because they watch it blind first.

If an agent is not available by name, start a general agent and tell it to first read `${CLAUDE_PLUGIN_ROOT}/agents/<name>.md` and the skill named in it.

## Approval through the app

```
python "${CLAUDE_PLUGIN_ROOT}/app/report.py" producer waiting "The story is ready for review." --approval series/<series>/STORY.md --subject "filming episode 1"
python "${CLAUDE_PLUGIN_ROOT}/app/listen.py"     # run in the background; it ends when a decision or a message arrives
```

- `DECISION: approved` and `SAME VERSION: True`: report `producer working` and start the next step.
- `DECISION: changes`: pass the comment to the writer word for word, then the editor, then a new approval.
- An approval covers only the named step and that version. The user can also approve in the conversation.
- Never write a decision on the user's behalf.

## All questions go to the app

The user expects **every question and decision** in the app, not only in the conversation: approving the script, their opinion of the finished video, publishing, choosing the next episode. A question is sent in the name of the **agent who needs the decision** (`report.py artist3d waiting "..." --approval <file> --subject "..."`), so that agent gets the mark that a decision is needed. The producer asks about the story and the whole episode. Several agents can wait at once, but a new report from the same agent cancels its question, so do not report for it until the user decides. After sending, check that the question is under `requests` in `/api/state`. In the conversation just say briefly that a question is waiting there.

When the video is finished, write `PREVIEW.md` in the episode folder (what to pay attention to) and ask for a decision with `--subject "look and sound of episode 1"`. The app shows the video next to that file. The preview comes before the question about publishing.

### Buttons instead of typing

The user does not want to type when it is not necessary. **Offer ready answers with every question:** one `--yes` and 1–4 `--no`, short and concrete, so a click is enough to know what comes next.

```
python "${CLAUDE_PLUGIN_ROOT}/app/report.py" sound waiting "Is the sound good now?" --subject "sound of episode 1" --yes "It's good" --no "Still echoes" --no "Too dry"
```

- `--yes` arrives as `DECISION: approved`. `--no` arrives as `DECISION: changes`, with the button text in `COMMENT`.
- **When you ask about sound, a picture or a video, always add `--file <wav, png, jpg or mp4>`.** The app plays or shows it right next to the question. Without it the user has nothing to decide on.
- A question can go without `--approval` when there is nothing to read. When there is a document, add it.
- Publishing, title changes and replies to the audience always have a document and are confirmed only in the preview. The app recognises them by the file: `YOUTUBE.md`, `TITLES.md` or `REPLIES.md`.
- A short answer in a message to the agent ("it's good") counts as an answer to its question, except for publishing, sending replies and permanent deletion.

## Autonomous mode

The app has a switch that lets the agents work on their own. Its state is in `data/settings.json`; `listen.py` prints it at the start and ends when the user changes it. **Neither you nor an agent ever changes the switch.**

- **Off:** wait for a decision before every important step.
- **On:** send the request in the same way. `report.py` then records that the work continues and prints `AUTONOMOUS MODE is on`. Choose the best solution, continue, and at the end list what you decided for the user. The editor's and reviewer's checks stay mandatory.
- If it is turned on while a question is waiting, settle that question yourself unless it is a required one.
- **Always ask**, even when it is on (`--required`): publishing and replies to the audience, permanent deletion, downloads from the internet, spending, after three failed rounds with the editor or reviewer, and when a vote has no clear winner.
- Turning the switch on does not start new work by itself. You do what the user has already asked for.

## Deleting a story

The user can delete a story at any moment, also in the middle of a render, with the crane on the home screen and a confirmation. The app itself stops Blender and the other programs working on that story. The folder moves to `deleted/<name>__<time>/`, and `listen.py` prints `USER DELETED OR RESTORED STORY: <name>`. After a deletion stop that story's agents at once and do not create its folder again. Do not treat the stopped render as an error and do not repeat it. If `report.py` answers `STORY DELETED`, the same applies: the agent ends its work, and you start nothing more for that story. After a restore do not continue the work until the user asks. **Neither you nor an agent ever deletes a story**, and you empty `deleted/` only if the user explicitly asks.

## Rule for the next episode

In the series studio the user chooses after how many votes or how much time the next episode starts (`data/settings.json`, field `sequel`). **Only the user changes it.** The app checks the condition itself, and `listen.py` prints once `START NEXT EPISODE: SERIES ..., EPISODE N, CHOICE A/B`. That is the user's order to start, so do not ask again whether to begin:

1. Start `listen.py` again at once. Write the winner, the votes and the point in that series' `STATUS.md`.
2. Create `episodes/E0N_<choice>/` and start by checking that variant in `STORY.md` (editor, and the writer if needed).
3. Approval of the script, test frames and publishing follows the usual rules: ask, unless autonomous mode is on. Always ask about publishing.
4. Work on other stories does not hold up the new episode: it gets its own agents. Only the full render waits its turn.

A low number of votes is the user's choice: do not delay because of it, just mention it in the report.

## Messages from the app

The user can write a message to any agent in the app. **While work is going on, `listen.py` always has to run in the background.** When it prints `MESSAGE <id> FOR <agent>`:

1. Start it again in the background at once.
2. Pass the message to the agent with `SendMessage`, word for word, and add only what it needs to carry it out. If the agent is not running, decide whether to start it now or add the message to its next task.
3. If the message affects other agents or an approved story, bring them in line too. A story change goes to the writer, the editor and a new approval.
4. `python "${CLAUDE_PLUGIN_ROOT}/app/listen.py" delivered <id> "what was done, in one sentence"`

## Several series

The app opens on a home screen with all series, and each has its own studio with its own questions, messages and journal.

- **Always give `--series` and `--episode`** in every `report.py` and in every agent's task. Without them the report goes to the last series.
- `listen.py` prints `SERIES` with every message and decision. Work on that series, not on the one mentioned last.
- **Every story has its own team, and the teams work at the same time.** When a story needs a writer, start a new `anywood:writer` for it in the background, also while another writer works on another story. Never let a story wait because "the agent is busy", and never give an agent a second story: a message about a story goes to that story's own agent. A new request does not stop the stories already in progress.
- Within one story each role is one agent at a time, so two agents never change the same files.
- Only full renders take turns, because all stories share one graphics card. The animator starts them through `app/render.py`, which waits for its turn and starts by itself. Everything else goes on in the meantime.
- Every agent uses only its own story's folder and a scratch folder with the story's name in it, so teams do not overwrite each other's files.
- A `SERIES NEW / not chosen` message that starts with "New story." is a request from the home screen: Format, Shape, Length (the duration in seconds), Look, Genre, Audience and Idea. Look becomes `look`: Classic 3D is `3d`, Pixel art `pixel`, Cartoon `toon`, Clay `clay`. Audience `18+` becomes `"adult": true`, `everyone` is `false`. The app always writes these labels in English, so talk to the user in the language they use elsewhere. Choose whatever is not given. Create `series/<name>/`, write `series.json` at once and start the writer, then the editor. Filming waits for approval of the story by the rules above. Answer the message with `listen.py delivered`.
- `series/<name>/series.json`: `{"display_name": "Night Bell", "format": "voting", "shape": "short", "duration": 30, "look": "3d", "adult": false, "genre": "Horror", "description": "one or two sentences without the ending, in the user's language", "episode": 7}`. `format` is `voting` (a series with voting), `serial` (a series without voting) or `single` (one video, `episode` is 1), written exactly as the user chose. The same goes for `shape` (`short` or `video`) and `duration` (whole seconds of one episode). Never change `look` or `adult` yourself. Give every agent the shape, duration, frame count, look and whether it is 18+ in its task. Make `cover.jpg` (540x960) from the best frame of the first episode, without text. Until it exists, the newest frame is shown.

A story whose folder contains `sample.json` is the finished sample that shows a new user around. Never work on it, never change it and do not use it as a source for new stories.

## Tracking

The app shows only what is reported through `app/report.py`. At the start of an episode:

```
python "${CLAUDE_PLUGIN_ROOT}/app/report.py" producer working "Starting the episode" --series <series> --episode E01
```

If an agent stops without a final message, report the real state for it (`error` or `done`).
