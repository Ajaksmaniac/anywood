"""Deleting a story at any moment, also while agents and Blender work on it.
A story is deleted the moment it is written down in deletions.json. Its work is stopped, and its folder moves to deleted/ as soon as nothing holds it.
Until a restored or new story takes the name, whatever an agent still writes under that name stays hidden and follows the folder."""
import json, os, re, signal, subprocess, sys, time
import paths
SERIES = os.path.join(paths.WORKSPACE, 'series'); DELETED = os.path.join(paths.WORKSPACE, 'deleted'); F = os.path.join(paths.DATA, 'deletions.json')
WORKERS = re.compile(r'(blender|python[\d.]*w?|ffmpeg|ffprobe)(\.exe)?$', re.I); SHELLS = re.compile(r'(bash|sh|zsh|cmd|powershell|pwsh)(\.exe)?$', re.I)
OWN = re.compile(r'(server|listen|report|render)\.py\b')                                    # the app and its helpers serve all stories

def load():
    try:
        with open(F, encoding='utf8') as f: d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError): return {}
def save(d):
    os.makedirs(paths.DATA, exist_ok=True); t = F + '.fresh'
    with open(t, 'w', encoding='utf8') as f: json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(t, F)
def is_deleted(s, D=None):
    """True while the name belongs to a deleted story. A series.json made after the folder moved away means a new story with the same name."""
    d = (load() if D is None else D).get(s)
    if not d: return False
    try: return not (d.get('moved') and os.path.getmtime(os.path.join(SERIES, s, 'series.json')) > d['moved'])
    except OSError: return True

def delete(s):
    i = s + '__' + time.strftime('%Y%m%d_%H%M%S'); D = load(); D[s] = dict(id=i, t=time.time()); save(D)
    try: stop_work(s)
    except Exception as x: print('Stopping work:', x, flush=True)                    # the story is deleted anyway
    for _ in range(5):
        if tidy(s): break
        time.sleep(.2)
    return i
def tidy(only=None):
    """Moves the folders of deleted stories to deleted/. Returns False if something still holds one of them."""
    D = load(); done = True
    for s, d in list(D.items()):
        if only not in (None, s): continue
        p = os.path.join(SERIES, s); q = os.path.join(DELETED, d['id'])
        if not is_deleted(s, D): D.pop(s); save(D); continue
        try:
            if os.path.isdir(p):
                os.makedirs(DELETED, exist_ok=True)
                if d.get('moved') and os.path.isdir(q): q = os.path.join(q, 'written_after_deletion_%d' % time.time_ns())
                if not d.get('moved') or os.path.isdir(os.path.dirname(q)): os.rename(p, q)
            if not d.get('moved'): d['moved'] = time.time(); save(D)
        except OSError: done = False
    return done
def restore(i):
    """Name of the restored story, None if there is no such deletion."""
    D = load(); s = next((s for s, d in D.items() if d['id'] == i), None)
    if s and not D[s].get('moved'): D.pop(s); save(D); return s                       # the folder has not moved yet
    if not os.path.isdir(DELETED) or i not in os.listdir(DELETED) or '__' not in i: return None
    s = i.rsplit('__', 1)[0]; p = os.path.join(SERIES, s)
    if os.path.isdir(p) and is_deleted(s): tidy(s)
    if os.path.exists(p): raise FileExistsError(s)
    os.makedirs(SERIES, exist_ok=True); os.rename(os.path.join(DELETED, i), p); D = load()
    if D.pop(s, None): save(D)
    return s

def stop_work(s):
    """Stops the programs that work on this story: those started in its folder or with a path into it, and the command that started them."""
    P = processes(); N = lambda t: os.path.normcase(t or '').replace('\\', '/').replace('//', '/'); root = N(os.path.join(SERIES, s))
    inside = lambda c: (N(c) + '/').startswith(root + '/')
    named = re.compile('(' + re.escape(root) + r'|(?<![\w./-])series/' + re.escape(N(s)) + r')(?![\w.-])')
    safe = set(); k = os.getpid()
    while k in P and k not in safe: safe.add(k); k = P[k]['parent']
    mine = {i for i, p in P.items() if i not in safe and WORKERS.match(p['name']) and not OWN.search(p['command']) and (inside(p['folder']) or named.search(N(p['command'])))}
    for i in list(mine):                                                             # a loop in a shell would start the next render
        k = P[i]['parent']
        while k in P and k not in safe | mine and SHELLS.match(P[k]['name']) and re.search(r'\s(-l?c|/c|-command|-encodedcommand)\b', P[k]['command'], re.I): mine.add(k); k = P[k]['parent']
    for i in sorted(mine, key=lambda i: bool(WORKERS.match(P[i]['name']))):          # shells first
        try: os.kill(i, signal.SIGTERM)
        except OSError: pass
    return [P[i]['name'] for i in mine]
