# Anywood

A studio for 3D videos on your own computer, as a plugin for [Claude Code](https://claude.com/claude-code). A team of agents writes the story, plans the shots, builds the scenes in Blender, makes the voices and edits the video. You follow the work live in a local app and approve the important steps.

## What it makes

- **Shorts and videos.** Vertical shorts from 10 seconds to 3 minutes, or horizontal videos from 1 to 10 minutes.
- **Three kinds of story.** A series where the audience votes A or B on what happens next, a series without voting, or a single video.
- **Any genre.** Horror, crime, science fiction, fantasy, thriller, comedy, or let the team surprise you.

## How it works

Every story has its own team, and several stories can be in progress at the same time. Only the full renders take turns, because they share one graphics card.

| Agent | What it does |
|---|---|
| Writer | Writes the story and the episodes |
| Editor | Looks for contradictions and unclear points before filming |
| Director | Turns the script into a shooting plan |
| 3D artist | Builds characters, objects and places in Blender |
| Animator | Animates and renders the frames |
| Sound and editing | Makes the voices, effects and subtitles, and assembles the video |
| Quality check | Watches the finished video like someone seeing it for the first time |
| Thumbnail | Makes the cover picture of the finished video |
| Publishing and audience | Optional: uploads to YouTube, counts votes and suggests replies |

In the app you can:

- start a new story, with or without an idea of your own
- choose its look: classic 3D, pixel art, cartoon or clay
- mark a story as 18+
- see what every agent is doing, step by step
- answer questions with one click, or write a message to any agent
- let the agents work on their own; they still ask before publishing or replying to viewers
- delete a story at any moment, and restore it if you change your mind
- choose one of six languages and a look for the city on the home screen

## What you need

- Claude Code and a paid Claude plan or API access
- Windows, the only system it has been tried on
- [Python](https://www.python.org/downloads/) 3.10 or newer
- [Blender](https://www.blender.org/download/) 5.3 and a graphics card that can run its Eevee renderer
- About 350 MB for the voice model, plus its Python libraries, and a few GB for every story

## Install

In Claude Code:

```
/plugin marketplace add https://github.com/Ajaksmaniac/anywood.git
/plugin install anywood@anywood
/anywood:setup
```

The setup checks what is missing, asks where to keep your stories, and asks before it downloads the voice.

## Use

```
/anywood:open
```

This opens the app at http://localhost:3070. A finished sample episode is already there, so you can look around before you install Blender or the voice. A short guide opens the first time and explains every part of the screen; the **Guide** button opens it again. You can delete it, and bring it back from the **New story** window.

To make your own, click **New story**, choose the format, shape, length, look, genre and audience, and send. Keep the Claude Code conversation open while the team works. Before filming you get the script to approve, unless you have let the agents work on their own.

## Update

```
/plugin marketplace update anywood
/plugin update anywood@anywood
```

Then restart Claude Code. Your stories are in the folder you chose, and updates do not touch them.

## Costs

Anywood itself is free. Blender, Python and the voice are free too, and rendering and speech run on your computer. The agents use your own Claude plan or API credit, and a whole episode, or several stories at once, can use a lot of it.

## Privacy

- The app is reachable only from your own computer.
- Claude processes the stories, files and test pictures the agents work with, under your agreement with Anthropic.
- YouTube is optional. You connect it with your own Google Cloud project, and the sign-in is stored in your user folder, outside the program.
- Nothing is published and no reply is sent until you approve that exact content.

## Before you publish a video

You are responsible for what you publish. Watch the whole video first, check that names, music and other material you add are yours to use, and follow YouTube's rules on [AI content](https://support.google.com/youtube/answer/14328491) and [monetization](https://support.google.com/youtube/answer/1311392).

## Support

Anywood is free. If you like it, you can support its development with a donation: [paypal.me/Ajaksmaniac](https://paypal.me/Ajaksmaniac). Donations are voluntary and do not unlock anything.

## License

Copyright (C) 2026 Ajaksmaniac. Anywood is free software under the [GNU General Public License](LICENSE), version 3 or, at your option, any later version. It comes without any warranty. The videos you make with it are not covered by this license.

The sample episode in `app/sample` (its story, pictures, sound and video) is not under the GPL. Copyright (C) 2026 Ajaksmaniac, all rights reserved. You may pass it on unchanged as part of Anywood.

## Third-party software

These are downloaded separately and are not part of this repository:

| Software | License |
|---|---|
| [Blender](https://www.blender.org/about/license/) | GNU GPL |
| [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) model and voices | Apache 2.0 |
| [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) | MIT |
| espeak-ng and phonemizer, used by kokoro-onnx | GNU GPL 3.0 |

Anywood is an independent project. It is not made, sponsored or endorsed by Anthropic, the Blender Foundation, Google or YouTube. Their names belong to their owners.
