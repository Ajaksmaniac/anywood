"""Full renders of all stories share one graphics card, so they take turns. This waits for its turn and then runs Blender in the current folder:
python render.py --series X [--episode E01] -- -b scene.blend -P anim.py -- frames 1 240
Run it in the background. Test frames do not need it. The turn is free again as soon as this program ends, however it ends."""
import json, os, subprocess, sys, time
import deletion, paths
F = os.path.join(paths.DATA, 'render.lock'); NOW = os.path.join(paths.DATA, 'render.json')
def take(f):
    try:
        if os.name == 'nt': import msvcrt; f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else: import fcntl; fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError: return False
def main():
    a = sys.argv[1:]; k = a.index('--') if '--' in a else 0; o = dict(zip(a[:k:2], a[1:k:2])); s = o.get('--series')
    if not s or not a[k + 1:] or k % 2: sys.exit(__doc__)
    b = paths.blender()
    if not b: sys.exit('Blender was not found. Run the setup skill.')
    gone = lambda: deletion.is_deleted(s) and sys.exit('STORY DELETED: the user deleted "%s". Do not render it.' % s)
    gone(); os.makedirs(paths.DATA, exist_ok=True); told = False
    with open(F, 'a+') as f:
        while not take(f):
            if not told:
                told = True
                try:
                    with open(NOW, encoding='utf8') as j: w = json.load(j)['series']
                except (OSError, ValueError, KeyError): w = 'another story'
                print('WAITING FOR THE RENDER: %s is rendering now. This starts by itself.' % w, flush=True)
            time.sleep(2); gone()
        gone()
        with open(NOW, 'w', encoding='utf8') as j: json.dump(dict(series=s, episode=o.get('--episode', ''), t=time.time()), j)
        print('RENDER STARTED', flush=True); r = subprocess.call([b, *a[k + 1:]]); gone(); return r
if __name__ == '__main__': sys.exit(main())
