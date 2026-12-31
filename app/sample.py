"""The sample story: a finished episode a new user can look at right after installing, without Blender, the voice or YouTube.
It is copied from app/sample into the workspace as an ordinary story, so it opens, plays and gets deleted like any other. The file sample.json in its folder marks it:
its events and steps are read from there, and agents, YouTube and the vote counter leave it alone."""
import json, os, shutil, time
import deletion, paths
NAME = 'sample'; SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sample'); SERIES = os.path.join(paths.WORKSPACE, 'series')
def read(p):
    try:
        with open(p, encoding='utf8') as f: return json.load(f)
    except (OSError, ValueError): return None
def content(s):
    """Events and steps of a sample story, None for every other story."""
    p = os.path.join(SERIES, s, 'sample.json'); return read(p) if s and os.path.isfile(p) else None
def is_sample(s): return bool(s) and os.path.isfile(os.path.join(SERIES, s, 'sample.json'))
def add():
    """Copies the sample into the workspace. The times are set so that the work ended an hour ago."""
    q = os.path.join(SERIES, NAME); deletion.tidy(NAME)
    if os.path.exists(q): raise FileExistsError(q)
    n = time.time(); os.makedirs(SERIES, exist_ok=True); t = os.path.join(paths.WORKSPACE, 'sample_%d.fresh' % time.time_ns())
    def write(name, d):
        with open(os.path.join(t, *name.split('/')), 'w', encoding='utf8') as f: json.dump(d, f, ensure_ascii=False, indent=1)
    try:
        shutil.copytree(SOURCE, t, copy_function=shutil.copyfile); d = read(os.path.join(t, 'sample.json')); E = []; S = {}
        for e in d['events']:
            e = dict(e, t=n - e['ago'], series=NAME, episode='E01'); del e['ago']
            if e.get('file'): e['file'] = os.path.join(q, *e['file'].split('/')).replace('\\', '/')
            E.append(e)
        for a, L in d['steps'].items():
            k = max(e['t'] for e in E if e['agent'] == a) - sum(x['lasts'] for x in L); S[a] = []
            for i, x in enumerate(L): S[a].append(dict({y: x[y] for y in ('kind', 'title', 'text') if y in x}, id='%s%d' % (a, i), path='', t=k, end=k + x['lasts'])); k += x['lasts']
        write('sample.json', dict(events=E, steps=S)); y = read(os.path.join(t, 'episodes', 'E01', 'YOUTUBE.json')); v = read(os.path.join(t, 'episodes', 'E01', 'VOTES.json'))
        write('episodes/E01/YOUTUBE.json', dict(y, published_at=n - 4200, public_since=n - 4200)); write('episodes/E01/VOTES.json', dict(v, t=n - 3600)); os.rename(t, q)
    finally: shutil.rmtree(t, ignore_errors=True)
    return NAME
