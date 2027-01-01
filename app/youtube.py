"""Connection to YouTube (optional). No extra libraries. The sign-in is stored outside the project, in the user folder.

  python youtube.py state
  python youtube.py prepare <episode_folder> --title "..." --description description.txt [--a "Open the door" --b "Hide"] [--visibility public|unlisted|private] [--synthetic yes|no]
  python youtube.py publish <episode_folder>            # only after YOUTUBE.md is approved in the app
  python youtube.py titles <series_folder> --title "..."   # one shared title for all published episodes, makes TITLES.md
  python youtube.py apply-titles <series_folder>   # only after TITLES.md is approved in the app
  python youtube.py set-thumbnail <episode_folder>   # new picture for a video that is already on YouTube, only after the user approved thumbnail.jpg in the app
  python youtube.py votes <episode_folder>
  python youtube.py replies <episode_folder> replies.json   # [{"id": "...", "reply": "..."}], makes REPLIES.md
  python youtube.py send-replies <episode_folder>  # only after REPLIES.md is approved in the app
"""
import base64, hashlib, json, os, re, secrets, sys, threading, time, urllib.error, urllib.parse, urllib.request
import paths
H = os.path.dirname(os.path.abspath(__file__)); DATA = paths.DATA
CONFIG = os.environ.get('ANYWOOD_YT_FOLDER') or os.path.join(os.path.expanduser('~'), '.anywood', 'youtube')
TEST_URL = os.environ.get('ANYWOOD_YT_TEST', '')
if TEST_URL and not re.fullmatch(r'http://127\.0\.0\.1:\d+', TEST_URL): sys.exit('Tests are allowed only on 127.0.0.1')
API = TEST_URL or 'https://www.googleapis.com'; TOK = (TEST_URL or 'https://oauth2.googleapis.com') + '/token'; REVOKE = (TEST_URL or 'https://oauth2.googleapis.com') + '/revoke'
SCOPES = ['https://www.googleapis.com/auth/youtube.force-ssl', 'https://www.googleapis.com/auth/youtube.readonly']; L = threading.RLock(); PENDING = {}
class Failure(Exception): pass
def read_json(p, z=None):
    try:
        with open(p, encoding='utf8') as f: return json.load(f)
    except (OSError, ValueError): return z
write_json = paths.write_json
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()[:16]
fkl = lambda: os.path.join(CONFIG, 'client.json'); ftk = lambda: os.path.join(CONFIG, 'signin.json')
def state():
    k, t = read_json(fkl()), read_json(ftk()); return dict(client=bool(k), connected=bool(t and t.get('channel_id') and not t.get('expired')), expired=bool(t and t.get('expired')), channel=(t or {}).get('channel', ''))
def save_client(s):
    try: k = json.loads(s)['installed']; a, b = k['client_id'], k['client_secret']
    except (ValueError, KeyError, TypeError): raise Failure("This isn't a “Desktop app” file. Create a client of that type and download its JSON.")
    if not re.fullmatch(r'[\w-]+\.apps\.googleusercontent\.com', str(a)) or not isinstance(b, str): raise Failure("The file isn't a valid Google client.")
    write_json(fkl(), dict(client_id=a, client_secret=b))
def http_request(url, body=None, h=None, method=None, t=60):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=body, headers=h or {}, method=method), timeout=t) as r: return r.status, r.headers, r.read()
    except urllib.error.HTTPError as x: return x.code, x.headers, x.read()
    except (urllib.error.URLError, OSError) as x: raise Failure('YouTube is not available: %s' % getattr(x, 'reason', x))
def token_post(**d):
    k = read_json(fkl()) or {}; s, _, b = http_request(TOK, urllib.parse.urlencode(dict(d, **k)).encode())
    try: r = json.loads(b)
    except ValueError: r = {}
    return s, r
def begin(port):
    k = read_json(fkl())
    if not k: raise Failure('First choose the file with the Google client.')
    v, s = secrets.token_urlsafe(64), secrets.token_urlsafe(24); PENDING.clear(); PENDING[s] = (v, time.time(), f'http://127.0.0.1:{port}/youtube/callback')
    c = base64.urlsafe_b64encode(hashlib.sha256(v.encode()).digest()).rstrip(b'=').decode()
    return 'https://accounts.google.com/o/oauth2/v2/auth?' + urllib.parse.urlencode(dict(client_id=k['client_id'], redirect_uri=PENDING[s][2], response_type='code', scope=' '.join(SCOPES), state=s, code_challenge=c, code_challenge_method='S256', access_type='offline', prompt='consent select_account'))
