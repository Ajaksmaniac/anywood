"""Reads the records of agent work that Claude Code keeps on this computer and turns them into readable steps. Changes nothing."""
import base64, datetime, json, os, re, threading
import paths
TEAM = ('writer', 'editor', 'director', 'artist3d', 'animator', 'sound', 'reviewer', 'thumbnail', 'publisher'); L = threading.Lock(); K = {}; SL = {}
EARLIER = dict(scenarista="writer", urednik="editor", reditelj="director", umetnik3d="artist3d", zvuk="sound", kontrola="reviewer", objava="publisher")      # agent names in records made before the switch to English
def shorten(s, n):
    s = s if isinstance(s, str) else json.dumps(s, ensure_ascii=False); return s if len(s) <= n else s[:n] + '\n[shortened]'
def name(p): return os.path.basename(str(p).replace('\\', '/').rstrip('/'))
def description(c):
    """A readable description of a command when the agent did not write one."""
    fj = lambda t: list(dict.fromkeys(name(x) for x in re.findall(r'[\w./:~\\-]+\.(?:md|py|png|mp4|wav|blend|json|jsonl)\b', t)))
    joined = lambda l: ', '.join(l[:3]) + (' and %d more' % (len(l) - 3) if len(l) > 3 else '')
    if re.search(r'blender(\.exe)?["\']?\s+-b|\$B"?\s+-b', c, re.I): p = [x for x in fj(c) if x.endswith('.py')]; return 'runs', 'Blender' + (': ' + joined(p) if p else '')
    w = re.findall(r'(?:>|tee)\s*["\']?([\w./:~\\-]+\.\w+)["\']?\s*<<', c)
    if w: return 'writes', joined(list(dict.fromkeys(name(x) for x in w)))
    if re.search(r"open\([^)]*['\"]w|write_text|\.replace\(|sed -i", c): p = [x for x in fj(c) if x not in ('report.py', 'javi.py')]; return 'modifies', joined(p) or 'files'
    if re.match(r'\s*(cd [^\n;&]+(&&|;)\s*)?(cat|head|tail|sed -n|less)\b', c): return 'reads', joined(fj(c)) or 'files'
    if re.search(r'\b(grep|rg|find|ls)\b', c): return 'searches', joined(fj(c)) or 'in the project'
    return 'runs', joined([x for x in fj(c) if x not in ('report.py', 'javi.py')]) or 'Quick check'
def step(n, i):
    f = i.get('file_path') or i.get('path') or ''; k = dict(kind='tool', title=n, path=str(f).replace('\\', '/'))
    if n == 'Read': k.update(kind='reads', title=name(f))
    elif n == 'Write': k.update(kind='writes', title=name(f), text=shorten(i.get('content', ''), 6000))
    elif n in ('Edit', 'MultiEdit'):
        e = i.get('edits') or [i]; k.update(kind='modifies', title=name(f), edits=[dict(old=shorten(x.get('old_string', ''), 1500), fresh=shorten(x.get('new_string', ''), 1500)) for x in e[:8]])
    elif n in ('Bash', 'PowerShell'):
        c = i.get('command', ''); m = re.search(r'(?:javi|report)\.py\S*\s+\w+\s+(\w+)\s+["\'](.+?)["\']', c)
        if m and c.count('\n') < 2 and len(c) < 700: k.update(kind='reports', title=m[2])
        else: v, t = description(c); k.update(kind=v, title=i.get('description') or t, text=shorten(c, 4000))
    elif n in ('Grep', 'Glob'): k.update(kind='searches', title=str(i.get('pattern', '')))
    elif n == 'Skill': k.update(kind='skill', title=str(i.get('skill', '')))
    elif n in ('SubagentHandback', 'SendMessage'): k.update(kind='delivers', title='Report to the producer', text=shorten(next((v for v in i.values() if isinstance(v, str) and len(v) > 40), ''), 5000))
    else: k['text'] = shorten(i, 1500)
    return k
def to_time(s):
    try: return datetime.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()
    except (AttributeError, ValueError): return 0
def result_text(c):
    if isinstance(c, str): return c
    return '\n'.join(x.get('text', '') if x.get('type') == 'text' else '' for x in c or [] if isinstance(x, dict))
def told_series(t, task=False):
    """The story named in a task or in a report command, '' if there is none."""
    m = re.search(r'(?:javi|report|render)\.py\b[^\n]*?--seri(?:es|jal)[ =]["\']?([\w.-]+)', t)
    if not m and task: m = re.search(r'\bseries\W{1,6}([\w-][\w.-]*[\w-])\s*[,;.]?\s*(?:episode|epizoda|\n|$)', t, re.I) or re.search(r'(?:series|serijali)[/\\]+([\w-][\w.-]*)', t)
    return m[1] if m else ''
