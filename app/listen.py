"""Claude runs this in the background: it waits for a message, decision or switch change from the user in the app, prints it and ends. Start it again every time it ends.
After passing a message on: python listen.py delivered <id> ["short answer to the user"]"""
import json, os, sys, time
from server import DATA, events, rows, all_requests, settings, messages, mark
S = os.path.join(DATA, 'listening'); PR = os.path.join(DATA, 'taken_decisions.json'); PN = os.path.join(DATA, 'taken_sequels.json'); sys.stdout.reconfigure(encoding='utf8')
if len(sys.argv) > 1:
    if sys.argv[1] != 'delivered' or sys.argv[2] not in [p['id'] for p in messages()]: sys.exit('Unknown message')
    mark(sys.argv[2], 'delivered', ' '.join(sys.argv[3:])); print('recorded'); sys.exit()
def taken(p=PR):
    try:
        with open(p, encoding='utf8') as f: return json.load(f)
    except (OSError, ValueError): return []
try:
    if time.time() - os.path.getmtime(S) < 6: print('ANOTHER PROCESS IS ALREADY LISTENING'); sys.exit()
except OSError: pass
T0 = time.time(); P0 = settings()['autonomous']; print('AUTONOMOUS MODE:', 'ON' if P0 else 'OFF', flush=True)
try:
    while True:
        N = [p for p in messages() if p['status'] == 'sent']; pre = taken(); decided = [z for z in all_requests() if z['decision'] and z['id'] not in pre]; P1 = settings()['autonomous']
        for p in N: print(f"MESSAGE {p['id']} FOR {p['agent']}, SERIES {p.get('series') or 'NEW / not chosen'}:\n{p['text']}\n"); mark(p['id'], 'taken')
        for z in decided:
            o = z['decision']; print('SERIES:', z['series']); print('AGENT:', z['agent']); print('DECISION:', o['decision']); print('SUBJECT:', o['subject']); print('SAME VERSION:', o['fingerprint'] == z['fingerprint']); print('COMMENT:', o['comment'] or '-')
            with open(PR, 'w', encoding='utf8') as f: json.dump(taken()[-50:] + [z['id']], f)
        K = [e for e in events() if e['agent'] == 'user' and e['t'] > T0]
        for e in K: print('USER DELETED OR RESTORED STORY:' if e.get('kind') == 'deletion' else 'USER CHANGED VISIBILITY:', e['series'], e['episode'], e['message'])
        pn = taken(PN); NN = [r for r in rows('sequel.jsonl') if r['t'] not in pn]
        for r in NN:
            print(f"START NEXT EPISODE: SERIES {r['series']}, EPISODE {r['upcoming']}, CHOICE {r['choice'] or '-'} (A {r['A']}, B {r['B']}), REASON {r['reason']}. The rule was set by the user.")
            with open(PN, 'w', encoding='utf8') as f: json.dump(taken(PN)[-200:] + [r['t']], f)
        if P1 != P0: print('USER CHANGED AUTONOMOUS MODE:', 'ON' if P1 else 'OFF')
        if N or decided or K or NN or P1 != P0: break
        with open(S, 'w') as f: f.write(str(time.time()))
        time.sleep(2)
finally:
    if os.path.exists(S): os.remove(S)
