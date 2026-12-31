"""An agent reports what it is doing: python report.py <agent> <status> "message" [--series X --episode Y --file P --fresh]"""
import argparse, json, os, re, sys, time
import deletion, paths
D = paths.DATA; F = os.path.join(D, 'events.jsonl')
AG = ['producer', 'writer', 'editor', 'director', 'artist3d', 'animator', 'sound', 'reviewer', 'publisher']
p = argparse.ArgumentParser(); p.add_argument('agent', choices=AG); p.add_argument('status', choices=['working', 'done', 'returned', 'waiting', 'error']); p.add_argument('message')
p.add_argument('--series'); p.add_argument('--episode'); p.add_argument('--file'); p.add_argument('--fresh', action='store_true', help='start of a new job, clears the board')
p.add_argument('--approval', help='document the user approves in the app'); p.add_argument('--subject', default='', help='what it starts, e.g. filming episode 1')
p.add_argument('--yes', help='text of the confirm button, e.g. "It\'s good"'); p.add_argument('--no', action='append', default=[], help='text of a button for another answer, can be repeated')
p.add_argument('--required', action='store_true', help='ask the user even in autonomous mode')
a = p.parse_args(); IS_PUBLIC = os.path.basename(a.approval or '') in ('YOUTUBE.md', 'REPLIES.md') or a.subject.lower().startswith(('objav', 'slanje', 'publish', 'sending repl'))
if IS_PUBLIC and a.yes and not a.approval: p.error('publishing and replies to the audience must have --approval <document>')
if (a.yes or a.no) and (a.status != 'waiting' or not a.yes or len(a.no) > 4 or max(map(len, [a.yes, *a.no])) > 60): p.error('--yes and --no go with status waiting: one --yes, at most 4 --no, up to 60 characters')
os.makedirs(D, exist_ok=True); paths.note_project()
last = {}; recent = set()
if os.path.exists(F):
    with open(F, encoding='utf8') as f:
        for l in f:
            try:
                x = json.loads(l); last = x if x.get('agent') not in ('user', 'app') else last
                if x is last and last.get('series') and time.time() - last.get('t', 0) < 3 * 3600 and not deletion.is_deleted(last['series']): recent.add(last['series'])
            except ValueError: pass
if not a.series:                                                                     # several stories can be in progress at once, so do not guess
    m = re.search(r'(?:^|/)series/([^/]+)/', ' '.join(paths.find(x).replace('\\', '/') for x in (a.file, a.approval) if x) or os.getcwd().replace('\\', '/') + '/')
    if m: a.series = m[1]
    elif len(recent) > 1: p.error('several stories are in progress (%s): add --series <story>' % ', '.join(sorted(recent)))
s = a.series or last.get('series', '')
if s and deletion.is_deleted(s): sys.exit('STORY DELETED: the user deleted "%s". Stop now: end your renders and commands, write nothing more in its folder and finish with a one-line answer. If you work on another story, add --series.' % s)
e = dict(t=time.time(), agent=a.agent, status=a.status, message=a.message.strip()[:400], series=a.series or last.get('series', ''), episode=a.episode or (last.get('episode', '') if last.get('series', '') == s else ''))
if a.file: e['file'] = paths.find(a.file).replace('\\', '/')
if a.fresh: e['fresh'] = True
solo = False
try:
    with open(os.path.join(D, 'settings.json'), encoding='utf8') as f: solo = json.load(f).get('autonomous') is True
except (OSError, ValueError): pass
if (a.approval or a.yes) and solo and not a.required and not IS_PUBLIC:
    e.update(status='working', message=('Continuing on my own: %s. %s' % (a.subject or 'next step', a.message.strip()))[:400], autonomous=True)
    if a.approval: e['file'] = paths.find(a.approval).replace('\\', '/')
    a.approval = a.yes = None; print('AUTONOMOUS MODE is on: do not wait for the user, continue with the step.')
if a.approval: e['approval'] = paths.find(a.approval).replace('\\', '/'); e['subject'] = a.subject
if a.yes: e['yes'] = a.yes; e['no'] = a.no; e['subject'] = a.subject
with open(F, 'a', encoding='utf8') as f: f.write(json.dumps(e, ensure_ascii=False) + '\n')
print('reported')
