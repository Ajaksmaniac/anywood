"""First-time setup of Anywood.
python setup.py          check what is ready, change nothing
python setup.py voice    install the voice: a Python environment and the Kokoro model (about 350 MB, plus libraries)"""
import hashlib, json, os, subprocess, sys, urllib.request, venv
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'app')); import paths
URL = os.environ.get('ANYWOOD_VOICE_URL') or 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
MODEL = {'kokoro-v1.0.onnx': (325532387, '7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5'), 'voices-v1.0.bin': (28214398, 'bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d')}
LIBS = ['kokoro-onnx==0.7.0', 'soundfile==0.14.0', 'numpy', 'scipy', 'pillow', 'opencv-python-headless']
def model_ready(d): return all(os.path.exists(os.path.join(d, 'model', n)) and os.path.getsize(os.path.join(d, 'model', n)) == s for n, (s, _) in MODEL.items())
def blender_version(b):
    try: return subprocess.run([b, '--version'], capture_output=True, text=True, timeout=60).stdout.split('\n')[0].strip()
    except (OSError, subprocess.SubprocessError): return ''
def check():
    b = paths.blender(); v = blender_version(b) if b else ''; p = paths.voice_python()
    return dict(python='%d.%d' % sys.version_info[:2], python_ok=sys.version_info >= (3, 10), workspace=paths.WORKSPACE, workspace_ready=os.path.isdir(os.path.join(paths.WORKSPACE, 'series')),
        blender=b, blender_version=v or None, voice=paths.voice() if p and model_ready(paths.voice()) else None)
def download(name, folder):
    size, sha = MODEL[name]; q = os.path.join(folder, name); h = hashlib.sha256(); n = last = 0
    if os.path.exists(q) and os.path.getsize(q) == size: print(name, 'is already here'); return
    with urllib.request.urlopen(URL + name, timeout=60) as r, open(q + '.part', 'wb') as f:
        while d := r.read(1 << 20):
            f.write(d); h.update(d); n += len(d)
            if n * 10 // size > last: last = n * 10 // size; print('%s %d%%' % (name, last * 10), flush=True)
    if h.hexdigest() != sha: os.remove(q + '.part'); sys.exit('The downloaded file %s is not the expected one. Nothing was installed from it.' % name)
    os.replace(q + '.part', q)
def voice():
    if check()['voice']: print('The voice is already installed.'); return
    d = os.path.join(paths.HOME, 'voice'); os.makedirs(os.path.join(d, 'model'), exist_ok=True); e = os.path.join(d, 'venv')
    if not os.path.exists(os.path.join(e, 'pyvenv.cfg')): print('Creating the Python environment', flush=True); venv.create(e, with_pip=True)
    y = os.path.join(e, *(('Scripts', 'python.exe') if os.name == 'nt' else ('bin', 'python')))
    print('Installing libraries', flush=True); r = subprocess.run([y, '-m', 'pip', 'install', '-q', '--disable-pip-version-check', *LIBS])
    if r.returncode: sys.exit('Installing the libraries failed.')
    for n in MODEL: download(n, os.path.join(d, 'model'))
    paths.save(voice=d); print('The voice is installed in', d)
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8')
    if sys.argv[1:] == ['voice']: voice()
    elif sys.argv[1:]: sys.exit(__doc__)
    print(json.dumps(check(), ensure_ascii=False, indent=1))
