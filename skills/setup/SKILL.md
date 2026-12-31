---
name: setup
description: First-time setup of Anywood - the folder for stories, Blender and the voice. Use right after installing the plugin, when the user wants to move the stories folder, or when Blender or the voice is missing.
---

# Setup

Talk to the user in the language they use. Explain what is missing in plain words, without file names they do not need.

1. Run `python "${CLAUDE_PLUGIN_ROOT}/tools/setup.py"`. It only checks and changes nothing. If the `python` command does not exist, tell the user to install Python 3.10 or newer from python.org.
2. **Stories folder.** If `workspace_ready` is false, ask where the stories should live and suggest the printed `workspace`. A story with its frames can take a few GB, so a disk with free space is best. If the user already has Anywood stories, use the folder that contains their `series` folder. Then run `python "${CLAUDE_PLUGIN_ROOT}/app/paths.py" set workspace "<folder>"`. This never moves or deletes existing stories.
3. **Blender.** If `blender` is null, ask whether it is installed somewhere else and save its path with `paths.py set blender "<path>"`. If it is not installed, send the user to blender.org; version 5.3 is the one the scripts were made for. Do not install it yourself.
4. **Voice.** If `voice` is null, ask before downloading anything: the free Kokoro voice from the kokoro-onnx project on GitHub, about 350 MB, plus Python libraries from PyPI. It runs only on this computer. After a yes, run `python "${CLAUDE_PLUGIN_ROOT}/tools/setup.py" voice` in the background and wait for it to finish. Without the voice the user can still write stories and make videos with subtitles only.
5. Run the check again and tell the user briefly what is ready.
6. Open the app with the `open` skill and suggest making a first story.

YouTube is optional. The user connects it later in the app, if they want to.
