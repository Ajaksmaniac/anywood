"""Local app for following the agents. It is reachable only from this computer."""
import hashlib, html, json, mimetypes, os, re, sys, threading, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, unquote, urlparse
import deletion, paths, sample, work, youtube
H = os.path.dirname(os.path.abspath(__file__)); R = paths.WORKSPACE; SERIES = os.path.join(R, 'series'); PORT = int(os.environ.get('PORT', 3070)); DATA = paths.DATA; LOCK = threading.Lock()
TEAM = [('writer', 'Writer', 'Writes the story'), ('editor', 'Editor', 'Looks for contradictions'), ('director', 'Director', 'Plans the shots'), ('artist3d', '3D artist', 'Builds characters and places'),
       ('animator', 'Animator', 'Animates and renders'), ('sound', 'Sound and editing', 'Voice, effects, subtitles'), ('reviewer', 'Quality check', 'Watches like a viewer'), ('thumbnail', 'Thumbnail', 'Makes the cover picture')]
PUBLISHER = ('publisher', 'Publishing and audience', 'Uploads videos and counts votes')
EXT = {'.mp4', '.png', '.jpg', '.md', '.wav'}

def text(p):
    try:
        with open(p, encoding='utf8') as f: return f.read()
    except OSError: return ''
def report_public(p, subject):
    """Publishing or a reply to the audience: recognised by the document, whatever the language. The start of the text covers old Serbian records."""
    return os.path.basename(p or '') in ('YOUTUBE.md', 'REPLIES.md', 'TITLES.md') or subject.lower().startswith(('objav', 'slanje'))
def link(p): return '/file?p=' + quote(os.path.relpath(p, R).replace('\\', '/'))
def series_list():
    D = deletion.load(); return [s for s in sorted(os.listdir(SERIES)) if os.path.isdir(os.path.join(SERIES, s)) and not deletion.is_deleted(s, D)] if os.path.isdir(SERIES) else []
def events(s=None):
    """Without s: everything ever reported. With s: only that series, since the last --fresh."""
    E = rows('events.jsonl')
    if s is None: return E
    x = sample.content(s)
    if x: return x['events']
    E = [e for e in E if e.get('series', '') == s]; i = max([k for k, e in enumerate(E) if e.get('fresh')], default=0); return E[i:]
def allowed(p):
    try:
        q = os.path.realpath(p); k = os.path.realpath(SERIES)
        return q if os.path.commonpath([q, k]) == k and os.path.splitext(q)[1].lower() in EXT and os.path.isfile(q) else None
    except (ValueError, OSError): return None
def fingerprint(p):
    with open(p, 'rb') as f: return hashlib.sha256(f.read()).hexdigest()[:16]
def decisions():
    O = []
    for l in text(os.path.join(DATA, 'decisions.jsonl')).splitlines():
        try: O.append(json.loads(l.strip('\0')))
        except ValueError: pass
    return O
def rows(name):
    O = []
    for l in text(os.path.join(DATA, name)).splitlines():
        try: O.append(json.loads(l.strip('\0')))
        except ValueError: pass
    return O
def messages():
    """Messages from the user to agents: sent -> taken (Claude) -> delivered (agent)"""
    s = {}
    for x in rows('messages_status.jsonl'): s[x['id']] = x
    return [dict(p, status=s.get(p['id'], {}).get('status', 'sent'), reply=s.get(p['id'], {}).get('reply', '')) for p in rows('messages.jsonl')]
def append_row(name, d):
    os.makedirs(DATA, exist_ok=True)
    paths.append_row(os.path.join(DATA, name), d)
def mark(i, status, reply=''): append_row('messages_status.jsonl', dict(id=i, t=time.time(), status=status, reply=reply))
def listening():
    try: return time.time() - os.path.getmtime(os.path.join(DATA, 'listening')) < 15
    except OSError: return False
def settings(): return dict(dict(autonomous=False), **(youtube.read_json(os.path.join(DATA, 'settings.json')) or {}))
def all_requests():
    E = events(); have = set(series_list()) | {''}; return sorted((dict(z, series=s) for s in {e.get('series', '') for e in E} & have for z in requests(events(s))), key=lambda x: x['id'])
