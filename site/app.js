// The page for the models. Pictures first; a 3D model is fetched only when somebody asks for it. No account, no cookies, nothing sent anywhere.
import { search, order, size, weight } from './find.js';

const $ = (id) => document.getElementById(id);
const root = document.documentElement;
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const book = await (await fetch('models.json')).json();
const M = book.models, G = book.groups;                       // model: {n name, t title, g group, z size, k triangles, b glb bytes, c zip bytes, w other words, m moves}
const byName = new Map(M.map((m) => [m.n, m]));
const thumb = (n) => 't/' + n + '.webp';
const make = (tag, set = {}, ...inside) => { const e = Object.assign(document.createElement(tag), set); e.append(...inside); return e; };

/* ---------- day and evening ---------- */
const light = $('light'), look = $('look');
function showLight() {
  const dusk = root.dataset.light === 'dusk';
  light.setAttribute('aria-pressed', dusk);
  light.setAttribute('aria-label', 'Evening');
}
light.addEventListener('click', () => {
  root.dataset.light = root.dataset.light === 'dusk' ? 'day' : 'dusk';
  try { localStorage.setItem('light', root.dataset.light); } catch { /* private window */ }
  showLight();
});
showLight();

/* ---------- links that depend on where the page lives ---------- */
for (const a of document.querySelectorAll('[data-repo]')) a.href = book.repo;
for (const a of document.querySelectorAll('[data-issues]')) a.href = book.repo + '/issues';
for (const a of document.querySelectorAll('[data-licence]')) a.href = book.repo + '/blob/main/LICENSE.md';
for (const a of document.querySelectorAll('[data-all]')) {
  a.href = book.release + book.all.file;
  a.append(' (' + weight(book.all.bytes) + ')');
}

/* ---------- the list ---------- */
const STEP = 36;
let group = -1, shown = STEP, found = [];
const find = $('find'), grid = $('grid'), more = $('more');

const tile = (picture, word, count) => make('button', { type: 'button' }, make('img', { src: picture, alt: '', width: 400, height: 200, loading: 'lazy', decoding: 'async' }), make('b', { textContent: word }), make('span', { textContent: count }));
const chips = [tile('pictures/kind_all.webp', 'Everything', M.length), ...G.map((g) => tile('pictures/kind_' + g.key + '.webp', g.short, g.count))];
chips.forEach((c, i) => c.addEventListener('click', () => {
  group = i - 1; shown = STEP; list();
  if ($('count').getBoundingClientRect().top > innerHeight * 0.75) $('count').scrollIntoView({ block: 'center' });
}));
$('groups').append(...chips);

function card(m) {
  const b = make('button', { type: 'button' },
    make('img', { src: thumb(m.n), alt: '', width: 450, height: 375, loading: 'lazy', decoding: 'async' }), make('b', { textContent: m.t }));
  b.style.setProperty('--h', G[m.g].hue);
  b.addEventListener('click', () => open(m.n));
  return make('li', {}, b);
}

function list(keep = 0) {
  chips.forEach((c, i) => c.setAttribute('aria-pressed', i - 1 === group));
  const words = find.value.trim();
  found = words ? search(M, G, words).filter((m) => group < 0 || m.g === group) : group < 0 ? order(M, book.first) : M.filter((m) => m.g === group);
  const upto = group >= 0 && !words ? found.length : Math.min(shown, found.length);
  if (!keep) grid.replaceChildren();
  grid.append(...found.slice(keep, upto).map(card));
  const where = group < 0 ? '' : ' in ' + G[group].title;
  $('count').textContent = found.length ? (upto < found.length ? 'Showing ' + upto + ' of ' + found.length : found.length + (found.length === 1 ? ' model' : ' models')) + (words ? ' for “' + words + '”' : '') + where
    : 'Nothing found for “' + words + '”' + where + '. Try another word, or choose All.';
  more.hidden = upto >= found.length;
  more.textContent = 'Show ' + Math.min(STEP * 2, found.length - upto) + ' more';
  const zip = $('groupzip');
  zip.hidden = group < 0;
  if (group >= 0) {
    zip.href = book.release + G[group].file;
    zip.textContent = 'Download all ' + G[group].count + ' (' + G[group].short + ', ' + weight(G[group].bytes) + ')';
  }
}
more.addEventListener('click', () => { const had = grid.children.length; shown = had + STEP * 2; list(had); grid.children[had]?.firstChild.focus({ preventScroll: true }); });
let wait = 0;
find.addEventListener('input', () => { clearTimeout(wait); wait = setTimeout(() => { shown = STEP; list(); }, 120); });
$('findform').addEventListener('submit', (e) => { e.preventDefault(); clearTimeout(wait); shown = STEP; list(); find.blur(); });
list();