def refresh(p):
    z = K.setdefault(p, dict(pos=0, agent=None, series='', steps=[], po={}, n=0, seen=set())); size = os.path.getsize(p)
    if size < z['pos']: z.update(pos=0, steps=[], po={}, n=0, seen=set())
    if size > z['pos']:
        with open(p, 'rb') as f: f.seek(z['pos']); b = f.read()
        k = b.rfind(b'\n') + 1; z['pos'] += k
        m0 = z['pos'] - k
        for l in b[:k].split(b'\n')[:-1]:
            entry = m0; m0 += len(l) + 1
            try: d = json.loads(l)
            except ValueError: continue
            m = d.get('message'); c = m.get('content') if isinstance(m, dict) else None; t = to_time(d.get('timestamp'))
            if d.get('type') == 'user' and z['agent'] is None:
                s = result_text(c); g = re.search(r'Ti si agent\W+(\w+)', s[:300]); z['agent'] = EARLIER.get(g[1], g[1]) if g and EARLIER.get(g[1], g[1]) in TEAM else ''; z['series'] = told_series(s, True)
            for x in c if isinstance(c, list) else []:
                v = x.get('type'); e = None
                if v == 'tool_use':
                    if x.get('id') in z['seen']: continue
                    s = told_series(str((x.get('input') or {}).get('command') or ''))
                    if s and not z['series']:
                        for q in z['steps']: q['series'] = s
                    z['series'] = s or z['series']
                    z['seen'].add(x.get('id')); e = dict(step(x.get('name', ''), x.get('input') or {}), t=t, end=None); z['po'][x.get('id')] = e
                elif v == 'text' and d.get('type') == 'assistant' and x.get('text', '').strip(): e = dict(kind='says', title=shorten(x['text'].strip().split('\n')[0], 160), text=shorten(x['text'].strip(), 5000), t=t, end=t)
                elif v == 'tool_result' and x.get('tool_use_id') in z['po']:
                    q = z['po'].pop(x['tool_use_id']); q['end'] = t
                    for j, y in enumerate(x['content'] if isinstance(x.get('content'), list) else []):
                        if isinstance(y, dict) and y.get('type') == 'image' and (y.get('source') or {}).get('type') == 'base64':
                            s = '%s-%d-%d' % (os.path.basename(p)[6:14], entry, j); SL[s] = (p, entry, x['tool_use_id'], j); q.setdefault('pictures', []).append(s)
                    q['error'] = bool(x.get('is_error')); r = result_text(x.get('content'))
                    if q['kind'] in ('runs', 'searches', 'tool', 'reads') or q['error']: q['outcome'] = shorten(re.sub(r'<system-reminder>.*?</system-reminder>', '', r, flags=re.S).strip(), 2500)
                if e: z['n'] += 1; e['id'] = os.path.basename(p)[6:14] + str(z['n']); e['series'] = z['series']; z['steps'].append(e)
        z['steps'] = z['steps'][-400:]
    return z
def picture(s):
    """(bytes, type) of a picture the agent looked at, read straight from the record"""
    with L: m = SL.get(s)
    if not m: return None
    p, pos, tid, j = m
    with open(p, 'rb') as f: f.seek(pos); d = json.loads(f.readline())
    for x in d['message']['content']:
        if x.get('type') == 'tool_result' and x.get('tool_use_id') == tid:
            i = x['content'][j]['source']
            if i.get('media_type') in ('image/jpeg', 'image/png', 'image/webp', 'image/gif'): return base64.b64decode(i['data']), i['media_type']
def all_agents(roots):
    """(agent, story) -> newest record: steps and whether it is working right now. Every story has its own agents, and several of them can have the same role at once."""
    O = {}
    with L:
        F = []
        for d in [os.path.join(B, s, 'subagents') for B in map(paths.transcripts, roots) if os.path.isdir(B) for s in os.listdir(B)]:
            if os.path.isdir(d): F += [os.path.join(d, f) for f in os.listdir(d) if f.startswith('agent-') and f.endswith('.jsonl')]
        for p in sorted(F, key=os.path.getmtime)[-80:]:
            try:
                try:
                    with open(p[:-6] + '.meta.json', encoding='utf8') as f: m = json.load(f)
                except (OSError, ValueError): m = {}
                z = refresh(p); k = str(m.get('agentType') or '').split(':')[-1]; a = EARLIER.get(k, k); a = a if a in TEAM else z['agent']
            except OSError: continue
            for s in {z['series'], *(x['series'] for x in z['steps'])} if a else ():
                K1 = [x for x in z['steps'] if x['series'] == s]; O[a, s] = dict(steps=K1, total=z['n'] if len(K1) == len(z['steps']) else len(K1), working=s == z['series'] and not m.get('finished'), mtime=os.path.getmtime(p))
    return O
