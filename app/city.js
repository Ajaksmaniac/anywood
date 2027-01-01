// The city on the home screen: every story is a company in an isometric city. Drawn on one canvas, 30 frames per second,
// and paused while the home screen is not visible. A district is 26x26 units (22 block + 4 street), +x goes down right, +y down left.
const City = (() => {
  const P = 26, C = .866, ZX = 12, ZY = 6, ZH = 9.6, CY = -1;              // story building: width, depth, height, offset
  let cv, cx, S = 18, W = 0, H = 0, X0 = 0, Y0 = 0, dpr = 1, night = false, stories = [], spots = [], ground = null, blocks = [], cars = [], people = [], T = 0, pre = 0, working = false, hov = -1, hr = -1, demolition = null, layoutKey = '', rooms = {}, pictures = {}, waiting = false, CR = null, theme = 'anywood', TH = null;                    // TH: theme from themes.js, null for the ordinary city
  const still = matchMedia('(prefers-reduced-motion:reduce)');
  const seeded = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296 };
  const hash = t => { let h = 7; for (const c of String(t)) h = Math.imul(h, 31) + c.charCodeAt(0) | 0; return Math.abs(h) };
  const cache = new Map();
  function b(c, f = 1, glows = false) {                                      // colour: f is how lit the side is, bluer and darker at night
    const k = c + f + (night && !glows); let v = cache.get(k); if (v) return v;
    const n = parseInt(c.slice(1), 16), m = night && !glows ? TH?.night || [.27, .34, .55] : !night && TH ? TH.day : [1, 1, 1];
    v = 'rgb(' + [n >> 16, n >> 8 & 255, n & 255].map((x, i) => Math.min(255, x * f * m[i]) | 0) + ')'; cache.set(k, v); return v }
  // g: canvas, ox/oy: where the point (0,0,0) is on it
  const pen = (g, ox, oy) => {
    const p = (x, y, z = 0) => [ox + (x - y) * C * S, oy + (x + y) * .5 * S - z * S];
    const q = (color, ...T) => { g.fillStyle = color; g.beginPath(); T.forEach((t, i) => { const [a, d] = p(...t); i ? g.lineTo(a, d) : g.moveTo(a, d) }); g.closePath(); g.fill() };
    const lin = (color, thick, ...T) => { g.strokeStyle = color; g.lineWidth = thick * S; g.lineCap = 'round'; g.beginPath(); T.forEach((t, i) => { const [a, d] = p(...t); i ? g.lineTo(a, d) : g.moveTo(a, d) }); g.stroke() };
    const disc = (color, x, y, z, r, sp = 1) => { const [a, d] = p(x, y, z); g.fillStyle = color; g.beginPath(); g.ellipse(a, d, r * S, r * S * sp, 0, 0, 7); g.fill() };
    const shadow = (x, y, w, d, h) => { const a = x - w / 2, c = x + w / 2, e = y - d / 2, f = y + d / 2, k = h * .42, l = -h * .22; q(night ? '#0003' : '#1f343026', [a, e], [a + k, e + l], [c + k, e + l], [c + k, f + l], [c, f]) };
    const cuboid = (x, y, z, w, d, h, bo, topColor) => { const a = x - w / 2, c = x + w / 2, e = y - d / 2, f = y + d / 2;
      q(b(bo, .92), [a, f, z], [c, f, z], [c, f, z + h], [a, f, z + h]); q(b(bo, .72), [c, f, z], [c, e, z], [c, e, z + h], [c, f, z + h]); q(b(topColor || bo, 1.1), [a, e, z + h], [c, e, z + h], [c, f, z + h], [a, f, z + h]) };
    const leftFace = (x, y, z, f) => { const [a, d] = p(x, y, z); g.save(); g.transform(C * S, .5 * S, 0, S, a, d); f(g); g.restore() };       // plane of the left facade
    const rightFace = (x, y, z, f) => { const [a, d] = p(x, y, z); g.save(); g.transform(C * S, -.5 * S, 0, S, a, d); f(g); g.restore() };     // plane of the right facade
    return { g, p, q, lin, disc, shadow, cuboid, leftFace, rightFace } };

  function tree(o, x, y, v = 1, bo = '#5f9a4c') { o.disc(night ? '#0003' : '#1f343026', x + .5, y - .1, 0, .95 * v, .5); o.lin(b('#7a5a3c'), .2 * v, [x, y, 0], [x, y, 1.1 * v]); o.disc(b(bo, .82), x, y, 1.9 * v, 1.05 * v); o.disc(b(bo, 1.08), x - .2 * v, y - .1, 2.2 * v, .78 * v) }
  function house(o, x, y, w, d, h, wall, roof, r) { o.shadow(x, y, w, d, h + 1); o.cuboid(x, y, 0, w, d, h, wall); const a = x - w / 2 - .25, c = x + w / 2 + .25, e = y - d / 2 - .25, f = y + d / 2 + .25, v = h + d * .42;
    o.q(b(wall, .72), [c - .25, f - .25, h], [c - .25, e + .25, h], [c - .25, y, v]); o.q(b(roof, .8), [a, e, h], [c, e, h], [c, y, v], [a, y, v]); o.q(b(roof, 1.05), [a, f, h], [c, f, h], [c, y, v], [a, y, v]);
    o.leftFace(x - w / 2, y + d / 2, h, g => { for (let i = .5; i < w - .7; i += 1.3) { g.fillStyle = night && r() < .6 ? '#ffd98a' : b('#5e7f8e'); g.fillRect(i, .45, .7, .8) } });
    o.rightFace(x + w / 2, y + d / 2, h, g => { g.fillStyle = b('#6b4a36'); g.fillRect(d / 2 - .4, h - 1.35, .8, 1.35) }) }
  function tower(o, x, y, w, d, h, wall, r) { o.shadow(x, y, w, d, h); o.cuboid(x, y, 0, w, d, h, wall); const pr = (g, s) => { for (let j = .5; j < h - .9; j += 1.15) for (let i = .4; i < s - .5; i += 1) { g.fillStyle = night && r() < .5 ? '#ffd98a' : b('#6d93a3'); g.fillRect(i, j, .62, .68) } };
    o.leftFace(x - w / 2, y + d / 2, h, g => pr(g, w)); o.rightFace(x + w / 2, y + d / 2, h, g => pr(g, d)); o.cuboid(x - w * .2, y - d * .15, h, w * .3, d * .3, .6, '#b9bdb6') }

  const PLANT = (o, x, y, v, c) => TH ? TH.tree(o, x, y, v, c) : tree(o, x, y, v, c), GROUND = { street: '#7b878a', pavement: '#d3ccbb', lots: ['#93b96c', '#9cc074', '#8ab268'], marks: '#e6e2d2', plaza: '#d8cfbb' }, earth = () => TH ? TH.ground : GROUND;
  const DISTRICTS = [                                                            // ordinary districts, each drawn once and repeated
    (o, r) => { for (const [x, y] of [[-6, -6], [4, -6], [-6, 4], [4.5, 4.5]]) { house(o, x, y, 4.6, 3.8, 2.3, ['#e8d9bd', '#d9e0d5', '#e6c9b0'][r() * 3 | 0], ['#b5573e', '#5f7484', '#8f5a4a'][r() * 3 | 0], r); tree(o, x + 4, y + 2.6, .8 + r() * .4) } },
    (o, r) => { o.disc(b('#6fb2c4'), 0, 0, 0, 5, .5); o.disc(b('#8fcbd8'), -.4, -.4, 0, 3.8, .5); for (let i = 0; i < 13; i++) { const a = i / 13 * 6.283, d = 7.2 + r() * 1.6; tree(o, Math.cos(a) * d, Math.sin(a) * d, .8 + r() * .6, ['#5f9a4c', '#7bab52', '#4d8a5a'][r() * 3 | 0]) } },
    (o, r) => { tower(o, -4, -4, 6, 6, 6.2, '#d8d2c2', r); tree(o, 3, -6.5); tree(o, 6, -3); house(o, 4, 3.5, 5, 4, 2.4, '#e8d9bd', '#5f7484', r); tree(o, -6, 5, 1.2); tree(o, -3, 7) },
    (o, r) => { o.q(b('#99a09c'), [-9, -9], [9, -9], [9, 2], [-9, 2]); for (let i = -8; i < 8.5; i += 2.4) { o.lin(b('#e9e6da'), .08, [i, -8, 0], [i, -4.5, 0]); if (r() < .7) car(o, i + 1.2, -6.2, 'y', ['#c4553c', '#efe6d4', '#3f7f80', '#d6a13a'][r() * 4 | 0], 0, 1) } house(o, 0, 5.5, 13, 4.6, 2.6, '#dcd3c0', '#7a8a72', r) },
    (o, r) => { for (let i = 0; i < 17; i++) tree(o, r() * 17 - 8.5, -8.5 + i * 1.04, .8 + r() * .7, ['#5f9a4c', '#7bab52', '#4d8a5a', '#c99a45'][r() * 4 | 0]) },
    (o, r) => { house(o, -4.5, -5, 6, 4, 2.5, '#e6c9b0', '#8f5a4a', r); tower(o, 4.5, -4, 5, 5, 5, '#c9d3d2', r); o.q(b('#7dbb6b'), [-8, 1.5], [8, 1.5], [8, 8.5], [-8, 8.5]); o.lin(b('#eef0e4'), .12, [-7.6, 2, 0], [7.6, 2, 0], [7.6, 8, 0], [-7.6, 8, 0], [-7.6, 2, 0]); o.lin(b('#eef0e4'), .12, [0, 2, 0], [0, 8, 0]) },
  ];
  function prepareBlocks() {
    const up = (TH ? 14 : 9) * S; blocks = (TH ? TH.districts : DISTRICTS.map(draw => ({ draw }))).map(({ draw: f, live }, i) => { const c = document.createElement('canvas'), w = 24 * C * S * 2, h = 24 * S; c.width = w * dpr; c.height = (h + up) * dpr; const g = c.getContext('2d'); g.scale(dpr, dpr); f(pen(g, w / 2, h / 2 + up), seeded(i * 77 + 5)); return { c, w, h: h + up, ox: w / 2, oy: h / 2 + up, live } }) }

  function car(o, x, y, axis, bo, kind, sm) { const L = [2.3, 3.6, 4.4][kind], w = 1.15, h = [.55, 1.3, 1.5][kind], X = axis === 'x', k = (z, l, s, v, c, shift = 0, topColor) => o.cuboid(x + (X ? shift * sm : 0), y + (X ? 0 : shift * sm), z, X ? l : s, X ? s : l, v, c, topColor);
    o.disc(night ? '#0004' : '#1f343033', x + .2, y, 0, L * .5, .42);
    if (night && sm) { const f = L / 2 + 1.5; o.disc('#ffcf6640', x + (X ? f * sm : 0), y + (X ? 0 : f * sm), 0, 1.35, .5) }
    if (kind === 0) { k(.2, L, w, h, bo); k(.2 + h, L * .5, w * .86, .45, '#4d626b', -.15, bo) }
    else if (kind === 1) { const n = sm > 0; const cab = () => k(.2, .95, w, 1, '#efe6d4', L / 2 - .5), cargo = () => k(.25, L - 1.05, w, h, bo, -.5); if (n) { cargo(); cab() } else { cab(); cargo() } }
    else { k(.2, L, w, h, bo); if (X) o.leftFace(x - L / 2, y + w / 2, .2 + h, g => { g.fillStyle = night ? '#ffe2a0' : b('#53707c'); for (let i = .3; i < L - .5; i += .75) g.fillRect(i, .25, .52, .5) }); else o.rightFace(x + w / 2, y + L / 2, .2 + h, g => { g.fillStyle = night ? '#ffe2a0' : b('#53707c'); for (let i = .3; i < L - .5; i += .75) g.fillRect(i, .25, .52, .5) }) } }
  function person(o, c) { const s = Math.abs(Math.sin(T * 7 + c.f)) * .1 * (c.v ? 1 : 0), [a, d] = o.p(c.x, c.y, 0), g = o.g; g.fillStyle = night ? '#0004' : '#1f343033'; g.beginPath(); g.ellipse(a, d, .3 * S, .15 * S, 0, 0, 7); g.fill();
    g.fillStyle = b(c.b); g.beginPath(); g.roundRect(a - .22 * S, d - (1 + s) * S, .44 * S, .85 * S, .2 * S); g.fill(); g.fillStyle = b(c.k); g.beginPath(); g.arc(a, d - (1.2 + s) * S, .23 * S, 0, 7); g.fill() }

  // rooms of the agents: the same drawings as in the big studio, kept as small pictures for every state
  function prepareRooms() {
    const baseCss = '.z,.k,.query,.alarm,.beam{opacity:0}.headgroup,.t1,.t2,.bounce,.eye{transform-box:fill-box;transform-origin:50% 90%}', LOOKS = {
      asleep: ['.eye{transform:scaleY(.15)}.headgroup{transform:rotate(9deg) translateY(4px)}', 'brightness(.42) saturate(.55)'], done: ['.beam{opacity:.12}', 'brightness(.72) saturate(.85)'],
      working0: ['.beam{opacity:.34}.headgroup{transform:rotate(-2.5deg)}.t1{transform:translateY(-5px)}', 'none'], working1: ['.beam{opacity:.34}.headgroup{transform:rotate(3deg)}.t2{transform:translateY(-5px)}.bounce{transform:translateY(-7px)}', 'none'] };
    for (const id in CR) { rooms[id] = {}; for (const v in LOOKS) { const im = new Image; im.onload = () => { const c = document.createElement('canvas'); c.width = 240; c.height = 190; const g = c.getContext('2d'); g.filter = LOOKS[v][1]; g.drawImage(im, 0, 0, 240, 190); rooms[id][v] = c; if (still.matches) draw() };
      im.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(CR[id].replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" width="240" height="190" ').replace(/(<svg[^>]*>)/, '$1<style>' + baseCss + LOOKS[v][0] + '</style>')) } } }

  const COMPANIES = [['#d9cfb8', '#c4553c'], ['#c9d6d4', '#2f7f86'], ['#e3cdb2', '#8a4a2c'], ['#cfd2dd', '#4a5fa0'], ['#d5dcc3', '#5c7d34'], ['#dfc9cf', '#96436a']];
  function company(o, X, Y, s, i) {                                           // story building
    const looks = TH ? TH.companies : COMPANIES, [wall, zn] = looks[hash(s.name) % looks.length], x0 = X - ZX / 2, x1 = X + ZX / 2, y0 = Y + CY - ZY / 2, y1 = Y + CY + ZY / 2, busy = s.agents.some(a => a.s === 'working'), finished = s.episodes.some(e => e.finished), building = !s.episodes.length || s.episodes.some(e => !e.finished), is_public = s.publication?.visibility === 'public', yc = Y + CY, box = { X, x0, x1, y0, y1, H: ZH, i, zn };
    o.q(b(earth().plaza), [x0 - 1, y0 - 1], [x1 + 1.4, y0 - 1], [x1 + 1.4, y1 + 1.4], [x0 - 1, y1 + 1.4]); o.shadow(X, yc, ZX, ZY, ZH);
    if (building) crane(o, x1 + 2.6, y0 - 1.6, busy, i);
    const ru = demolition && demolition.name === s.name ? Math.min(1, (performance.now() - demolition.t) / 2100) : 0, drop = ru < .36 ? 0 : ((ru - .36) / .64) ** 1.7;
    o.g.save(); if (ru) { const g = o.g, A = o.p(x0, y1), B = o.p(x1 + 1, y1), D = o.p(x1 + 1, y0); g.beginPath(); g.moveTo(A[0] - 3 * S, A[1] - 40 * S); g.lineTo(A[0] - .2 * S, A[1]); g.lineTo(...B); g.lineTo(...D); g.lineTo(D[0] + 3 * S, D[1] - 40 * S); g.closePath(); g.clip(); if (drop) g.translate(Math.sin(ru * 90) * .18 * S, drop * (ZH + 5) * S) }
    o.cuboid(X, yc, 0, ZX, ZY, ZH, wall);
    o.leftFace(x0, y1, ZH, g => { g.fillStyle = b('#efe8d6', .95, true && !night); g.fillRect(0, 0, ZX, ZH); s.agents.slice(0, 10).forEach((a, k) => { const v = a.s === 'working' || a.s === 'waiting' ? 'working' + ((T * 2.6 + k * .7 | 0) % 2) : a.s === 'done' ? 'done' : a.s ? 'working0' : 'asleep', m = rooms[a.id]?.[v], u = k % 4 * 3 + .12, w = (k / 4 | 0) * 3.2 + .13;
        if (m) g.drawImage(m, 31, 0, 178, 190, u, w, 2.76, 2.94); else { g.fillStyle = '#17242b'; g.fillRect(u, w, 2.76, 2.94) } if (a.s === 'waiting') { g.strokeStyle = '#f2c530'; g.lineWidth = .3; g.strokeRect(u, w, 2.76, 2.94) } });
      const dx = s.agents.length < 10 ? 3.12 : 6.12; g.fillStyle = b('#46606b'); g.fillRect(dx, 6.53, 11.88 - dx, 2.94); g.fillStyle = b('#6d8c98'); g.fillRect(8.15, 7.2, .8, 2.27); g.fillRect(9.05, 7.2, .8, 2.27) });
    o.rightFace(x1, y1, ZH, g => { const m = s.picture && picture(s.picture); if (m) { g.fillStyle = b('#2b3236'); g.fillRect(.55, .5, 4.9, 8.2); const r = 4.6 / 7.9, t = m.width / m.height, sw = t > r ? m.height * r : m.width, sh = t > r ? m.height : m.width / r; g.drawImage(m, (m.width - sw) / 2, (m.height - sh) / 2, sw, sh, .7, .65, 4.6, 7.9) }
      else for (let j = 0; j < 3; j++) for (let k = 0; k < 3; k++) { g.fillStyle = night && busy ? '#ffd98a' : b('#6d93a3'); g.fillRect(.6 + k * 1.75, .7 + j * 3.1, 1.3, 1.9) } });
    if (!finished) { const c = b('#c98a3c'); for (let k = 0; k <= 3; k++) o.lin(c, .1, [x1 + .7, y1 - k * 2, 0], [x1 + .7, y1 - k * 2, ZH + .4]); for (let k = 1; k <= 3; k++) o.lin(c, .13, [x1 + .7, y1, k * 3.1], [x1 + .7, y0, k * 3.1]) }
    o.q(b(wall, .8), [x0 + .5, y0 + .5, ZH + .02], [x1 - .5, y0 + .5, ZH + .02], [x1 - .5, y1 - .5, ZH + .02], [x0 + .5, y1 - .5, ZH + .02]); o.cuboid(X + 2.6, yc - .8, ZH, 2, 1.6, .8, '#b9bdb6'); o.cuboid(X - 3.2, yc - 1, ZH, 1.4, 1.4, .6, '#a9b2ae');
    if (finished) { const xf = x1 - .8, z = ZH, m = t => Math.sin(T * 3 + t * 2 + i) * .16; o.lin(b('#8b979a'), .12, [xf, y0 + .8, z], [xf, y0 + .8, z + 4]); o.q(b(zn, 1.1), [xf, y0 + .8, z + 4], [xf + 1, y0 + .8, z + 3.95 + m(1)], [xf + 2, y0 + .8, z + 3.9 + m(2)], [xf + 2, y0 + .8, z + 2.8 + m(2)], [xf + 1, y0 + .8, z + 2.8 + m(1)], [xf, y0 + .8, z + 2.8]) }
    TH?.dress('roof', o, box);
    // company name on the roof
    for (const k of [1, 6, 11]) o.lin(b('#566268'), .14, [x0 + k, y1 - .4, ZH], [x0 + k, y1 - .4, ZH + 1.2]);
    o.leftFace(x0, y1 - .4, ZH + 3.5, g => { g.fillStyle = b(zn, .7); g.fillRect(.12, .12, ZX, 2.6); g.fillStyle = b(zn, night ? 1.05 : 1, true); g.fillRect(0, 0, ZX, 2.6); if (hov === i) { g.strokeStyle = '#ffe9a6'; g.lineWidth = .22; g.strokeRect(0, 0, ZX, 2.6) } TH?.sign(g, ZX, 2.6, i);
      g.font = '700 100px Bahnschrift,"DIN Alternate","Segoe UI",sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; let R = [s.display_name], v = Math.min(2.1, (ZX - .9) / g.measureText(s.display_name).width * 100); if (v < 1.35 && s.display_name.includes(' ')) { const d = s.display_name.split(' '); let n = 1, highest = 1e9; for (let k = 1; k < d.length; k++) { const l = Math.max(d.slice(0, k).join(' ').length, d.slice(k).join(' ').length); if (l < highest) { highest = l; n = k } } R = [d.slice(0, n).join(' '), d.slice(n).join(' ')]; v = Math.min(1.12, ...R.map(t => (ZX - .9) / g.measureText(t).width * 100)) }
      g.fillStyle = '#fff8e6'; R.forEach((t, k) => { g.save(); g.translate(ZX / 2, 1.36 + (k - (R.length - 1) / 2) * 1.14); g.scale(v / 100, v / 100); g.fillText(t, 0, 0); g.restore() }) });
    o.g.restore(); if (drop) for (let k = 0; k < 16; k++) { const u = k / 15, dx = u < .67 ? x0 + u / .67 * ZX : x1, dy = u < .67 ? y1 : y1 - (u - .67) / .33 * ZY; o.disc(night ? '#77809555' : '#d9cfb8' + (drop < .8 ? 'aa' : '55'), dx + Math.sin(k * 7) * .7, dy + .4, drop * (1.6 + Math.sin(k * 5) * 1.2) + .3, .5 + drop * (1.5 + Math.sin(k * 3) * .5), .75) }
    wreckingCrane(o, X, Y, i, ru);
    if (is_public && night && !ru) for (const k of [-1, 1]) { const u = Math.sin(T * .5 + k) * .35, [a, d] = o.p(X + k * 3, yc, ZH), g = o.g, gr = g.createLinearGradient(a, d, a, d - 9 * S); gr.addColorStop(0, '#fff3c455'); gr.addColorStop(1, '#fff3c400'); g.fillStyle = gr; g.beginPath(); g.moveTo(a, d); g.lineTo(a + (u - .1) * 9 * S, d - 9 * S); g.lineTo(a + (u + .1) * 9 * S, d - 9 * S); g.fill() }
    TH?.dress('front', o, box); PLANT(o, x0 - 1.2, y1 + 4.4, 1); if (!TH) tree(o, x0 + 2.2, y1 + 5.2, .8, '#7bab52'); PLANT(o, x1 + 2.8, y1 + 4.8, 1.05) }
  function crane(o, x, y, busy, i) { const h = 14.2, z = b('#e2a92f'), u = (busy ? T * .35 : 0) + i * 1.7, dx = Math.cos(u), dy = Math.sin(u); for (const [a, c] of [[-.3, -.3], [.3, -.3], [.3, .3], [-.3, .3]]) o.lin(z, .1, [x + a, y + c, 0], [x + a, y + c, h]); for (let k = 0; k < h - 1; k += 1.2) o.lin(z, .08, [x - .3, y + .3, k], [x + .3, y + .3, k + 1.2]);
    o.lin(z, .28, [x - dx * 2.6, y - dy * 2.6, h], [x + dx * 7, y + dy * 7, h]); o.lin(z, .08, [x - dx * 2.6, y - dy * 2.6, h], [x, y, h + 1.5], [x + dx * 6, y + dy * 6, h]); o.disc(b('#6b7478'), x - dx * 2.6, y - dy * 2.6, h - .3, .5); const k = 5 + Math.sin(T * .4 + i) * (busy ? 1.2 : 0), d = 2.4 + Math.sin(T * .7) * (busy ? .8 : 0); o.lin(b('#50585c'), .05, [x + dx * k, y + dy * k, h], [x + dx * k, y + dy * k, h - d]); o.cuboid(x + dx * k, y + dy * k, h - d - .5, .9, .9, .5, '#b5573e') }
  function wreckingCrane(o, X, Y, i, ru) {                                        // crane with a wrecking ball: a click on it deletes the story
    const x = X + 8.3, y = Y - .7, h = hr === i, c = h ? '#f0604c' : '#c9483a', w = ru ? (ru < .22 ? ru / .22 * 1.5 : ru < .36 ? 1.5 - (ru - .22) / .14 * 4.1 : -2.6 * Math.cos((ru - .36) * 9) * (1 - ru)) : Math.sin(T * (h ? 3.4 : 1.3) + i) * (h ? 1.1 : .3), vx = x, vy = y + 2.7, vz = 7.8, kx = vx + w, kz = vz - Math.sqrt(Math.max(1, 16 - w * w));
    o.disc(night ? '#0004' : '#1f343033', x + .3, y, 0, 2, .5); for (const k of [-.75, .75]) o.cuboid(x + k, y, 0, .55, 3, .6, '#333d41', '#4a565b'); o.cuboid(x, y - .2, .6, 1.9, 2.3, .3, '#6b7478'); o.cuboid(x - .1, y - .6, .9, 1.7, 1.4, 1.3, c); o.cuboid(x + .2, y + .55, .9, 1.1, .8, 1.5, '#9cc3cc', c);
    const b1 = [x - .45, y + .5, 1.5], z = b(h ? '#ffd257' : '#e2a92f'); o.lin(z, .13, b1, [vx, vy, vz]); o.lin(z, .13, [x - .45, y - .1, 1.9], [vx, vy, vz]); for (let k = .12; k < .92; k += .13) { const f = (a, t) => a.map((q, j) => q + ([vx, vy, vz][j] - q) * t); o.lin(z, .07, f(b1, k), f([x - .45, y - .1, 1.9], k + .07)) }
    o.lin(b('#50585c'), .05, [x - .3, y - 1, 2.2], [vx, vy, vz]); o.lin(b('#3a4246'), .08, [vx, vy, vz], [kx, vy, kz]); o.disc(b('#2c3438'), kx, vy, kz - .5, .72); const q = o.p(kx, vy, kz - .5); o.g.fillStyle = night ? '#8fa0b055' : '#ffffff55'; o.g.beginPath(); o.g.arc(q[0] - .22 * S, q[1] - .24 * S, .19 * S, 0, 7); o.g.fill() }
  function buildingSite(o, X, Y) {                                            // empty lot: a new story
    o.q(b('#c9a878'), [X - 7, Y - 5], [X + 7, Y - 5], [X + 7, Y + 5], [X - 7, Y + 5]); o.q(b('#b8946a'), [X - 4, Y - 3], [X + 4, Y - 3], [X + 4, Y + 1.5], [X - 4, Y + 1.5]);
    const og = b('#e9e2d0'); for (let i = -7; i <= 7; i += 2) o.lin(og, .16, [X + i, Y - 5, 0], [X + i, Y - 5, 1]); o.lin(og, .13, [X - 7, Y - 5, .8], [X + 7, Y - 5, .8]); for (let i = -5; i <= 5; i += 2) o.lin(og, .16, [X - 7, Y + i, 0], [X - 7, Y + i, 1]); o.lin(og, .13, [X - 7, Y - 5, .8], [X - 7, Y + 5, .8]);
    if (waiting) { const u = Math.sin(T * 1.2) * .9; o.cuboid(X + 3.6, Y - .5, .3, 2.6, 1.7, 1.2, '#e2a92f'); o.cuboid(X + 3.9, Y - .5, 1.5, 1.2, 1.3, 1, '#4d626b'); o.lin(b('#c98a2c'), .35, [X + 2.6, Y + .1, 1.6], [X + .6, Y + .4, 3.4 + u * .5], [X - .8, Y + .6, 1.3 + u]); o.disc(b('#6b7478'), X - .8, Y + .6, 1 + u, .5) }
    for (const k of [-2.2, 2.2]) o.lin(b('#7a5a3c'), .22, [X + k, Y + 2.6, 0], [X + k, Y + 2.6, 4.6]);
    o.leftFace(X - 3, Y + 2.6, 5.6, g => { g.fillStyle = b(hov === spots.length - 1 ? '#f3d264' : '#e2bd4b', 1, true); g.fillRect(0, 0, 6, 3.6); g.fillStyle = '#1d2224'; g.fillRect(2.68, .8, .64, 2); g.fillRect(2, 1.48, 2, .64) }) }

  function picture(u) { let m = pictures[u]; if (!m) { m = pictures[u] = new Image; m.onload = () => { m.ok = 1; if (still.matches) draw() }; m.src = u } return m.ok ? m : null }

  function arrange() {
    const o = cv.parentElement, wide = o.clientWidth, br = stories.length + 1, n = isNight(), vis0 = Math.max(420, innerHeight - o.getBoundingClientRect().top - scrollY - 0), k = [wide, br, n, Math.round(vis0), devicePixelRatio, theme].join(); if (k === layoutKey || !wide) return false; layoutKey = k;
    night = n; cache.clear(); W = wide; dpr = Math.min(devicePixelRatio || 1, 1.75); S = W >= 760 ? Math.min(20, W / 61) : Math.min(19, W / 18.5);
    for (const [side, from] of [[2, 6], [3, 12]]) { const z = Math.min(W / 2 / (side * P * C + 9 * C), (W / 2 - 162) / (side * P * C)) * .999; if (br >= from && z >= 14) S = Math.min(S, z) }      // many stories on a wide screen: a slightly smaller city with more columns, so there is less to scroll; 162 px: half of a text card, so it is not cut at the edge
    const half = 9 * C * S, dX = P * C * S, dY = P / 2 * S, R = []; let entry = 2 * dX / 2 + half <= W / 2 ? 1 : 0, s = entry;                 // d and s: district left/right and row in depth; same parity
    while (R.length < br) { const D = []; for (let d = -12; d <= 12; d++) if ((d + s) % 2 === 0 && Math.abs(d) * dX + half <= W / 2) D.push(d); D.forEach(d => R.length < br && R.push([d, s])); s++ }
    const lastRow = R.at(-1)[1]; X0 = W / 2; Y0 = (18.6 + (TH && entry ? 5.5 : 0)) * S - entry * dY; H = Math.max(vis0, Y0 + lastRow * dY + 5 * S + 110); spots = R.map(([d, s]) => ({ x: X0 + d * dX, y: Y0 + s * dY, wx: (d + s) / 2 * P, wy: (s - d) / 2 * P, a: (d + s) / 2, b: (s - d) / 2 }));
    cv.width = W * dpr; cv.height = H * dpr; cv.style.height = o.style.height = H + 'px'; prepareBlocks(); prepareGround(); traffic(); return true }
  const isNight = () => { const q = new URLSearchParams(location.search).get('night'); if (q !== null) return q === '1'; const h = new Date().getHours(); return h < 7 || h >= 18 };
  function bounds() { let a = 1e9, c = -1e9, e = 1e9, f = -1e9; for (const [x, y] of [[0, 0], [W, 0], [0, H], [W, H]]) { const u = (x - X0) / (C * S), v = (y - Y0) / (.5 * S), i = (u + v) / 2, j = (v - u) / 2; a = Math.min(a, i); c = Math.max(c, i); e = Math.min(e, j); f = Math.max(f, j) } return [a, c, e, f] }
  let TILES = [];
  function prepareGround() {
    ground = document.createElement('canvas'); ground.width = cv.width; ground.height = cv.height; const g = ground.getContext('2d'); g.scale(dpr, dpr); const o = pen(g, X0, Y0), [a, c, e, f] = bounds(); g.fillStyle = b(earth().street); g.fillRect(0, 0, W, H); TILES = [];
    for (let i = Math.floor(a / P) - 1; i <= Math.ceil(c / P) + 1; i++) for (let j = Math.floor(e / P) - 1; j <= Math.ceil(f / P) + 1; j++) { const x = i * P, y = j * P, [sx, sy] = o.p(x, y); if (sx < -P * S || sx > W + P * S || sy < -P * S * .7 || sy > H + P * S * .9) continue; const m = spots.findIndex(m => m.a === i && m.b === j), r = seeded(hash(i + ',' + j)), kv = (z, bo) => o.q(b(bo), [x - z, y - z], [x + z, y - z], [x + z, y + z], [x - z, y + z]);
      kv(11, earth().pavement); kv(9.6, earth().lots[r() * 3 | 0]); TH?.pavement(o, x, y, r, m >= 0); const bl = b(earth().marks); for (let k = -8; k < 9; k += 3.4) { o.lin(bl, .13, [x + 13, y + k, 0], [x + 13, y + k + 1.6, 0]); o.lin(bl, .13, [x + k, y + 13, 0], [x + k + 1.6, y + 13, 0]) } for (let k = -1.4; k <= 1.5; k += .7) { o.lin(bl, .22, [x + 13 + k, y + 9.6, 0], [x + 13 + k, y + 10.8, 0]); o.lin(bl, .22, [x + 9.6, y + 13 + k, 0], [x + 10.8, y + 13 + k, 0]) }
      TILES.push({ x, y, m, v: r() * blocks.length | 0, away: Math.max(0, 12 * S - sx, sx - W + 12 * S) + Math.max(0, 13 * S - sy, sy - Math.min(H, innerHeight - cv.getBoundingClientRect().top - scrollY) + 5 * S), sy }) }
    if (TH) TILES.filter(t => t.m < 0).sort((a, c) => a.away - c.away || a.sy - c.sy).forEach((t, i) => t.v = i % blocks.length) }                    // the sights go where they are seen best
  function traffic() {
    const [a, c, e, f] = bounds(), r = seeded(42), BO = TH ? TH.traffic : ['#c4553c', '#efe6d4', '#3f7f80', '#d6a13a', '#5a6fa8', '#8fa3a8', '#2f3b40'], WEAR = TH ? TH.people : BO; cars = []; people = [];
    const lane = (axis, l, od, dd) => { for (const sm of [1, -1]) for (let p = od + r() * 14; p < dd; p += 15 + r() * 30) { const t = r(), kind = t < .72 ? 0 : t < .9 ? 1 : 2; cars.push({ axis, l, sm, p, od, dd, kind, v: 0, m: (4.5 + r() * 2.5) * (TH ? TH.speed : 1), bo: kind === 2 ? '#e2a92f' : BO[r() * BO.length | 0] }) } };
    for (let k = Math.floor(e / P); k <= Math.ceil(f / P); k++) lane('x', k * P + 13, a - 8, c + 8); for (let k = Math.floor(a / P); k <= Math.ceil(c / P); k++) lane('y', k * P + 13, e - 8, f + 8);
    const seen = cars.filter(k => { const n = (k.dd - k.od) / 1; return n > 0 }); cars = seen.slice(0, 260);
    for (const s of TILES) { const pr = s.m >= 0 && stories[s.m], n = pr ? (pr.publication?.visibility === 'public' ? 9 : 4) : 2; for (let k = 0; k < n; k++) people.push({ bx: s.x, by: s.y, p: r() * 84, v: (r() < .5 ? -1 : 1) * (.8 + r() * .7), f: r() * 6, b: WEAR[r() * WEAR.length | 0], k: ['#e9b994', '#8a5a3c', '#d9a07a', '#f0c6a4'][r() * 4 | 0], x: 0, y: 0 }) } }
  const mod = (a, n) => (a % n + n) % n;
  function advance(dt) {
    const f = T % 13, green = { x: f < 5.4, y: f > 6.5 && f < 11.9 };
    for (const k of cars) { let c = k.m; const doR = mod((Math.ceil((k.p * k.sm - 13 * k.sm) / P) * P + 13 * k.sm) - k.p * k.sm, P), d = doR; if (!green[k.axis] && d > 3.4 && d < 6.2) c = 0; for (const q of cars) if (q !== k && q.axis === k.axis && q.l === k.l && q.sm === k.sm) { const r = (q.p - k.p) * k.sm; if (r > 0 && r < 5.6) c = Math.min(c, r < 4.6 ? 0 : q.v) } k.v += (c - k.v) * Math.min(1, dt * 4); k.p += k.v * k.sm * dt; if (k.p > k.dd) k.p = k.od; if (k.p < k.od) k.p = k.dd }
    for (const c of people) { c.p = mod(c.p + c.v * dt, 82); const s = c.p / 20.5 | 0, u = c.p % 20.5 - 10.25, h = 10.25; [c.x, c.y] = s === 0 ? [c.bx + u, c.by - h] : s === 1 ? [c.bx + h, c.by + u] : s === 2 ? [c.bx - u, c.by + h] : [c.bx - h, c.by - u] } }
  function draw() {
    if (!ground || !cv.width) return; const g = cx, r = cv.getBoundingClientRect(), g0 = Math.max(0, -r.top), g1 = Math.min(H, innerHeight - r.top); if (g1 <= g0) return; g.setTransform(dpr, 0, 0, dpr, 0, 0); g.save(); g.beginPath(); g.rect(0, g0, W, g1 - g0); g.clip(); g.drawImage(ground, 0, 0, W, H);
    const o = pen(g, X0, Y0), L = [], visible = (x, y, u) => { const sx = X0 + (x - y) * C * S, sy = Y0 + (x + y) * .5 * S; return sx > -u * S && sx < W + u * S && sy > g0 - u * S * .7 && sy < g1 + u * S * 1.1 };
    for (const s of TILES) if (visible(s.x, s.y, 22)) L.push([s.x + s.y, () => { const p = s.m >= 0 && stories[s.m]; if (p) company(o, s.x, s.y, p, s.m); else if (s.m >= 0) buildingSite(o, s.x, s.y); else { const z = blocks[s.v], [a, d] = o.p(s.x, s.y); g.drawImage(z.c, a - z.ox, d - z.oy, z.w, z.h); z.live?.(o, s.x, s.y) } }]);
    for (const k of cars) { const x = k.axis === 'x' ? k.p : k.l - k.sm, y = k.axis === 'x' ? k.l + k.sm : k.p; if (visible(x, y, 4)) L.push([x + y, () => TH?.vehicle(o, k, x, y) || car(o, x, y, k.axis, k.bo, k.kind, k.sm)]) }
    for (const c of people) if (visible(c.x, c.y, 2)) L.push([c.x + c.y, () => person(o, c)]);
    L.sort((a, c) => a[0] - c[0]); for (const l of L) l[1](); sky(g); g.restore() }
  function sky(g) {
    const only = TH?.sky?.(g, { W, H, S }), has = k => !only || only.includes(k);
    if (has('balloon')) { const d = W + 500, bx = (T * 14 + W * .55) % d - 200, by = 120 + Math.sin(T * .5) * 10 + H * .12, v = 2.7 * S; g.save(); g.translate(bx, by);                            // airship
    g.fillStyle = night ? '#0003' : '#1f34301f'; g.beginPath(); g.ellipse(v * 1.6, v * 5, v * .8, v * .4, 0, 0, 7); g.fill(); const tr = TH?.balloon || ['#c4553c', '#efe6d4', '#e2a92f', '#efe6d4', '#2f7f86'];
    g.save(); g.beginPath(); g.moveTo(-v * .32, v * 1.25); g.bezierCurveTo(-v * 1.5, v * .1, -v * 1.05, -v * 1.05, 0, -v * 1.05); g.bezierCurveTo(v * 1.05, -v * 1.05, v * 1.5, v * .1, v * .32, v * 1.25); g.closePath(); g.clip(); tr.forEach((t, i) => { g.fillStyle = b(t, 1, night && i % 2 === 0); g.fillRect(-v * 1.25 + i * v * .5, -v * 1.2, v * .51, v * 2.6) }); g.fillStyle = '#ffffff22'; g.beginPath(); g.ellipse(-v * .4, -v * .4, v * .35, v * .6, .4, 0, 7); g.fill(); g.restore();
    g.strokeStyle = b('#5b4a38'); g.lineWidth = 1.2; g.beginPath(); g.moveTo(-v * .28, v * 1.25); g.lineTo(-v * .2, v * 1.7); g.moveTo(v * .28, v * 1.25); g.lineTo(v * .2, v * 1.7); g.stroke(); g.fillStyle = b('#8a5f3a'); g.fillRect(-v * .24, v * 1.68, v * .48, v * .36); g.restore() }
    g.strokeStyle = night ? '#c8d4e2' : '#38464a'; g.lineWidth = 1.6; for (let i = 0; i < 6; i++) { const x = W + 80 - (T * 34 + i * 23) % (W + 700), y = 200 + H * .2 + (i % 3) * 13 + i * 5 + Math.sin(T + i) * 5, k = Math.sin(T * 9 + i) * 3.5; g.beginPath(); g.moveTo(x - 6, y - k); g.quadraticCurveTo(x - 2, y - 2, x, y); g.quadraticCurveTo(x + 2, y - 2, x + 6, y - k); g.stroke() }
    if (!night && has('clouds')) for (let i = 0; i < 3; i++) { const x = (T * (7 + i * 2) + i * W * .45) % (W + 500) - 250, y = (i * .37 + .06) * H; g.fillStyle = '#ffffff5c'; for (const [a, c, r] of [[0, 0, 34], [36, 7, 26], [-36, 8, 24], [10, -14, 24]]) { g.beginPath(); g.ellipse(x + a, y + c, r, r * .55, 0, 0, 7); g.fill() } } }
  const ALL = THEMES({ b, house, tower, car, get night() { return night }, get T() { return T }, get S() { return S } });
  function step(t) { if (!working) return; requestAnimationFrame(step); if (t - pre < 32) return; const dt = Math.min(.1, (t - pre) / 1000); pre = t; T += dt; advance(dt); draw() }
  return {
    // P: stories from the server; returns the places (in pixels) of the stories, the last one is the empty lot
    mount(surface, drawings, P2, newPending) { const nov = !cv; cv = surface; cx = cv.getContext('2d'); stories = P2; waiting = newPending; if (nov) { CR = drawings; prepareRooms(); addEventListener('resize', () => { if (working && arrange()) { if (still.matches) draw(); dispatchEvent(new Event('city')) } }) }
      const pr = arrange(); if (!working) { working = true; pre = performance.now(); if (!T) for (let i = 0; i < 90; i++) { T += .05; advance(.05) } if (!still.matches) requestAnimationFrame(step) } if (still.matches) draw(); return { spots, S, changed: pr } },
    themes: Object.keys(ALL), theme(name) { theme = name in ALL ? name : 'anywood'; TH = ALL[theme]; if (cv && working && arrange()) { draw(); dispatchEvent(new Event('city')) } return TH?.page || null },
    stop() { working = false }, crane(i) { hr = i; if (still.matches) draw() }, demolish(name) { demolition = name ? { name, t: performance.now() } : null; return still.matches || document.hidden ? 0 : 2150 }, highlight(i) { hov = i; if (still.matches) draw() },
    agent(i, x, y) { const m = spots[i], s = stories[i]; if (!m || !s) return null; const o = pen(cx, X0, Y0).p(m.wx - ZX / 2, m.wy + CY + ZY / 2, ZH), u = (x - o[0]) / (C * S), v = (y - o[1] - u * .5 * S) / S; return u < 0 || u >= 12 || v < 0 || v >= ZH ? null : s.agents[(v / 3.2 | 0) * 4 + (u / 3 | 0)] || null } } })();