/* ---------- the street: every thing in the picture can be touched ---------- */
const canvas = $('touch'), pen = canvas.getContext('2d'), tag = $('tag');
const tall = matchMedia('(max-aspect-ratio: 1/1)');
let map = null;
async function street() {
  const which = tall.matches ? 'tall' : 'wide', now = book.street[which];
  if (!now) return;
  map = null;
  const image = new Image();
  image.src = 'pictures/' + which + '-ids.png';
  await image.decode();
  const [w, h] = [image.naturalWidth, image.naturalHeight];
  const board = make('canvas', { width: w, height: h }), b = board.getContext('2d', { willReadFrequently: true });
  b.drawImage(image, 0, 0);
  const px = b.getImageData(0, 0, w, h).data, ids = new Uint8Array(w * h), boxes = now.map(() => [w, h, 0, 0]);
  for (let i = 0; i < ids.length; i++) {
    const k = ids[i] = px[i * 4];
    if (!k || !boxes[k - 1]) continue;
    const x = i % w, y = (i / w) | 0, box = boxes[k - 1];
    if (x < box[0]) box[0] = x; if (x > box[2]) box[2] = x; if (y < box[1]) box[1] = y; if (y > box[3]) box[3] = y;
  }
  canvas.width = w; canvas.height = h;
  map = { w, h, ids, boxes, names: now };
}
let lit = 0;
function edge(k) {                                             // a white line round the thing, found from its own shape
  if (k === lit) return;
  lit = k;
  pen.clearRect(0, 0, canvas.width, canvas.height);
  tag.hidden = !k;
  if (!k) return;
  const { w, h, ids, boxes, names } = map, [x0, y0, x1, y1] = boxes[k - 1];
  const a = Math.max(0, x0 - 3), c = Math.max(0, y0 - 3), W = Math.min(w, x1 + 4) - a, H = Math.min(h, y1 + 4) - c;
  const out = pen.createImageData(W, H);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const X = x + a, Y = y + c;
    if (ids[Y * w + X] === k) continue;
    let near = false;
    for (let j = -2; j <= 2 && !near; j++) for (let i = -2; i <= 2; i++) {
      if (i * i + j * j > 5 || X + i < 0 || X + i >= w || Y + j < 0 || Y + j >= h) continue;
      if (ids[(Y + j) * w + X + i] === k) { near = true; break; }
    }
    if (near) { const p = (y * W + x) * 4; out.data[p] = out.data[p + 1] = out.data[p + 2] = out.data[p + 3] = 255; }
  }
  pen.putImageData(out, a, c);
  label(names[k - 1], (x0 + x1) / 2 / w, y0 / h);
}
function label(name, x, y) {
  tag.textContent = byName.get(name).t;
  tag.style.left = Math.min(0.93, Math.max(0.07, x)) * 100 + '%';
  tag.style.top = y * 100 + '%';
  tag.hidden = false;
}
let live = null, held = null, offer = null;                      // offer: whoever says “Pick me!”, and where

