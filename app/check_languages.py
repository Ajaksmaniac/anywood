"""Checks that every text of the app is translated into all languages. Run it after every text change."""
import json, os, re, sys
sys.stdout.reconfigure(encoding='utf8')
H = os.path.dirname(os.path.abspath(__file__)); read = lambda f: open(os.path.join(H, f), encoding='utf8').read()
s = read('languages.js'); R = json.loads(s[s.index('const TEXTS=') + 12:].rstrip().rstrip(';')); K = {r[0] for r in R}; g = []; h = read('index.html'); LETTERS = '[čćžšđČĆŽŠĐ]'
marks = lambda x: sorted(set(re.findall(r'\{\d\}|</?[ab]>', x)))
for i, n in ((0, 'English'), (1, 'Serbian')):
    c = [r[i] for r in R]; d = sorted({x for x in c if c.count(x) > 1})
    if d: g.append('Repeated %s texts: %s' % (n, d))
for r in R:
    if len(r) != 6 or not all(x.strip() for x in r): g.append('Incomplete row: ' + r[0])
    elif any(marks(x) != marks(r[0]) for x in r): g.append('Different marks: ' + r[0])
    if re.search(LETTERS, r[0]): g.append('The first column must be English: ' + r[0])
used = lambda t: [x.replace("\\'", "'") for x in t]
for k in used(re.findall(r"_t\('((?:[^'\\]|\\.)*)'", h + read('guide.js'))):
    if k not in K: g.append('No translation: ' + k)
page = h[h.index('</style>'):h.index('<script>\n')]; plain = re.sub(r'<li data-t>.*?</li>', '', page)
for k in re.findall(r'<li data-t>(.*?)</li>', page): k = re.sub(r'<a [^>]*>', '<a>', k); k in K or g.append('No translation (page): ' + k)
for k in [x.strip() for x in re.findall(r'>([^<>]+)<', plain)] + re.findall(r'(?:aria-label|placeholder|alt)="([^"]+)"', plain):
    if re.search(r'[A-Za-z]{2}', k) and k not in K and k not in ('Anywood', 'YouTube'): g.append('No translation (page): ' + k)
for l in h[h.index("document.getElementById('langSelect').onchange"):].split('\n'):
    if l.startswith(('const GENRES=[', 'const FMT={', 'const SHAPES={', 'const LOOKS={')):
        for k in used(re.findall(r"'((?:[^'\\]|\\.)*)'", l[:l.index(';')])): k in K or g.append('No translation: ' + k)
        l = l[l.index(';'):]
    for k in K:
        if len(k) > 5 and ' ' in k and k != 'come up with it yourself' and re.search(r"(?<!_t\()(?<!nb\()(?<!==)(?<![\w$])'" + re.escape(k.replace("'", "\\'")) + "'", l) and 'function documentText' not in l: g.append('Text is not in _t(): ' + k)
for f in ('server.py', 'youtube.py'):
    for a, b in re.findall(r"""(?:answer\(\d+, |return )(?:'([A-Z][^']*\.)'|"([A-Z][^"]*\.)")""", read(f)):
        if (a or b) not in K: g.append('No translation (%s): %s' % (f, a or b))
for e in json.loads(read('sample/sample.json'))['events']:
    if e['message'] not in K: g.append('No translation (sample): ' + e['message'])
for f in sorted(os.listdir(H)):
    if f.endswith(('.py', '.js', '.html')) and f not in ('languages.js', 'check_languages.py'):
        g += ['Serbian text in the code (%s:%d)' % (f, i) for i, l in enumerate(read(f).split('\n'), 1) if re.search(LETTERS, l)]
print('\n'.join(g) or 'All texts are translated (%d rows).' % len(R)); sys.exit(bool(g))