def diagnosis(tok, grants):
    """Writes only what YouTube answered, without keys."""
    O = {}
    for n, u in dict(channel='channels?part=snippet&mine=true', playlists='playlists?part=id&mine=true', subscriptions='subscriptions?part=id&mine=true', is_public='videos?part=id&chart=mostPopular&maxResults=1').items():
        try:
            s, _, b = http_request(API + '/youtube/v3/' + u, h={'Authorization': 'Bearer ' + tok}); d = json.loads(b); e = d.get('error') or {}
            O[n] = dict(code=s, message=e.get('message'), reason=[x.get('reason') for x in e.get('errors', [])], item_count=len(d.get('items', [])))
        except (Failure, ValueError) as x: O[n] = str(x)
    write_json(os.path.join(CONFIG, 'diagnosis.json'), dict(t=time.strftime('%H:%M:%S'), grants=[x.split('/')[-1] for x in grants.split()], replies=O))
def finish(q):
    m = PENDING.pop(q.get('state', ''), None)
    if not m or time.time() - m[1] > 900: raise Failure('The sign-in has expired. Start it again from the app.')
    if q.get('error') or not q.get('code'): raise Failure('Access was not granted.')
    s, r = token_post(code=q['code'], code_verifier=m[0], redirect_uri=m[2], grant_type='authorization_code')
    if s != 200 or not r.get('refresh_token'): raise Failure('Google did not confirm the sign-in: %s' % r.get('error', s))
    if not set(SCOPES) <= set(r.get('scope', '').split()): raise Failure('Both YouTube permissions are needed. Start again and tick both.')
    t = dict(refresh_token=r['refresh_token'], access_token=r['access_token'], expires=time.time() + r.get('expires_in', 3600) - 90)
    with L:
        write_json(ftk(), t)
        try: k = api('GET', '/youtube/v3/channels', dict(part='snippet', mine='true')).get('items') or []
        except Failure: diagnosis(t['access_token'], r.get('scope', '')); os.remove(ftk()); raise
        if not k: diagnosis(t['access_token'], r.get('scope', '')); os.remove(ftk()); raise Failure('This account has no YouTube channel.')
        t.update(channel=k[0]['snippet']['title'], channel_id=k[0]['id']); write_json(ftk(), t)
def sign_out():
    with L:
        t = read_json(ftk())
        if t:
            os.remove(ftk())
            try: return http_request(REVOKE, urllib.parse.urlencode(dict(token=t['refresh_token'])).encode(), t=15)[0] == 200
            except Failure: return False
        return True
def access():
    with L:
        t = read_json(ftk())
        if not t: raise Failure("YouTube isn't connected.")
        if t.get('expires', 0) > time.time(): return t['access_token']
        s, r = token_post(refresh_token=t['refresh_token'], grant_type='refresh_token')
        if s != 200:
            if r.get('error') == 'invalid_grant': t['expired'] = True; write_json(ftk(), t); raise Failure('Your sign-in has expired. Connect YouTube again in the app.')
            raise Failure("Google won't renew the sign-in: %s" % r.get('error', s))
        t.update(access_token=r['access_token'], expires=time.time() + r.get('expires_in', 3600) - 90); write_json(ftk(), t); return t['access_token']
def api(method, route, q, body=None):
    h = {'Authorization': 'Bearer ' + access()}; b = None
    if body is not None: b = json.dumps(body).encode(); h['Content-Type'] = 'application/json'
    s, _, r = http_request(API + route + '?' + urllib.parse.urlencode(q), b, h, method)
    try: d = json.loads(r) if r else {}
    except ValueError: d = {}
    if any(x.get('reason') == 'youtubeSignupRequired' for x in (d.get('error') or {}).get('errors', [])): raise Failure('The item you chose has no YouTube channel. If you have several channels, sign in again and choose another item: the names on the Google screen don’t have to match the channel names.')
    if s >= 300: raise Failure('YouTube: %s' % ((d.get('error') or {}).get('message') or s))
    return d
