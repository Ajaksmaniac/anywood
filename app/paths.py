"""Where things are. The program (this folder, replaced by updates) is separate from the workspace with stories and data.
python paths.py                      print all paths
python paths.py set workspace <dir>  remember the workspace (same for blender and voice)"""
import glob, json, os, re, shutil, sys
CONFIG = os.environ.get('ANYWOOD_CONFIG') or os.path.join(os.path.expanduser('~'), '.anywood', 'config.json'); HOME = os.path.dirname(os.path.abspath(CONFIG))
PROGRAM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def config():
    try:
        with open(CONFIG, encoding='utf8') as f: d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError): return {}
def write_json(p, d):
    """The new content reaches the disk before it replaces the old file, so a power cut leaves the old or the new version, never an empty one."""
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True); t = '%s.%d.fresh' % (p, os.getpid())
    with open(t, 'w', encoding='utf8') as f: json.dump(d, f, ensure_ascii=False, indent=1); f.flush(); os.fsync(f.fileno())
    os.replace(t, p)
def append_row(p, d):
    """One row at the end of a .jsonl file. If a power cut left the last row unfinished, the new one starts on its own line."""
    with open(p, 'ab+') as f:
        n = f.seek(0, 2); f.seek(max(0, n - 1)); cut = n and f.read(1) != b'\n'
        f.write((b'\n' if cut else b'') + json.dumps(d, ensure_ascii=False).encode('utf8') + b'\n'); f.flush(); os.fsync(f.fileno())
def save(**k):
    d = config()
    if all(d.get(a) == b for a, b in k.items()): return
    d.update(k); write_json(CONFIG, d)
def workspace():
    """Workspace: the variable, then the setting, then the program folder if stories are already in it, then ~/Anywood."""
    p = os.environ.get('ANYWOOD_HOME') or config().get('workspace')
    if not p: p = PROGRAM if os.path.isdir(os.path.join(PROGRAM, 'series')) else os.path.join(os.path.expanduser('~'), 'Anywood')
    return os.path.abspath(p)
WORKSPACE = workspace(); DATA = os.environ.get('ANYWOOD_DATA') or os.path.join(WORKSPACE, 'data')
def find(p):
    """A path from a command: as given, or inside the workspace if it does not exist as given."""
    q = os.path.join(WORKSPACE, p); return os.path.abspath(p if os.path.isabs(p) or os.path.exists(p) or not os.path.exists(q) else q)
def blender():
    p = os.environ.get('ANYWOOD_BLENDER') or config().get('blender') or shutil.which('blender')
    if p: return p
    L = [x for r in ('ProgramFiles', 'ProgramW6432') if os.environ.get(r) for x in glob.glob(os.path.join(os.environ[r], 'Blender Foundation', '*', 'blender.exe'))] + glob.glob('/Applications/Blender*.app/Contents/MacOS/Blender')
    return max(L, key=lambda x: [int(n) for n in re.findall(r'\d+', os.path.basename(os.path.dirname(x)))], default=None)
def voice():
    """Folder with the speech model and environment. It can be outside the program, so updates do not delete it."""
    p = config().get('voice') or os.path.join(HOME, 'voice'); return p if os.path.isdir(os.path.join(p, 'model')) else os.path.join(PROGRAM, 'tools', 'voice')
def voice_python():
    return next((p for p in (os.path.join(voice(), 'venv', *x) for x in (('Scripts', 'python.exe'), ('bin', 'python'))) if os.path.exists(p)), None)
def transcripts(d): return os.path.join(os.path.expanduser('~'), '.claude', 'projects', re.sub(r'[^A-Za-z0-9]', '-', os.path.abspath(d)))
def projects():
    """Folders Claude works from for this workspace, so the app can find the steps of the agents."""
    try:
        with open(os.path.join(DATA, 'projects.json'), encoding='utf8') as f: L = json.load(f)
    except (OSError, ValueError): L = []
    return [WORKSPACE] + [p for p in L if p != WORKSPACE]
def note_project():
    d = os.getcwd()
    while d not in projects():
        if os.path.isdir(transcripts(d)):
            write_json(os.path.join(DATA, 'projects.json'), projects()[1:] + [d])
            return
        if os.path.dirname(d) == d: return
        d = os.path.dirname(d)
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8'); a = sys.argv[1:]
    if a:
        if len(a) != 3 or a[0] != 'set' or a[1] not in ('workspace', 'blender', 'voice'): sys.exit(__doc__)
        p = os.path.abspath(os.path.expanduser(a[2]))
        if a[1] == 'workspace': os.makedirs(os.path.join(p, 'series'), exist_ok=True)
        elif not os.path.exists(p): sys.exit('Does not exist: ' + p)
        save(**{a[1]: p}); WORKSPACE = workspace(); DATA = os.environ.get('ANYWOOD_DATA') or os.path.join(WORKSPACE, 'data')
    print(json.dumps(dict(program=PROGRAM, workspace=WORKSPACE, workspace_ready=os.path.isdir(os.path.join(WORKSPACE, 'series')), data=DATA, blender=blender(), voice_python=voice_python()), ensure_ascii=False, indent=1))
