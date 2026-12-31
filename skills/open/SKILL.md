---
name: open
description: Opens the Anywood app, the local studio where the user follows the agents, answers their questions and starts new stories. Use when the user wants to open, start or show Anywood, or before work on a story begins.
---

# Open the app

1. Run `python "${CLAUDE_PLUGIN_ROOT}/app/paths.py"`. If `workspace_ready` is false, run the `setup` skill first.
2. Check whether http://localhost:3070/api/state answers. If it does, the app is already running, so do not start a second one.
3. If it does not, run `python "${CLAUDE_PLUGIN_ROOT}/app/server.py"` in the background, with a short description in the user's language. It runs until this session ends.
4. Run `python "${CLAUDE_PLUGIN_ROOT}/app/listen.py"` in the background, so that messages and requests from the app reach you. If it prints `ANOTHER PROCESS IS ALREADY LISTENING`, another conversation receives them; tell the user.
5. Open http://localhost:3070 in the built-in browser if you have one. Otherwise give the user the link.

When `listen.py` ends, read its output, start it again at once and handle what arrived by the `make-episode` skill.