# ---- approval
def approved(docs):
    """The user approved exactly this version of the document in the app. The document also decides the action: YOUTUBE.md uploads the video, REPLIES.md sends the replies, TITLES.md changes the titles."""
    o = sha(docs)
    try:
        with open(os.path.join(DATA, 'decisions.jsonl'), encoding='utf8') as f: O = [json.loads(l) for l in f if l.strip()]
    except OSError: O = []
    m = [x for x in O if x.get('fingerprint') == o]
    if not m or m[-1]['decision'] != 'approved': raise Failure('The user has not approved this version: %s' % os.path.basename(docs))
def video_file(ep):
    v = sorted(f for f in os.listdir(ep) if f.lower().endswith('.mp4'))
    if len(v) != 1: raise Failure('The episode folder must contain exactly one mp4, and it has %d.' % len(v))
    return os.path.join(ep, v[0])
def story_format(ep): return (read_json(os.path.join(ep, '..', '..', 'series.json')) or {}).get('format') or 'voting'
def part_title(ep, title):
    """All episodes of a series share one title, with the number of the episode at the end. A single video keeps its title."""
    n = re.match(r'E(\d+)', os.path.basename(ep)); title = re.sub(r'\s*[|:,–-]?\s*\(?part\s+\d+\)?\s*$', '', title.strip(), flags=re.I)
    return '%s | Part %d' % (title, int(n[1])) if n and story_format(ep) != 'single' else title
def is_adult(ep): return (read_json(os.path.join(ep, '..', '..', 'series.json')) or {}).get('adult') is True
def thumbnail(ep):
    """Path of the cover picture for YouTube, or ''. Only horizontal videos: a Short has no custom thumbnail."""
    p = os.path.join(ep, 'thumbnail.jpg')
    if not os.path.exists(p) or (read_json(os.path.join(ep, '..', '..', 'series.json')) or {}).get('shape') != 'video': return ''
    with open(p, 'rb') as f: ok = f.read(3) == b'\xff\xd8\xff'
    if not ok or os.path.getsize(p) > 2 << 20: raise Failure('thumbnail.jpg must be a JPEG of at most 2 MB.')
    return p
def previous(ep):
    """Name of the closest earlier episode that is on YouTube, or '' (also for a single video). Its description gets the link to this one."""
    n = re.match(r'E(\d+)', os.path.basename(ep)); b = os.path.dirname(ep); X = []
    if not n or story_format(ep) == 'single' or not os.path.isdir(b): return ''
    for x in os.listdir(b):
        m = re.match(r'E(\d+)', x)
        if m and int(m[1]) < int(n[1]) and (read_json(os.path.join(b, x, 'YOUTUBE.json')) or {}).get('id'): X.append((int(m[1]), x))
    return max(X)[1] if X else ''
NEXT = 'Next episode: https://youtu.be/'
def link_previous(ep):
    """Keeps the first line of the previous episode's description in step: the link is there while this video is public. True if YouTube was changed.
    Runs only when the user agreed: in the approved YOUTUBE.md, or with their click on "Make public". Everything else in the description stays."""
    p = os.path.join(ep, 'YOUTUBE.json'); o = read_json(p) or {}; public = o.get('visibility') == 'public'; name = o.get('link_from'); done = o.get('linked')
    if not o.get('id') or not name or bool(done) == public: return False
    i = done or (read_json(os.path.join(os.path.dirname(ep), name, 'YOUTUBE.json')) or {}).get('id')
    if not i: raise Failure('The previous episode is not on YouTube.')
    v = api('GET', '/youtube/v3/videos', dict(part='snippet', id=i)).get('items') or []; changed = False
    if v:
        s = v[0]['snippet']; old = s.get('description', '')
        if s.get('channelId') != (read_json(ftk()) or {}).get('channel_id'): raise Failure('The video is on another channel.')
        new = re.sub(r'(?m)^' + re.escape(NEXT) + r'[\w-]+[ \t]*\n*', '', old) if public or NEXT + o['id'] in old else old
        if public: new = (NEXT + o['id'] + '\n\n' + new).strip()
        if len(new.encode()) > 5000: raise Failure('The description of the previous episode is too long for the link.')
        if new != old:
            t = {k: s[k] for k in ('title', 'categoryId', 'tags', 'defaultLanguage', 'defaultAudioLanguage') if k in s}      # whatever is not sent, YouTube deletes
            api('PUT', '/youtube/v3/videos', dict(part='snippet'), dict(id=i, snippet=dict(t, description=new))); changed = True
    elif public: raise Failure('The previous episode is no longer on the channel.')
    if public: o['linked'] = i
    else: o.pop('linked', None)
    write_json(p, o); return changed