function passing(e, reach = 3) {                               // somebody or something that moves
  if (!live) return null;
  const r = canvas.getBoundingClientRect();
  return live.at((e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height, reach);
}
function at(e, exact = false) {                                // what lies under the finger, or just beside it
  if (!map) return 0;
  const r = canvas.getBoundingClientRect(), x = Math.round(((e.clientX - r.left) / r.width) * map.w), y = Math.round(((e.clientY - r.top) / r.height) * map.h);
  const reach = exact ? 0 : e.pointerType === 'mouse' ? 2 : Math.round((14 / r.width) * map.w);
  for (let d = 0; d <= reach; d += 2) for (let s = 0; s < (d ? 12 : 1); s++) {
    const X = Math.round(x + Math.cos(s * 0.5236) * d), Y = Math.round(y + Math.sin(s * 0.5236) * d);
    const k = X >= 0 && X < map.w && Y >= 0 && Y < map.h ? map.ids[Y * map.w + X] : 0;
    if (k) return k;
  }
  return 0;
}
canvas.addEventListener('pointermove', (e) => {
  if (e.pointerType !== 'mouse') return;
  held = passing(e);
  live?.hot(held);
  const k = held ? 0 : at(e);
  edge(k);
  if (held) label(held.name, ...live.spot(held));
  if (!held && !k) tag.hidden = true;
  canvas.style.cursor = held || k ? 'pointer' : '';
});
canvas.addEventListener('pointerleave', () => { held = null; live?.hot(null); edge(0); tag.hidden = true; });
canvas.addEventListener('click', (e) => { let m = offer && offer.near(e) ? offer : passing(e); if (!m && e.pointerType !== 'mouse' && !at(e, true)) m = passing(e, 24); const k = m ? 0 : at(e); if (m) open(m.name); else if (k) { edge(k); open(map.names[k - 1]); } });
street().catch(() => { map = null; });
tall.addEventListener('change', () => { edge(0); street().catch(() => { map = null; }); });

/* ---------- the street comes alive, once the page itself is there ---------- */
const net = navigator.connection || {}, thrifty = net.saveData || /2g/.test(net.effectiveType || '');
async function wakeStreet() {
  if (calm || thrifty) return;
  live?.stop();
  live = null;
  $('street').classList.remove('alive');
  const view = tall.matches ? 'tall' : 'wide', about = await (await fetch('street.json')).json();
  if (!about.movers.length) return;
  const dusk = () => (root.dataset.light === 'dusk' ? 'dusk' : 'day'), back = $('back0');
  const ground = async () => { back.src = 'pictures/' + view + '-back-' + dusk() + '.webp'; await back.decode(); };
  await ground();
  live = await (await import('./alive.js')).alive({ canvas: $('walkers'), about, view, light: dusk, slow: (navigator.hardwareConcurrency || 8) <= 4 || tall.matches, back: () => $('street').classList.add('alive') });
  live.view = view;
  live.turn = async () => { await Promise.all([ground(), live.light()]); };
  watch.observe($('street'));
  invite();
}
/* Nobody knows that a picture can be touched: for a few seconds the taxi driver who waves says so, until somebody touches or points at anything. */
let met = false;
function invite() {
  if (met) return;
  const stop = () => { if (met) return; met = true; setTimeout(() => { offer = null; }, 700); clearInterval(beat); live?.hot(null); if (!held && !lit) tag.hidden = true; for (const w of ['pointerdown', 'pointermove', 'keydown']) removeEventListener(w, stop, true); };
  let left = 110;
  const beat = setInterval(() => {
    const one = live?.who('driver');
    if (!one || !left--) return stop();
    if (!seen) return;
    live.hot(one);
    label(one.name, ...live.spot(one));
    tag.textContent = 'Pick me!';
    const t = tag.getBoundingClientRect();                     // a car may drive in front: a touch on the words or on the person still means the person
    offer = { name: one.name, near: (e) => e.clientX > t.left - 6 && e.clientX < t.right + 6 && e.clientY > t.top - 6 && e.clientY < t.bottom + 60 };
  }, 80);
  for (const w of ['pointerdown', 'pointermove', 'keydown']) addEventListener(w, stop, true);
}
let seen = false;
const watch = new IntersectionObserver((rows) => { seen = rows[0].isIntersecting; moveOrRest(); });
const moveOrRest = () => { if (live) { if (seen && !document.hidden && !look.open) live.go(); else live.stop(); } };
document.addEventListener('visibilitychange', moveOrRest);
light.addEventListener('click', () => live?.turn());
const later = window.requestIdleCallback || ((f) => setTimeout(f, 600));
const rouse = () => later(() => wakeStreet().catch(() => { $('street').classList.remove('alive'); }));
if (document.readyState === 'complete') rouse(); else addEventListener('load', rouse, { once: true });
tall.addEventListener('change', rouse);

const inStreet = [...new Set(book.street.strip || [])];
$('instreet').append(...inStreet.map((n) => {
  const b = make('button', { type: 'button', title: byName.get(n).t }, make('img', { src: thumb(n), alt: byName.get(n).t, width: 450, height: 375, loading: 'lazy' }));
  b.addEventListener('click', () => open(n));
  return make('li', {}, b);
}));

/* ---------- one model, close by ---------- */
const stage = $('stage'), waiting = $('wait');
const MOVES = { idle: 'Stand', walk: 'Walk', run: 'Run', sit: 'Sit', wave: 'Wave' };
let viewer = null, starting = null, now = '', from = null;

function open(name) {
  if (!byName.has(name)) return;
  const had = look.open;
  history[had ? 'replaceState' : 'pushState']({ model: name }, '', '#model=' + name);
  if (!had) from = document.activeElement;
  sync();
}
function shut() {
  if (history.state?.model) history.back();
  else { history.replaceState(null, '', location.pathname + location.search); sync(); }
}
function sync() {                                              // the address decides what is open, so Back and shared links work
  const name = /^#model=([a-z0-9_]+)$/.exec(location.hash)?.[1];
  if (name && byName.has(name)) return name === now ? undefined : show(byName.get(name));
  if (!look.open) return;
  look.close();
  root.style.overflow = '';
  viewer?.stop();
  moveOrRest();
  now = '';
  edge(0);
  const again = from;
  again?.focus?.({ preventScroll: true });
  setTimeout(() => { if (document.activeElement === document.body && !look.open) again?.focus?.({ preventScroll: true }); }, 80);   // Back to an address with a # takes the keyboard's place away
}
async function show(m) {
  now = m.n;
  fetchViewer();
  stage.style.setProperty('--h', G[m.g].hue);
  stage.classList.remove('on');
  $('lookpic').src = thumb(m.n);
  $('lookname').textContent = m.t;
  $('lookfacts').textContent = size(m.z) + '. ' + m.k.toLocaleString('en-ZA') + ' triangles.';
  $('glb').href = 'm/' + m.n + '.glb';
  $('glb').textContent = 'Download GLB (' + weight(m.b) + ')';
  $('zip').href = 'z/' + m.n + '.zip';
  $('zip').textContent = 'FBX, OBJ and drawing (' + weight(m.c) + ')';
  const poses = $('poses');
  poses.hidden = !m.m;
  if (m.m) {
    poses.replaceChildren(...Object.entries(MOVES).map(([k, word]) => {
      const b = make('button', { type: 'button', textContent: word });
      b.setAttribute('aria-pressed', k === 'wave');
      b.addEventListener('click', () => { for (const o of poses.children) o.setAttribute('aria-pressed', o === b); viewer?.move(k); });
      return b;
    }));
  }
  if (!look.open) { look.showModal(); root.style.overflow = 'hidden'; moveOrRest(); }
  waiting.textContent = 'Getting the 3D model';
  try {
    starting = starting || import('./viewer.js').then((v) => v.start($('view'), calm));      // once, also when two events ask at the same time
    viewer = await starting;
    if (now !== m.n) return;
    await viewer.show('m/' + m.n + '.glb', m.m ? 'wave' : null);
    if (now !== m.n) return;
    stage.classList.add('on');
    waiting.textContent = 'Drag to turn it round';
    setTimeout(() => { if (now === m.n) waiting.textContent = ''; }, 3500);
  } catch (e) {
    if (now === m.n) waiting.textContent = viewer ? 'The 3D model did not load. The download still works.' : 'This browser cannot draw 3D. The download still works.';
  }
}
/* The 3D program comes in seven files. Ask for all at once, as soon as a finger or pointer goes down on something that opens a model. */
const PARTS = ['viewer.js', ...['three.module.min.js', 'three.core.min.js', 'GLTFLoader.js', 'OrbitControls.js', 'BufferGeometryUtils.js', 'SkeletonUtils.js'].map((f) => 'lib/' + f)];
let asked = false;
function fetchViewer() {
  if (asked) return;
  asked = true;
  document.head.append(...PARTS.map((href) => make('link', { rel: 'modulepreload', href })));
}
for (const part of [grid, canvas, $('instreet')]) part.addEventListener('pointerdown', fetchViewer, { passive: true });

const step = (by) => { const row = found.some((m) => m.n === now) ? found : M, i = row.findIndex((m) => m.n === now); open(row[(i + by + row.length) % row.length].n); };
$('next').addEventListener('click', () => step(1));
$('back').addEventListener('click', () => step(-1));
$('shut').addEventListener('click', shut);
look.addEventListener('cancel', (e) => { e.preventDefault(); shut(); });
look.addEventListener('click', (e) => { if (e.target === look) shut(); });
look.querySelector('[data-shut]').addEventListener('click', (e) => {
  e.preventDefault();
  from = null;
  shut();
  setTimeout(() => {                                           // after Back the browser first puts the page where it was: go on from there
    const head = $('lh');
    head.tabIndex = -1;
    head.focus({ preventScroll: true });
    $('licence').scrollIntoView({ behavior: 'instant' });
  }, 180);
});
addEventListener('popstate', sync);
addEventListener('hashchange', sync);
sync();

/* ---------- how to use: tabs made from plain sections ---------- */
const panels = [...document.querySelectorAll('#panels>.panel')], tabs = panels.map((p, i) => {
  const t = make('button', { type: 'button', id: 'tab-' + i, textContent: p.dataset.name });
  p.id = 'panel-' + i;
  t.setAttribute('role', 'tab'); t.setAttribute('aria-controls', p.id);
  p.setAttribute('role', 'tabpanel'); p.setAttribute('aria-labelledby', t.id);
  t.addEventListener('click', () => pick(i));
  t.addEventListener('keydown', (e) => {
    const by = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (by) { e.preventDefault(); pick((i + by + tabs.length) % tabs.length); tabs[(i + by + tabs.length) % tabs.length].focus(); }
  });
  return t;
});
function pick(k) { tabs.forEach((t, i) => { t.setAttribute('aria-selected', i === k); t.tabIndex = i === k ? 0 : -1; panels[i].hidden = i !== k; }); }
if (tabs.length) { $('tabs').append(...tabs); pick(0); }

for (const b of document.querySelectorAll('[data-copy]')) {
  const word = b.textContent;
  b.addEventListener('click', async () => {
    const from = b.dataset.copy ? document.querySelector(b.dataset.copy) : b.parentElement.querySelector('code'), text = from.textContent.trim();
    let done = true;
    try { await navigator.clipboard.writeText(text); } catch {
      const pick = getSelection(); pick.selectAllChildren(from);
      done = document.execCommand('copy');
    }
    b.textContent = done ? 'Copied' : 'Press Ctrl and C';
    setTimeout(() => { b.textContent = word; }, 2000);
  });
}

/* ---------- films and examples: shown as soon as there are any in page.json ---------- */
if (book.films?.length) {
  $('film').hidden = false;
  const small = tall.matches || innerWidth < 900 || thrifty;                                 // a phone gets the lighter copy
  const near = new IntersectionObserver((rows) => rows.forEach((r) => { if (r.isIntersecting) { r.target.poster = r.target.dataset.poster; near.unobserve(r.target); } }), { rootMargin: '600px' });
  $('filmlist').append(...book.films.map((f) => {
    const v = make('video', { controls: true, preload: 'none', playsInline: true, width: 1280, height: 720 });
    v.dataset.poster = f.poster; near.observe(v);                                          // its picture comes when somebody scrolls near
    v.addEventListener('play', () => { for (const o of $('filmlist').querySelectorAll('video')) if (o !== v) o.pause(); });
    v.setAttribute('aria-label', f.title);
    v.append(make('source', { src: (small && f.small) || f.file, type: 'video/mp4' }));
    if (f.words) v.append(make('track', { kind: 'captions', src: f.words, srclang: 'en', label: 'English' }));
    return make('li', {}, v, make('h3', { textContent: f.title }), make('p', { textContent: [f.say, f.time && f.time + '.'].filter(Boolean).join(' ') }));
  }));
  if (location.hash === '#film') $('film').scrollIntoView({ behavior: 'instant' });         // the link on GitHub, which came before the films were here
}
if (book.made?.length) {
  $('made').hidden = false;
  $('madelist').append(...book.made.map((x) => {
    const head = make('h3', {}, x.link ? make('a', { href: x.link, textContent: x.title }) : x.title);
    const picture = make('img', { src: x.picture, alt: x.alt, width: 800, height: 600, loading: 'lazy' });
    return make('li', {}, x.link ? make('a', { href: x.link, tabIndex: -1 }, picture) : picture, head, make('p', { textContent: x.say }));
  }));
}
root.dataset.ready = '1';