def requests(E):
    """What each agent is waiting for from the user: only the last report of every agent counts. Oldest first."""
    z = {e['agent']: e for e in E}; return sorted(filter(None, map(single, z.values())), key=lambda x: x['id'])
def single(e):
    """A question with a document (approval) or only with buttons (yes/no)."""
    if e['status'] != 'waiting' or not (e.get('approval') or e.get('yes')): return None
    q = allowed(e['approval']) if e.get('approval') else None
    if e.get('approval') and not q: return None
    v = None
    if q and os.path.basename(q) in ('YOUTUBE.md', 'PREVIEW.md'):
        d = os.path.dirname(q); v = next((link(os.path.join(d, f)) for f in sorted(os.listdir(d)) if f.endswith('.mp4')), None)
    f = allowed(e['file']) if e.get('file') else None        # what the question is about: sound, picture or video, shown next to the question
    if f and f.lower().endswith('.md'): f = None
    o = [x for x in decisions() if x['request'] == e['t']]; subject = e.get('subject') or ('next step' if q else e['message'][:80])
    return dict(id=e['t'], agent=e['agent'], message=e['message'], subject=subject, yes=e.get('yes') or '', no=e.get('no') or [], is_public=report_public(e.get('approval'), subject), url=link(q) if q else None, display_name=os.path.basename(q) if q else '', fingerprint=fingerprint(q) if q else '', video=v, attachment=link(f) + '&v=%d' % os.path.getmtime(f) if f else None, decision=o[-1] if o else None, listening=listening())
def picture_total(p, duration):
    """How many pictures the render needs: the number the animator wrote to render.total, because pictures may repeat, otherwise one per video frame."""
    t = text(os.path.join(p, 'render.total')).strip(); return int(t) if re.fullmatch('[1-9][0-9]{0,6}', t) else duration * 24
def episode(p):
    fr = max((os.path.join(p, x) for x in ('frames', 'final_frames')), key=lambda x: os.path.getmtime(x) if os.path.isdir(x) else 0); k = sorted(f for f in os.listdir(fr) if f.endswith('.png')) if os.path.isdir(fr) else []
    v = sorted(f for f in os.listdir(p) if f.endswith('.mp4')); d = dict(name=os.path.basename(p), frame_count=len(k), total=picture_total(p, data(os.path.basename(os.path.dirname(os.path.dirname(os.path.abspath(p)))))['duration']))
    x = os.path.join(p, 'render.done'); d['render_done'] = os.path.exists(x) and (len(k) >= d['total'] or os.path.getmtime(x) >= os.path.getmtime(fr) if os.path.isdir(fr) else True)      # pictures changed after render.done: it is rendering again
    if len(k) > 1: x = os.path.join(fr, k[-2]); d['picture'] = link(x); d['recent'] = time.time() - os.path.getmtime(fr) < 90      # the one before last: the last may still be being written
    if v: x = os.path.join(p, v[-1]); d['video'] = link(x) + '&v=%d' % os.path.getmtime(x)
    d['docs'] = [dict(name=f[:-3], url=link(os.path.join(p, f))) for f in ('SHOTS.md', 'REVIEW.md', 'POST.md', 'YOUTUBE.md', 'REPLIES.md') if os.path.exists(os.path.join(p, f))]
    x = os.path.join(p, 'thumbnail.jpg')
    if os.path.exists(x): d['docs'].append(dict(name='THUMBNAIL', url=link(x) + '&v=%d' % os.path.getmtime(x)))
    y = youtube.read_json(os.path.join(p, 'YOUTUBE.json'))
    if y and y.get('id'): d['publication'] = dict({k: y.get(k) for k in ('id', 'title', 'a', 'b', 'visibility', 'published_at', 'linked')}, previous=youtube.previous(p), votes=youtube.read_json(os.path.join(p, 'VOTES.json')))
    return d