def prepare(ep, title, description, a, b, privacy, synthetic):
    title, description, a, b = title.strip(), description.strip(), a.strip(), b.strip(); f = video_file(ep); shared = ''
    if story_format(ep) != 'single':
        k = (read_json(os.path.join(ep, '..', '..', 'series.json')) or {}).get('video_title') or ''
        if k and title and part_title(ep, title) != part_title(ep, k): raise Failure('This series already has a shared title: "%s". Leave out --title, or change it for all episodes with the command titles.' % k)
        title = part_title(ep, k or title) if k or title else ''; shared = re.sub(r' \| Part \d+$', '', title)
    if story_format(ep) == 'voting' and not (a and b): raise Failure('This series has voting: give --a and --b.')
    if story_format(ep) != 'voting' and (a or b): raise Failure('This story has no voting: leave out --a and --b.')
    if not title or len(title) > 100 or re.search('[<>\n]', title): raise Failure('The title must have 1–100 characters, without < and >.')
    if len(description.encode()) > 5000 or re.search('[<>]', description): raise Failure('The description is too long or contains < or >.')
    if read_json(os.path.join(ep, 'YOUTUBE.json')): raise Failure('This episode has already been sent to YouTube.')
    if is_adult(ep) and privacy != 'private': raise Failure('An 18+ video is always uploaded as private first.')
    t = thumbnail(ep)
    write_json(os.path.join(ep, 'youtube_data.json'), d := dict(title=title, description=description, a=a, b=b, visibility=privacy, synthetic=synthetic, video_file=os.path.basename(f), fingerprint=sha(f), link_from=previous(ep), thumbnail=sha(t) if t else '', video_title=shared))
    V = dict(public='public, everyone sees it right away', unlisted='only people with the link', private='private, only you see it')
    # index.html translates these labels for the user (documentText); keep both in step
    with open(os.path.join(ep, 'YOUTUBE.md'), 'w', encoding='utf8') as g: g.write(f'''# Publishing on YouTube

Channel: **{state()['channel'] or 'not connected yet'}**

- **Who can see the video:** {V[privacy]}
- **Label “altered or synthetic content”:** {'yes' if synthetic == 'yes' else 'no'}
- **Made for kids:** no
- **Age limit:** {'18+, you turn it on in YouTube Studio before the video goes public' if is_adult(ep) else 'none'}
- **Thumbnail:** {'`thumbnail.jpg`' if t else 'none'}
- **Voting:** {f'A = {a}, B = {b}' if a else 'none'}
- **File:** `{d['video_file']}`
- **When it is public, link to it in the description of:** {d['link_from'] or 'none'}

## Title

{title}

## Description

{description}

Data fingerprint: `{sha(os.path.join(ep, 'youtube_data.json'))}`
''')
def publish(ep):
    m, p, o = (os.path.join(ep, x) for x in ('YOUTUBE.md', 'youtube_data.json', 'YOUTUBE.json'))
    if not os.path.exists(m): raise Failure('Run prepare first.')
    approved(m); d = read_json(p); f = video_file(ep)
    with open(m, encoding='utf8') as g:
        if '`%s`' % sha(p) not in g.read(): raise Failure('The publishing data was changed after it was prepared.')
    if sha(f) != d['fingerprint']: raise Failure('The video was changed after the approval.')
    cover = os.path.join(ep, 'thumbnail.jpg') if d.get('thumbnail') else ''
    if cover and (not os.path.exists(cover) or sha(cover) != d['thumbnail']): raise Failure('The thumbnail was changed after the approval.')
    with open(m, encoding='utf8') as g:
        if 'Channel: **%s**' % state()['channel'] not in g.read(): raise Failure('Another channel was approved. Prepare again.')
    if os.path.exists(o): raise Failure('The episode has already been sent, or the upload was interrupted. Check YouTube Studio.')
    n = os.path.getsize(f); body = dict(snippet=dict(title=d['title'], description=d['description'], categoryId='1', defaultLanguage='en', defaultAudioLanguage='en'), status=dict(privacyStatus=d['visibility'], selfDeclaredMadeForKids=False, containsSyntheticMedia=d['synthetic'] == 'yes'))
    s, h, r = http_request(API + '/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status', json.dumps(body).encode(), {'Authorization': 'Bearer ' + access(), 'Content-Type': 'application/json; charset=UTF-8', 'X-Upload-Content-Length': str(n), 'X-Upload-Content-Type': 'video/mp4'}, 'POST')
    if s != 200 or not h.get('Location'): raise Failure('YouTube did not accept the upload (%d): %s' % (s, r[:300].decode('utf8', 'replace')))
    u = h['Location']; write_json(o, dict(status='sending', started_at=time.time())); pos = 0; tries = 0   # a trace before the upload, so it is never sent twice
    with open(f, 'rb') as g:
        while True:
            g.seek(pos); b = g.read(8 << 20)
            try: s, h, r = http_request(u, b, {'Content-Type': 'video/mp4', 'Content-Range': f'bytes {pos}-{pos + len(b) - 1}/{n}'}, 'PUT', 600)
            except Failure: s = 599
            if s in (200, 201): break
            if s != 308:
                tries += 1
                if s < 500 or tries > 5: raise Failure('The upload was interrupted (%d). Check YouTube Studio before trying again.' % s)
                time.sleep(min(2 ** tries, 20) if not TEST_URL else .1)
                try: s, h, r = http_request(u, b'', {'Content-Range': f'bytes */{n}'}, 'PUT')
                except Failure: continue
                if s in (200, 201): break
                if s != 308: continue
            x = re.match(r'bytes=0-(\d+)', h.get('Range') or ''); pos = int(x[1]) + 1 if x else 0
    v = json.loads(r); z = dict(status='sent', id=v['id'], url='https://youtu.be/' + v['id'], title=d['title'], a=d['a'], b=d['b'], visibility=(v.get('status') or {}).get('privacyStatus', d['visibility']), published_at=time.time(), link_from=d.get('link_from', '')); write_json(o, z)
    if d.get('video_title'): share_title(os.path.join(ep, '..', '..'), d['video_title'])
    if cover:      # the video is already up, so a refused picture must not look like a failed upload
        try: bad = send_cover(v['id'], cover)
        except Failure: bad = True
        z['thumbnail'] = 'refused' if bad else 'set'; write_json(o, z)
    return z
