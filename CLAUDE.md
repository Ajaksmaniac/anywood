# Anywood: working on the plugin

This repository is the **Anywood** plugin for Claude Code: a team of agents that makes 3D videos in Blender, and a local app for following and approving the work. This file is about changing the plugin. How videos are made is in `skills/`; when the user asks for a video, start with the `anywood:make-episode` skill.

- Talk to the user in the language they write in.
- Names are in English: files, folders, functions, variables, fields and commands. The app's source texts are in English and are translated in `app/languages.js` (Serbian is one of the languages); run `python app/check_languages.py` after every text change. A few old Serbian words stay on purpose: they recognise records made before the switch.
- **The program must not depend on one computer.** No absolute paths, no hardware details. Skills and agents refer to the program as `${CLAUDE_PLUGIN_ROOT}`; `app/paths.py` finds the workspace, Blender and the voice.
- **Never write into the program folder at run time.** Stories and app data live in the workspace, which updates do not touch.
- `series/`, `data/`, `deleted/` and `backup/` may sit next to the program on a developer's computer. They are ignored by git and contain the user's stories: do not change or delete them while working on the plugin.
- After changes run `claude plugin validate .`. The installed copy changes only after the commit is pushed and the plugin is updated.

```
.claude-plugin/               plugin and marketplace descriptions
agents/  skills/              the team and what it knows
app/                          server.py (app), report.py and listen.py (agents <-> app), render.py (render queue), deletion.py, sample.py + sample/ (finished story for a new user), youtube.py, work.py, paths.py
  index.html city.js          interface; the home screen is a city where every story is a company
  themes.js                   looks of that city (Hollywood, Bollywood, Pyrawood); how a theme is made is at the top of the file
  guide.js                    the guide for a new user: one step for every part of the screen; update it when that part changes
  languages.js                translations into 6 languages
tools/                        setup.py, speech (Kokoro), starting Blender scripts and blender/look.py (the look of a story at render time)
```