def data(s):
    d = youtube.read_json(os.path.join(SERIES, s, 'series.json')) or {}; n = os.path.join(SERIES, s, 'cover.jpg')
    return dict(name=s, display_name=d.get('display_name') or s, description=d.get('description', ''), genre=d.get('genre', ''), adult=d.get('adult') is True, look=d.get('look') if d.get('look') in ('pixel', 'toon', 'clay') else '3d', format=d.get('format') if d.get('format') in ('voting', 'serial', 'single') else 'voting', shape='video' if d.get('shape') == 'video' else 'short', duration=d['duration'] if isinstance(d.get('duration'), int) and d['duration'] > 0 else 30, planned=d.get('episode') or 0, picture=link(n) + '&v=%d' % os.path.getmtime(n) if os.path.exists(n) else None)
def crew():
    """Work of all agents by (agent, story), with the recorded steps of the sample story."""
    W = work.all_agents(paths.projects())
    for s in filter(sample.is_sample, series_list()): W.update({(a, s): dict(steps=L, total=len(L), working=False, mtime=0) for a, L in (sample.content(s) or {}).get('steps', {}).items()})
    return W
def live(w): return bool(w and w['working'] and time.time() - w['mtime'] < 1800)
def rooms(s, E, Q, W, obj):
    """State of all agents in one story, for the small studio on the home screen. Same rule as statusOf() in index.html."""
    z = {e['agent']: e for e in E}; q = {x['agent']: x for x in Q if x['series'] == s}; O = []; alive = {i for i, x in W if x == s and live(W[i, x])}
    for i, n in [('producer', 'Producer')] + [(i, n) for i, n, _ in TEAM + ([PUBLISHER] if obj else [])]:
        e = z.get(i) or {}; st = e.get('status') or ''; age = time.time() - e.get('t', 0)
        if i in q: st = 'done' if q[i]['decision'] else 'waiting'
        elif st != 'waiting':
            if i in alive: st = 'working'
            elif st == 'working' and (not alive and age > 600 if i == 'producer' else age > 900): st = ''
        O.append(dict(id=i, name=n, s=st, message=e.get('message', '')))
    return O
