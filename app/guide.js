// The guide: lights up one part of the screen at a time and says what it is for. It has two parts, the home screen and the studio of a story.
// A step: where (selectors that are lit up together; the first visible group is used), title, text, needed (skip the step when nothing is visible).
const Guide = (() => {
  const HOME = () => [
    { title: _t('Welcome to Anywood'), text: _t('A team of agents makes 3D videos from your ideas, and you decide on the important steps. This guide takes about a minute.') },
    { where: ['.storycard:not(.newstory):first-child, .storycard:not(.newstory):first-child .in'], needed: true, title: _t('Every story is a company'), text: _t('Click a building to open the studio of that story. A yellow question mark above it means that an agent needs your decision.') },
    { where: ['#newButton'], title: _t('Start a new story'), text: _t('Choose the type, shape, length, look and genre, and whether it is for adults. You can leave the idea empty and the team will come up with one.') },
    { where: ['.switchbox'], title: _t('How often they ask you'), text: _t('When this is off, agents wait for your decision before important steps. When it is on, they decide on story and look themselves. They always ask before publishing or replying to viewers.') },
    { where: ['.craneButton:first-child'], needed: true, title: _t('Delete a story'), text: _t('Click the red crane next to a building. The app asks you to confirm, and then offers to restore the story.') },
    { where: ['#langSelect, #themeSelect'], title: _t('Language and city look'), text: _t('Change them whenever you like. Your stories stay the same.') },
    { title: _t('Keep your chat with Claude open'), text: _t('The agents work from that chat, and this app shows what they do. If nothing moves for a few minutes, write “continue” there.') }];
  const STUDIO = () => [
    { where: ['#building'], title: _t('Every room is one agent'), text: _t('The light is on while an agent works. Click a room to see what that agent is doing.') },
    { where: ['.work'], title: _t('Every step, live'), text: _t('Here is every file the agent opens, every edit and every command. Click a row with an arrow to see the details.') },
    { where: ['#callout'], title: _t('When they need your decision'), text: _t('A yellow bar with the question appears above the building. Look at the story or the video, then click an answer or write your own.') },
    { where: ['#pf', '.work'], title: _t('Write to any agent'), text: _t('Click a room, then write what to change. Claude passes the message on to that agent.') + (D.sample ? ' ' + _t('The message box is hidden in the sample story.') : '') },
    { where: ['#screenBox, #progressBox'], title: _t('Picture and finished video'), text: _t('You see the latest frame while the video is being rendered. When the video is finished, you can play it here.') },
    { where: ['#ep, #docs'], title: _t('Episodes and documents'), text: _t('Choose an episode here, and open its script, shooting plan and quality check.') },
    { where: ['#nextRule'], needed: true, title: _t('When the next episode starts'), text: _t('Work on the next episode can start on its own, after a number of votes or some time since publishing. You can turn both off.') },
    { where: ['#ytb'], title: _t('YouTube is optional'), text: _t('Connect a channel and the team gets an agent for publishing, votes and comments. Nothing is published until you approve it.') },
    { title: _t('That is all'), text: _t('You can open this guide again at any time with the Guide button at the top.') }];

  const box = $('guide'), hole = $('guideHole'), card = $('guideCard'), next = $('guideNext'), back = $('guideBack');
  let steps = [], i = 0, home = true, goOn = false, frame = 0;
  const parts = s => { for (const w of s.where || []) { const r = [...document.querySelectorAll(w)].filter(x => x.getClientRects().length && getComputedStyle(x).visibility !== 'hidden'); if (r.length) return r } return [] };
  const around = L => { const r = L.map(x => x.getBoundingClientRect()); return { l: Math.min(...r.map(q => q.left)), t: Math.min(...r.map(q => q.top)), r: Math.max(...r.map(q => q.right)), b: Math.max(...r.map(q => q.bottom)) } };
  const clamp = (v, a, b) => Math.max(a, Math.min(v, b));

  // the page redraws itself while the guide is open, so the light follows the part of the screen it belongs to
  function place() {
    const L = parts(steps[i]), W = document.documentElement.clientWidth, H = innerHeight, w = card.offsetWidth, h = card.offsetHeight, G = 14; let x = (W - w) / 2, y = (H - h) / 2, q = 'left:50%;top:50%;width:0;height:0;border-color:transparent';
    if (L.length) {
      const r = around(L), l = clamp(r.l - 7, 4, W - 4), t = clamp(r.t - 7, 4, H - 4), e = clamp(r.r + 7, 4, W - 4), b = clamp(r.b + 7, 4, H - 4); q = `left:${l}px;top:${t}px;width:${e - l}px;height:${b - t}px`;
      x = clamp((l + e - w) / 2, G, W - w - G); y = clamp((t + b - h) / 2, G, H - h - G);
      if (b + G + h <= H) y = b + G; else if (t - G - h >= 0) y = t - G - h; else if (e + G + w <= W) x = e + G; else if (l - G - w >= 0) x = l - G - w; else { x = W - w - G; y = H - h - G } }
    if (hole.style.cssText !== q && hole.dataset.q !== q) hole.style.cssText = hole.dataset.q = q;
    const c = `left:${Math.round(x)}px;top:${Math.round(y)}px`; if (card.dataset.q !== c) card.style.cssText = card.dataset.q = c }

  const follow = () => { cancelAnimationFrame(frame); if (box.open) { place(); frame = requestAnimationFrame(follow) } };

  function show(k) {
    i = k; const s = steps[i], L = parts(s), last = i === steps.length - 1;
    $('guideTitle').textContent = s.title; $('guideText').textContent = s.text; $('guideCount').textContent = _t('{0} of {1}', [i + 1, steps.length]);
    back.hidden = !i; $('guideStudio').hidden = !(last && home && D?.home?.length); next.textContent = last ? _t('Finish') : _t('Next');
    if (L.length) { const r = around(L); scrollTo(0, scrollY + r.t - Math.max(20, (innerHeight - (r.b - r.t) - card.offsetHeight - 28) / 2)) } else scrollTo(0, 0);
    follow() }

  function open() {
    if (!D || box.open) return; goOn = false; home = !!D.home; steps = (home ? HOME() : STUDIO()).filter(s => !s.needed || parts(s).length);
    localStorage.setItem('guide', '1'); box.showModal(); show(0); next.focus() }
  const close = () => { box.close(); scrollTo(0, 0) };

  next.onclick = () => i < steps.length - 1 ? show(i + 1) : close();
  back.onclick = () => { show(i - 1); next.focus() };
  $('guideClose').onclick = close; $('guideButton').onclick = open;
  $('guideStudio').onclick = () => { const s = D.home.find(x => x.name === 'sample') || D.home[0]; close(); goOn = true; location.hash = '#/' + encodeURIComponent(s.name) };
  box.onkeydown = x => { if (x.key === 'ArrowRight' && i < steps.length - 1) show(i + 1); if (x.key === 'ArrowLeft' && i) { show(i - 1); if (back.hidden) next.focus() } };

  // opens by itself once, for someone who has no stories yet; after "See the studio" it goes on when the studio is drawn
  setInterval(() => {
    if (!D || document.querySelector('dialog[open]')) return;
    if (goOn) { if (!D.home) open(); return }
    if (D.home && !localStorage.getItem('guide') && D.home.every(s => s.name === 'sample')) open() }, 300);
  return { open } })();