def processes():
    """pid -> name, parent, command and working folder of the programs this user may look into"""
    if sys.platform == 'win32': return windows_processes()
    O = {}; run = lambda *a: subprocess.run(a, capture_output=True, text=True, timeout=10).stdout
    for l in run('ps', '-axww', '-o', 'pid=,ppid=,command=').splitlines():
        m = re.match(r'\s*(\d+)\s+(\d+)\s+(.*)', l)
        if m: O[int(m[1])] = dict(parent=int(m[2]), command=m[3], folder='', name='')
    for l in run('ps', '-axww', '-o', 'pid=,comm=').splitlines():
        m = re.match(r'\s*(\d+)\s+(.*)', l)
        if m and int(m[1]) in O: O[int(m[1])]['name'] = os.path.basename(m[2].strip()).lstrip('-')
    if os.path.isdir('/proc/self'):
        for i, p in O.items():
            try: p['folder'] = os.readlink('/proc/%d/cwd' % i)
            except OSError: pass
    else:
        k = 0
        for l in run('lsof', '-a', '-d', 'cwd', '-Fpn').splitlines():
            if l[:1] == 'p': k = int(l[1:])
            elif l[:1] == 'n' and k in O: O[k]['folder'] = l[1:]
    return O
def windows_processes():
    import ctypes as c
    from ctypes import wintypes as w
    K = c.WinDLL('kernel32', use_last_error=True); NT = c.WinDLL('ntdll'); V = c.c_void_p; S = c.c_size_t
    class Entry(c.Structure): _fields_ = [('size', w.DWORD), ('usage', w.DWORD), ('pid', w.DWORD), ('heap', S), ('module', w.DWORD), ('threads', w.DWORD), ('parent', w.DWORD), ('priority', w.LONG), ('flags', w.DWORD), ('name', w.WCHAR * 260)]
    K.CreateToolhelp32Snapshot.restype = K.OpenProcess.restype = V; K.OpenProcess.argtypes = [w.DWORD, w.BOOL, w.DWORD]; K.CloseHandle.argtypes = [V]
    K.Process32FirstW.argtypes = K.Process32NextW.argtypes = [V, c.POINTER(Entry)]; K.ReadProcessMemory.argtypes = [V, V, V, S, V]; NT.NtQueryInformationProcess.argtypes = [V, c.c_int, V, w.ULONG, V]
    O = {}; h = K.CreateToolhelp32Snapshot(2, 0); e = Entry(size=c.sizeof(Entry)); ok = K.Process32FirstW(h, c.byref(e))
    while ok: O[e.pid] = dict(name=e.name, parent=e.parent, command='', folder=''); ok = K.Process32NextW(h, c.byref(e))
    K.CloseHandle(h)
    if c.sizeof(V) != 8: return O
    for i, p in O.items():
        if not (WORKERS.match(p['name']) or SHELLS.match(p['name'])): continue
        h = K.OpenProcess(0x410, False, i)                                           # query and read memory
        if not h: continue
        try:
            def read(a, n):
                b = c.create_string_buffer(n); return b.raw if a and K.ReadProcessMemory(h, a, b, n, None) else bytes(n)
            number = lambda a: int.from_bytes(read(a, 8), 'little')
            string = lambda a: read(number(a + 8), int.from_bytes(read(a, 2), 'little')).decode('utf-16-le', 'replace')
            b = (S * 6)()
            if NT.NtQueryInformationProcess(h, 0, b, c.sizeof(b), None): continue
            q = number(b[1] + 0x20)                                                  # PEB -> process parameters
            if q: p['folder'] = string(q + 0x38); p['command'] = string(q + 0x70)
        finally: K.CloseHandle(h)
    return O