def send_cover(i, cover):
    """Returns '' when YouTube took the picture, otherwise its reason."""
    with open(cover, 'rb') as g: b = g.read()
    s, _, r = http_request(API + '/upload/youtube/v3/thumbnails/set?uploadType=media&videoId=' + urllib.parse.quote(i), b, {'Authorization': 'Bearer ' + access(), 'Content-Type': 'image/jpeg'}, 'POST', 120)
    if s == 200: return ''
    try: return (json.loads(r).get('error') or {}).get('message') or str(s)
    except (ValueError, AttributeError): return str(s)
def picture_approved(p):
    """The last question about exactly this picture was answered with yes, and the file has not changed since."""
    def rows(n):
        try:
            with open(os.path.join(DATA, n), encoding='utf8') as f:
                for l in f:
                    try: yield json.loads(l)
                    except ValueError: pass
        except OSError: return
    same = lambda a: os.path.normcase(os.path.abspath(a or '.')) == os.path.normcase(os.path.abspath(p))
    q = [e['t'] for e in rows('events.jsonl') if e.get('agent') == 'thumbnail' and e.get('status') == 'waiting' and same(e.get('file'))]
    o = [d for d in rows('decisions.jsonl') if q and d.get('request') == q[-1]]
    if not o or o[-1].get('decision') != 'approved' or os.path.getmtime(p) > q[-1]: raise Failure('The user has not approved this version: %s' % os.path.basename(p))
def set_thumbnail(ep):
    o = os.path.join(ep, 'YOUTUBE.json'); z = read_json(o) or {}; p = thumbnail(ep)
    if not z.get('id'): raise Failure("The video isn't on YouTube.")
    if not p: raise Failure('There is no thumbnail.jpg, or the video is a Short, which has no custom thumbnail.')
    picture_approved(p); v = api('GET', '/youtube/v3/videos', dict(part='snippet', id=z['id'])).get('items') or []
    if not v: raise Failure('The video is no longer on the channel.')
    if v[0]['snippet'].get('channelId') != (read_json(ftk()) or {}).get('channel_id'): raise Failure('The video is on another channel.')
    bad = send_cover(z['id'], p); write_json(o, dict(z, thumbnail='refused' if bad else 'set'))
    if bad: raise Failure('YouTube did not take the picture: %s' % bad)