def home():
    W = crew(); Q = all_requests(); O = []; Y = youtube.state()
    for s in series_list():
        E = events(s); ep = os.path.join(SERIES, s, 'episodes'); X = [episode(os.path.join(ep, x)) for x in sorted(os.listdir(ep)) if os.path.isdir(os.path.join(ep, x))] if os.path.isdir(ep) else []
        d = data(s); b = [x for x in X if x.get('publication')]; A = rooms(s, E, Q, W, Y['connected'] or sample.is_sample(s))
        d['picture'] = d['picture'] or next((x['picture'] for x in reversed(X) if x.get('picture')), None)
        d.update(episodes=[dict(name=x['name'], finished=bool(x.get('video')), visibility=(x.get('publication') or {}).get('visibility'), frame_count=x['frame_count'], total=x['total']) for x in X], publication=max(b, key=lambda x: x['publication']['published_at'])['publication'] if b else None,
                 agents=[dict(id=a['id'], name=a['name'], s=a['s']) for a in A], waiting=[dict(name=a['name'], message=a['message']) for a in A if a['s'] == 'waiting'], t=E[-1]['t'] if E else 0, latest=E[-1]['message'] if E else '')
        O.append(d)
    return dict(now=time.time(), home=sorted(O, key=lambda d: (not d['waiting'], -(d['t'] // 3600), d['name'])), requests=Q, settings=settings(), youtube=Y, listening=listening(), messages=[p for p in messages() if p.get('series') == ''][-6:])
def state(chosen):
    E = events(chosen); z = E[-1] if E else {}; A = []; W = crew(); Y = youtube.state(); example = sample.is_sample(chosen)
    for i, n, u in TEAM + ([PUBLISHER] if Y['connected'] or example else []):
        m = [e for e in E if e['agent'] == i]; d = dict(id=i, name=n, role=u); 
        if m:
            d.update(status=m[-1]['status'], message=m[-1]['message'], t=m[-1]['t'])
            k = len(m) - 1
            while k > 0 and m[k - 1]['status'] == 'working' and m[k]['status'] == 'working': k -= 1
            d['since'] = m[k]['t']
        w = W.get((i, chosen))
        if w:
            k = w['steps'][-1] if w['steps'] else None; d['step_count'] = w['total']; d['live'] = live(w)
            if d['live'] and k: d['now'] = dict(kind=k['kind'], title=k['title'], t=k['t'], elapsed=k['end'] is None)
        A.append(d)
    S = []
    for s in [chosen]:
        p = os.path.join(SERIES, s); ep = os.path.join(p, 'episodes')
        if os.path.isdir(p): S.append(dict(name=s, docs=[dict(name=f[:-3], url=link(os.path.join(p, f))) for f in ('STORY.md', 'BIBLE.md', 'LOGIC_CHECK.md', 'STYLE.md', 'STATUS.md') if os.path.exists(os.path.join(p, f))],
            episodes=[episode(os.path.join(ep, x)) for x in sorted(os.listdir(ep)) if os.path.isdir(os.path.join(ep, x))] if os.path.isdir(ep) else []))
    L = []
    for e in E[-150:]:
        e = dict(e); q = allowed(e.pop('file')) if e.get('file') else None
        if q: e['url'] = link(q); e['display_name'] = os.path.basename(q)
        L.append(e)
    pr = [e for e in E if e['agent'] == 'producer']
    K = {}
    for q in all_requests():
        if not q['decision'] and q['series'] != chosen: K[q['series']] = K.get(q['series'], 0) + 1
    return dict(now=time.time(), series=chosen, sample=example, display_name=data(chosen)['display_name'], format=data(chosen)['format'], shape=data(chosen)['shape'], adult=data(chosen)['adult'], look=data(chosen)['look'], others_waiting=sum(K.values()), episode=z.get('episode', ''), producer=pr[-1] if pr else None, requests=requests(E), settings=settings(), sequel=sequel(chosen), agents=A, series_list=S, journal=L, youtube=Y, listening=listening(), messages=[p for p in messages() if p.get('series', chosen) == chosen][-80:])

def sequel(s):
    """The user's rule: after how many votes or hours work on the next episode starts, and how far it has got. Returns None for a single video."""
    f = data(s)
    if f['format'] == 'single' or sample.is_sample(s): return None
    pr = (settings().get('sequel') or {}).get(s) or {}; b = os.path.join(SERIES, s, 'episodes'); gl = f['format'] == 'voting'
    d = dict(votes_needed=pr.get('votes_needed', 0) if gl else 0, hours=pr.get('hours', 0), code='absent'); X = []; highest = 0
    for x in os.listdir(b) if os.path.isdir(b) else []:
        m = re.match(r'E(\d+)', x)
        if not m: continue
        highest = max(highest, int(m[1])); y = youtube.read_json(os.path.join(b, x, 'YOUTUBE.json')) or {}
        if y.get('id'): X.append((int(m[1]), y.get('published_at', 0), x, y))
    if not X: return dict(d, code='absent' if d['votes_needed'] or d['hours'] else 'off')
    n, _, x, y = max(X, key=lambda q: q[:2]); d.update(episode=x, upcoming=n + 1)
    if f['planned'] and n >= f['planned']: return dict(d, code='end')
    if highest > n: return dict(d, code='in_production')
    k = next((r for r in rows('sequel.jsonl') if r['series'] == s and r['episode'] == x and r['id'] == y['id']), None)
    if k: return dict(d, code='started', choice=k['choice'])
    is_off = not d['votes_needed'] and not d['hours']
    if y.get('visibility') != 'public' or not y.get('public_since'): return dict(d, code='off') if is_off else d
    g = youtube.read_json(os.path.join(b, x, 'VOTES.json')) or {}; A, B = (g.get('A', 0), g.get('B', 0)) if gl else (0, 0)
    d.update(id=y['id'], A=A, B=B, have=A + B, hours_passed=(time.time() - y['public_since']) / 3600, choice='' if not gl or A == B else 'A' if A > B else 'B')
    ok = d['votes_needed'] and d['have'] >= d['votes_needed'] or d['hours'] and d['hours_passed'] >= d['hours']
    return dict(d, code='off' if is_off else 'waiting' if not ok else 'tied' if gl and A == B else 'ready')
def delete_story(s):
    """Only after a click and confirmation by the user. Works at any moment: the work on the story is stopped. The whole folder goes to deleted/, so it can be restored. YouTube is not touched."""
    return deletion.delete(s) if s in series_list() else None
def start_sequels():
    """When the condition is met, counts the votes once more and records the start once. Claude picks it up through listen.py."""
    for s in series_list():
        d = sequel(s)
        if not d or d['code'] != 'ready': continue
        if data(s)['format'] == 'voting':
            try:
                with GL: youtube.votes(os.path.join(SERIES, s, 'episodes', d['episode']))
            except youtube.Failure as x: print('Sequel is waiting:', x, flush=True); continue
        with LOCK:
            d = sequel(s)
            if d['code'] != 'ready': continue
            append_row('sequel.jsonl', dict(t=time.time(), series=s, episode=d['episode'], id=d['id'], upcoming=d['upcoming'], choice=d['choice'], A=d['A'], B=d['B'], reason='votes' if d['votes_needed'] and d['have'] >= d['votes_needed'] else 'time'))
            p = f"Option {d['choice']} won ({max(d['A'], d['B'])} : {min(d['A'], d['B'])}). Work on episode {d['upcoming']} is starting." if d['choice'] else f"The set time has passed. Work on episode {d['upcoming']} is starting."
            append_row('events.jsonl', dict(t=time.time(), agent='app', status='done', message=p, series=s, episode=d['episode']))
GL = threading.Lock(); ATTEMPTS = {}; SIGN_IN = dict(language=0)
def link_episodes(p):
    """After a video becomes public or private: the link on the previous episode. If it fails, refresh_votes tries again."""
    s, x = os.path.basename(os.path.dirname(os.path.dirname(p))), os.path.basename(p)
    if youtube.link_previous(p):
        y = youtube.read_json(os.path.join(p, 'YOUTUBE.json')) or {}; m = 'The description of %s now links to %s.' if y.get('linked') else 'The link was removed from the description of %s, because %s is not public.'
        with LOCK: append_row('events.jsonl', dict(t=time.time(), agent='app', status='done', message=m % (y['link_from'], x), series=s, episode=x))
def refresh_votes(old):
    """Votes for episodes published in the last 30 days; returns an error or ''"""
    g = ''
    with GL:
        if not youtube.state()['connected']: return "YouTube isn't connected."
        for s in series_list():
            if sample.is_sample(s): continue
            b = os.path.join(SERIES, s, 'episodes')
            for x in os.listdir(b) if os.path.isdir(b) else []:
                p = os.path.join(b, x); y = youtube.read_json(os.path.join(p, 'YOUTUBE.json')) or {}; z = youtube.read_json(os.path.join(p, 'VOTES.json')) or {}
                if y.get('id') and time.time() - y.get('published_at', 0) < 30 * 86400 and time.time() - max(z.get('t', 0), ATTEMPTS.get(p, 0)) >= old:
                    ATTEMPTS[p] = time.time()
                    for do in (youtube.votes, link_episodes):          # a private video has no votes, but its link may still have to go
                        try: do(p)
                        except youtube.Failure as e: g = g or str(e)
    return g
def watcher():
    while True:
        try: refresh_votes(590)
        except Exception as x: print('Votes:', x, flush=True)
        try: start_sequels()
        except Exception as x: print('Sequel:', x, flush=True)
        time.sleep(60)
def mover():
    while True:
        try:
            with LOCK: deletion.tidy()
        except Exception as x: print('Moving a deleted story:', x, flush=True)
        time.sleep(5)
class Z(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def log_message(self, *a): pass
    def send(self, b, mime, code=200, h={}):
        self.send_response(code); self.send_header('Content-Type', mime); self.send_header('Content-Length', str(len(b))); self.send_header('Cache-Control', 'no-store'); self.send_header('X-Content-Type-Options', 'nosniff')
        for k, v in h.items(): self.send_header(k, v)
        self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.headers.get('Host', '').split(':')[0] not in ('localhost', '127.0.0.1'): return self.send(b'', 'text/plain', 403)
        u = urlparse(self.path)
        try:
            if u.path == '/': return self.send(text(os.path.join(H, 'index.html')).encode(), 'text/html; charset=utf-8')
            if u.path in ('/languages.js', '/city.js', '/themes.js', '/guide.js'): return self.send(text(os.path.join(H, u.path[1:])).encode(), 'text/javascript; charset=utf-8')
            if u.path == '/api/state':
                s = parse_qs(u.query).get('s', [None])[0]
                if s is not None and s not in series_list(): return self.send(b'{}', 'application/json', 404)
                return self.send(json.dumps(home() if s is None else state(s), ensure_ascii=False).encode(), 'application/json; charset=utf-8')
            if u.path == '/youtube/callback':
                try: youtube.finish({k: v[0] for k, v in parse_qs(u.query).items()}); t = 'YouTube is connected. You can close this page and go back to Anywood.'
                except (youtube.Failure, KeyError) as x: t = str(x)
                return self.send(('<!doctype html><meta charset=utf-8><title>Anywood</title><body style="font:20px/1.5 Segoe UI;background:#1b2a33;color:#ece7da;padding:15vh 10vw">' + '<p id=t>' + html.escape(t) + '</p><script src=/languages.js></script><script>const p=document.getElementById("t"),r=TEXTS.find(r=>r[0]===p.textContent);if(r)p.textContent=r[%d]</script>' % SIGN_IN['language']).encode(), 'text/html; charset=utf-8', h={'Referrer-Policy': 'no-referrer'})
            if u.path == '/api/work':
                q = parse_qs(u.query); w = crew().get((q.get('agent', [''])[0], q.get('s', [''])[0])) or dict(steps=[], total=0, working=False)
                return self.send(json.dumps(dict(now=time.time(), steps=w['steps'][-80:], total=w['total'], working=w['working']), ensure_ascii=False).encode(), 'application/json; charset=utf-8')
            if u.path == '/api/picture':
                s = work.picture(parse_qs(u.query).get('id', [''])[0])
                return self.send(s[0], s[1]) if s else self.send(b'', 'text/plain', 404)
            if u.path == '/file':
                q = allowed(os.path.join(R, parse_qs(u.query).get('p', [''])[0]))
                if q: return self.file(q)
            self.send('Not found'.encode(), 'text/plain; charset=utf-8', 404)
        except (ConnectionError, BrokenPipeError): self.close_connection = True
    def do_POST(self):
        h = self.headers; host = h.get('Host', ''); n = int(h.get('Content-Length') or 0); J = 'application/json; charset=utf-8'
        def answer(k, p): self.send(json.dumps(dict(message=p), ensure_ascii=False).encode(), J, k)
        if n > 40000: self.close_connection = True; return answer(413, 'The comment is too long.')
        body = self.rfile.read(n)
        if host.split(':')[0] not in ('localhost', '127.0.0.1') or h.get('Origin') != 'http://' + host or not h.get('Content-Type', '').startswith('application/json') or self.path not in ('/api/decision', '/api/youtube', '/api/message', '/api/settings', '/api/sample', '/api/delete_story', '/api/restore_story'): return answer(403, 'Not allowed.')
        if self.path == '/api/message':
            try: d = json.loads(body); a = d['agent']; t = str(d['text']).strip()
            except (ValueError, KeyError, TypeError): return answer(400, 'Invalid request.')
            ser = d.get('series', '')
            if ser != '' and ser not in series_list(): return answer(400, "That story doesn't exist.")
            if sample.is_sample(ser): return answer(400, 'This is a sample. Agents do not work on it.')
            if a not in ['producer', PUBLISHER[0]] + [x[0] for x in TEAM] or not t or len(t) > 4000: return answer(400, 'The message must have 1–4000 characters.')
            with LOCK: append_row('messages.jsonl', dict(id=os.urandom(4).hex(), t=time.time(), agent=a, text=t, series=ser))
            return answer(200, 'Sent.')
        if self.path == '/api/sample':
            try:
                with LOCK: k = sample.add()
            except FileExistsError: return answer(409, 'The sample story is already here.')
            except OSError as x: print('Sample story:', x, flush=True); return answer(500, 'The sample story could not be added.')
            return self.send(json.dumps(dict(message='', id=k)).encode(), J)
        if self.path in ('/api/delete_story', '/api/restore_story'):
            b = self.path == '/api/delete_story'
            try: k = json.loads(body)['series' if b else 'id']
            except (ValueError, KeyError, TypeError): k = None
            if not isinstance(k, str): return answer(400, 'Invalid request.')
            try:
                with LOCK:
                    r = delete_story(k) if b else deletion.restore(k)
                    if r: append_row('events.jsonl', dict(t=time.time(), agent='user', status='done', message='The story was deleted.' if b else 'The story was restored.', series=k if b else r, episode='', kind='deletion'))
            except FileExistsError: return answer(409, 'A story with the same name already exists.')
            except OSError: return answer(409, 'This story’s files are in use right now. Wait a moment and try again.')
            if not r: return answer(404, 'That story no longer exists.')
            return self.send(json.dumps(dict(message='', id=r)).encode(), J)
        if self.path == '/api/youtube': return self.youtube_action(body, answer)
        if self.path == '/api/settings':
            try: d = json.loads(body); v = d.get('autonomous')
            except (ValueError, AttributeError): d = {}; v = None
            if isinstance(d.get('sequel'), dict):
                q = d['sequel']; s, g, h2 = q.get('series'), q.get('votes_needed'), q.get('hours')
                if s not in series_list() or data(s)['format'] == 'single' or sample.is_sample(s): return answer(400, "That story doesn't exist.")
                if type(g) is not int or type(h2) is not int or not 0 <= g <= 100000 or not 0 <= h2 <= 720: return answer(400, 'Enter 1 to 100000 votes and at most 30 days.')
                with LOCK: p = settings(); p['sequel'] = dict(p.get('sequel') or {}, **{s: dict(votes_needed=g, hours=h2, t=time.time())}); youtube.write_json(os.path.join(DATA, 'settings.json'), p)
                return answer(200, 'Saved.')
            if not isinstance(v, bool): return answer(400, 'Invalid request.')
            with LOCK: youtube.write_json(os.path.join(DATA, 'settings.json'), dict(settings(), autonomous=v, t=time.time()))
            return answer(200, 'Saved.')
        try: d = json.loads(body); od = d['decision']; note = str(d.get('comment') or '').strip()[:8000]
        except (ValueError, KeyError, TypeError): return answer(400, 'Invalid request.')
        if od not in ('approved', 'changes') or (od == 'changes' and not note): return answer(400, 'Write what should be changed.')
        with LOCK:
            z = next((x for x in all_requests() if x['id'] == d.get('id')), None)
            if not z: return answer(409, 'This request is no longer active.')
            if z['decision']: return answer(409, 'The decision has already been sent.')
            if z['fingerprint'] != d.get('fingerprint'): return answer(409, 'The story has changed in the meantime. Close it and open it again.')
            append_row('decisions.jsonl', dict(t=time.time(), request=z['id'], decision=od, comment=note, subject=z['subject'], fingerprint=z['fingerprint']))
        answer(200, 'Sent.')
    def youtube_action(self, body, answer):
        try:
            d = json.loads(body); r = d['action']
            if r == 'client': youtube.save_client(str(d['file_text'])); return answer(200, 'The file is fine. Now click “Sign in”.')
            if r == 'signin': n = d.get('language'); SIGN_IN['language'] = n if type(n) is int and 0 <= n <= 5 else 0; webbrowser.open(youtube.begin(PORT)); return answer(200, 'The sign-in page is open in your browser.')
            if r == 'signout': return answer(200, 'Disconnected.' if youtube.sign_out() else "The sign-in was removed here, but Google didn't confirm it. Remove access at myaccount.google.com/permissions too.")
            if r == 'visibility':
                p = os.path.realpath(os.path.join(SERIES, str(d['series']), 'episodes', str(d['episode']))); wanted = d['wanted']
                if sample.is_sample(str(d['series'])): return answer(400, 'This is a sample. Agents do not work on it.')
                if os.path.dirname(os.path.dirname(os.path.dirname(p))) != os.path.realpath(SERIES) or (youtube.read_json(os.path.join(p, 'YOUTUBE.json')) or {}).get('id') != d['id']: return answer(409, 'The video has changed in the meantime. Refresh the page.')
                with GL: youtube.visibility(p, wanted)
                ATTEMPTS.pop(p, None); t = ('The video is now public.' + (' Voting can start.' if youtube.story_format(p) == 'voting' else '')) if wanted == 'public' else 'The video is private again.'
                with LOCK: append_row('events.jsonl', dict(t=time.time(), agent='user', status='done', message=t, series=d['series'], episode=d['episode']))
                try:
                    with GL: link_episodes(p)
                except youtube.Failure as x: print('Link on the previous episode:', x, flush=True); t += ' The link on the previous episode could not be changed yet.'
                return answer(200, t)
            if r == 'refresh': return answer(200, refresh_votes(0) or 'Votes refreshed.')
            answer(400, 'Unknown action.')
        except youtube.Failure as x: answer(400, str(x))
        except (ValueError, KeyError, TypeError): answer(400, 'Invalid request.')
    def file(self, q):
        n = os.path.getsize(q); mime = 'text/plain; charset=utf-8' if q.endswith('.md') else mimetypes.guess_type(q)[0] or 'application/octet-stream'; m = re.match(r'bytes=(\d*)-(\d*)$', self.headers.get('Range', '')); a, b, code = 0, n - 1, 200
        if m and (m[1] or m[2]):
            if m[1]: a = int(m[1]); b = min(int(m[2]), n - 1) if m[2] else n - 1
            else: a = max(0, n - int(m[2]))
            if a >= n or a > b: return self.send(b'', 'text/plain', 416, {'Content-Range': f'bytes */{n}'})
            code = 206
        self.send_response(code); self.send_header('Content-Type', mime); self.send_header('Content-Length', str(b - a + 1)); self.send_header('Accept-Ranges', 'bytes'); self.send_header('Cache-Control', 'no-store')
        if code == 206: self.send_header('Content-Range', f'bytes {a}-{b}/{n}')
        self.end_headers()
        with open(q, 'rb') as f:
            f.seek(a); left = b - a + 1
            while left > 0:
                d = f.read(min(1 << 18, left))
                if not d: break
                self.wfile.write(d); left -= len(d)
if __name__ == '__main__':
    url = f'http://localhost:{PORT}'
    class Srv(ThreadingHTTPServer): allow_reuse_address = False; daemon_threads = True
    try: s = Srv(('127.0.0.1', PORT), Z)
    except OSError: print('The app is already running:', url); '--open' in sys.argv and webbrowser.open(url); sys.exit()
    paths.save(program=paths.PROGRAM)
    if os.path.isdir(SERIES) and not os.listdir(SERIES) and not rows('events.jsonl') and not settings().get('sample_shown'):             # a new user gets the sample story once
        try: sample.add(); youtube.write_json(os.path.join(DATA, 'settings.json'), dict(settings(), sample_shown=True))
        except OSError as x: print('Sample story:', x, flush=True)
    print('The app is running at', url, '- close this window to stop it.', flush=True)
    if '--open' in sys.argv: webbrowser.open(url)
    threading.Thread(target=watcher, daemon=True).start(); threading.Thread(target=mover, daemon=True).start()
    try: s.serve_forever()
    except KeyboardInterrupt: pass