def visibility(ep, wanted):
    """Called only by the app, when the user clicks and confirms. Agents have no command for it on purpose."""
    p = os.path.join(ep, 'YOUTUBE.json'); o = read_json(p) or {}; d = read_json(os.path.join(ep, 'youtube_data.json')) or {}
    if wanted not in ('public', 'private') or not o.get('id'): raise Failure("The video isn't on YouTube.")
    v = api('GET', '/youtube/v3/videos', dict(part='status,snippet,contentDetails', id=o['id'])).get('items') or []
    if not v: raise Failure('The video is no longer on the channel.')
    if v[0]['snippet'].get('channelId') != (read_json(ftk()) or {}).get('channel_id'): raise Failure('The video is on another channel.')
    # YouTube lets only its own Studio set the age limit, so here it is checked
    if wanted == 'public' and is_adult(ep) and ((v[0].get('contentDetails') or {}).get('contentRating') or {}).get('ytRating') != 'ytAgeRestricted': raise Failure('This story is 18+, and the video has no age limit yet. Turn it on in YouTube Studio, then make the video public here.')
    s = v[0]['status']; t = {k: s[k] for k in ('embeddable', 'license', 'publicStatsViewable') if k in s}      # whatever is not sent, YouTube resets to its default
    t.update(privacyStatus=wanted, selfDeclaredMadeForKids=bool(s.get('selfDeclaredMadeForKids')), containsSyntheticMedia=d.get('synthetic', 'yes') == 'yes')
    r = api('PUT', '/youtube/v3/videos', dict(part='status'), dict(id=o['id'], status=t)).get('status', {})
    if r.get('privacyStatus') == 'public': o['public_since'] = time.time()        # voting time counts from this moment
    if wanted == 'public' and not o.get('linked'): o['link_from'] = previous(ep)        # the confirmation in the app names that episode
    o['visibility'] = r.get('privacyStatus', ''); write_json(p, o)
    if r.get('privacyStatus') != wanted: raise Failure("YouTube didn't change the visibility. Check YouTube Studio.")
    return r
# ---- votes
def vote(t, a, b):
    """'A', 'B' or None when unsure. Counts only clear votes."""
    if not a or not b: return None                    # a story without voting
    s = re.sub(r'\s+', ' ', t.replace('’', "'")).strip()
    if len(s) > 300 or re.search(r"\b(not|don't|dont|never|neither|nor|either)\b|(?<!\w)a\s*(or|and|vs\.?|/|&)\s*b(?!\w)|(?<!\w)b\s*(or|and|vs\.?|/|&)\s*a(?!\w)", s, re.I): return None
    n = set()
    for x in re.finditer(r'(?<![\w\'])([ABab])(?![\w\'])', s):
        c = x[1]; pre, post = s[:x.start()], s[x.end():]; alone = not re.search(r'\w', pre) and not re.search(r'\w', post)
        if c in 'Bb' and (alone or c == 'B' or re.search(r'(option|vote|choose|pick|team|say|go(ing)? with|for)[\s:]*$', pre, re.I) or (not re.search(r'\w', pre) and re.match(r'\s*[:.,!)\-]', post))): n.add('B')
        if c in 'Aa' and (alone or re.search(r'(option|vote|choose|pick|team|say|go(ing)? with)[\s:]*$', pre, re.I) or (not re.search(r'\w', pre) and re.match(r'\s*[:.,!)]|\s*-\s', post)) or (c == 'A' and re.search(r'\w', pre) and not re.search(r'\w', post))): n.add('A')
    for k, o in (('A', a), ('B', b)):
        if o and re.search(r'(?<!\w)' + re.escape(o.strip(' .')) + r'(?!\w)', s, re.I): n.add(k)
    return n.pop() if len(n) == 1 else None
def votes(ep):
    o = read_json(os.path.join(ep, 'YOUTUBE.json')) or {}
    if not o.get('id'): raise Failure('The episode is not on YouTube yet.')
    v = api('GET', '/youtube/v3/videos', dict(part='statistics,status', id=o['id'])).get('items') or []
    if not v: raise Failure('The video is no longer on the channel.')
    if v[0].get('status', {}).get('privacyStatus') == 'private': raise Failure('The video is private, so there are no comments or votes yet.')
    ja = (read_json(ftk()) or {}).get('channel_id'); K, q, complete = [], dict(part='snippet', videoId=o['id'], maxResults=100, order='time', textFormat='plainText'), False
    for _ in range(50):
        r = api('GET', '/youtube/v3/commentThreads', q)
        for x in r.get('items', []):
            c = x['snippet']['topLevelComment']; s = c['snippet']; au = (s.get('authorChannelId') or {}).get('value') or 'x' + c['id']
            if au != ja: K.append(dict(id=c['id'], author=au, name=s.get('authorDisplayName', ''), text=s.get('textDisplay', '')[:1000], t=s.get('publishedAt', ''), reply_count=x['snippet'].get('totalReplyCount', 0)))
        if not r.get('nextPageToken'): complete = True; break
        q['pageToken'] = r['nextPageToken']
    G = {}
    for c in sorted(K, key=lambda c: c['t']):
        c['vote'] = vote(c['text'], o.get('a', ''), o.get('b', ''))
        if c['vote']: G[c['author']] = c['vote']       # one person, one vote: the last one counts
    g = dict(A=sum(x == 'A' for x in G.values()), B=sum(x == 'B' for x in G.values())); st = v[0].get('statistics', {})
    pre = o.get('visibility'); o.update(visibility=v[0].get('status', {}).get('privacyStatus', o.get('visibility')))
    if o['visibility'] == 'public' and not o.get('public_since'): o['public_since'] = o['published_at'] if pre == 'public' and o.get('published_at') else time.time()
    d = dict(t=time.time(), **g, views=int(st.get('viewCount', 0)), likes=int(st.get('likeCount', 0)), comment_count=len(K), complete=complete, unclear=sum(1 for c in K if not c['vote'] and c['author'] not in G) if o.get('a') else 0); write_json(os.path.join(ep, 'VOTES.json'), d); write_json(os.path.join(ep, 'COMMENTS.json'), K); write_json(os.path.join(ep, 'YOUTUBE.json'), o); return d
# ---- replies to the audience
def share_title(s, title):
    p = os.path.join(s, 'series.json'); d = read_json(p) or {}
    if d and d.get('video_title') != title: write_json(p, dict(d, video_title=title))
def titles(s, title):
    """Prepares one shared title for the episodes that are already on YouTube."""
    b = os.path.join(s, 'episodes'); Z = []; title = re.sub(r' \| Part \d+$', '', part_title(os.path.join(b, 'E01'), title))
    for x in sorted(os.listdir(b)) if os.path.isdir(b) else []:
        ep = os.path.join(b, x); o = read_json(os.path.join(ep, 'YOUTUBE.json')) or {}
        if o.get('id'): Z.append(dict(episode=x, id=o['id'], now=o.get('title', ''), new=part_title(ep, title)))
    if not Z: raise Failure('No episode of this series is on YouTube yet. The title is set when the first one is prepared.')
    if story_format(os.path.join(b, Z[0]['episode'])) == 'single': raise Failure('A single video has no parts.')
    if not title or re.search('[<>\n]', title) or any(len(z['new']) > 100 for z in Z): raise Failure('The title must have 1–100 characters with the part number, without < and >.')
    p = os.path.join(s, 'titles_data.json'); write_json(p, dict(title=title, episodes=Z))
    with open(os.path.join(s, 'TITLES.md'), 'w', encoding='utf8') as f: f.write('# New titles on YouTube\n\nChannel: **%s**\n\n' % state()['channel'] + '\n'.join('## %s\n\nNow: %s\n\nNew title: %s\n' % (z['episode'], z['now'], z['new']) for z in Z) + '\nData fingerprint: `%s`\n' % sha(p))
def apply_titles(s):
    m, p = os.path.join(s, 'TITLES.md'), os.path.join(s, 'titles_data.json')
    if not os.path.exists(m): raise Failure('Prepare the titles first.')
    approved(m)
    with open(m, encoding='utf8') as f: x = f.read()
    if not x.rstrip().endswith('`%s`' % sha(p)) or 'Channel: **%s**' % state()['channel'] not in x: raise Failure('The titles were changed after the approval.')
    d = read_json(p); n = 0
    for z in d['episodes']:
        v = api('GET', '/youtube/v3/videos', dict(part='snippet', id=z['id'])).get('items') or []
        if not v: raise Failure('%s is no longer on the channel.' % z['episode'])
        k = v[0]['snippet']; o = os.path.join(s, 'episodes', z['episode'], 'YOUTUBE.json')
        if k.get('channelId') != (read_json(ftk()) or {}).get('channel_id'): raise Failure('The video is on another channel.')
        if k.get('title') != z['new']:
            t = {q: k[q] for q in ('description', 'categoryId', 'tags', 'defaultLanguage', 'defaultAudioLanguage') if q in k}      # whatever is not sent, YouTube deletes
            api('PUT', '/youtube/v3/videos', dict(part='snippet'), dict(id=z['id'], snippet=dict(t, title=z['new']))); n += 1
        write_json(o, dict(read_json(o), title=z['new']))
    share_title(s, d['title']); return n
def replies(ep, O):
    K = {c['id']: c for c in read_json(os.path.join(ep, 'COMMENTS.json'), [])}; j = lambda s: re.sub(r'\s+', ' ', s).strip(); T = []; Z = []
    if not O or len(O) > 30: raise Failure('There must be 1 to 30 replies.')
    for x in O:
        c, t = K.get(x['id']), j(x['reply'])
        if not c or not t or len(t) > 500: raise Failure('Invalid reply to %s' % x.get('id'))
        T.append(f"## {j(c['name'])}\n\nComment: {j(c['text'])}\n\n**Reply:** {t}\n"); Z.append(dict(id=c['id'], reply=t))
    p = os.path.join(ep, 'replies_data.json'); write_json(p, Z)
    with open(os.path.join(ep, 'REPLIES.md'), 'w', encoding='utf8') as f: f.write('# Replies to comments\n\nChannel: **%s**. Everyone will see the replies like this.\n\n' % state()['channel'] + '\n'.join(T) + '\nData fingerprint: `%s`\n' % sha(p))
def send_replies(ep):
    m, p, g = (os.path.join(ep, x) for x in ('REPLIES.md', 'replies_data.json', 'replies_sent.json'))
    if not os.path.exists(m): raise Failure('Prepare the replies first.')
    approved(m)
    with open(m, encoding='utf8') as f:
        x = f.read()
        if not x.rstrip().endswith('`%s`' % sha(p)) or 'Channel: **%s**' % state()['channel'] not in x: raise Failure('The replies were changed after the approval.')
    P = read_json(g, []); n = 0
    for x in read_json(p):
        if x['id'] in P: continue
        P.append(x['id']); write_json(g, P); api('POST', '/youtube/v3/comments', dict(part='snippet'), dict(snippet=dict(parentId=x['id'], textOriginal=x['reply']))); n += 1
    return n
if __name__ == '__main__':
    import argparse
    sys.stdout.reconfigure(encoding='utf8'); P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); S = P.add_subparsers(dest='k', required=True); S.add_parser('state')
    for k in ('prepare', 'publish', 'titles', 'apply-titles', 'set-thumbnail', 'votes', 'replies', 'send-replies'):
        x = S.add_parser(k); x.add_argument('ep', type=paths.find)
        if k == 'prepare': [x.add_argument('--' + y, required=y == 'description', default='') for y in ('title', 'description', 'a', 'b')]; x.add_argument('--visibility', choices=['public', 'unlisted', 'private'], default='public'); x.add_argument('--synthetic', choices=['yes', 'no'], default='yes')
        if k == 'titles': x.add_argument('--title', required=True)
        if k == 'replies': x.add_argument('file', type=paths.find)
    a = P.parse_args()
    try:
        if a.k == 'state': r = state()
        elif a.k == 'prepare':
            with open(paths.find(a.description), encoding='utf8') as f: r = prepare(a.ep, a.title, f.read(), a.a, a.b, a.visibility, a.synthetic) or 'YOUTUBE.md is ready. Now it needs the approval of the user.'
        elif a.k == 'publish': r = publish(a.ep)
        elif a.k == 'titles': r = titles(a.ep, a.title) or 'TITLES.md is ready. Now it needs the approval of the user.'
        elif a.k == 'apply-titles': r = 'Titles changed: %d' % apply_titles(a.ep)
        elif a.k == 'set-thumbnail': r = set_thumbnail(a.ep) or 'The new thumbnail is on YouTube.'
        elif a.k == 'votes': r = votes(a.ep)
        elif a.k == 'replies': r = replies(a.ep, read_json(a.file)) or 'REPLIES.md is ready. Now it needs the approval of the user.'
        else: r = 'Replies sent: %d' % send_replies(a.ep)
        print(r if isinstance(r, str) else json.dumps(r, ensure_ascii=False, indent=1))
    except Failure as x: sys.exit('ERROR: %s' % x)
