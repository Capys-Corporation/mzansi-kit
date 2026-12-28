// Build a street. Everything happens in this browser: no account, no server program, nothing sent anywhere.
import * as THREE from './lib/three.module.min.js';
import { GLTFLoader } from './lib/GLTFLoader.js';
import { OrbitControls } from './lib/OrbitControls.js';
import { clone as cloneBody } from './lib/SkeletonUtils.js';
import { cleanStreet, packStreet, unpackStreet, snapPart, snapTile, freeSpot, MOST } from './street.js';

const $ = (id) => document.getElementById(id);
const DEG = Math.PI / 180;
const calm = matchMedia('(prefers-reduced-motion: reduce)');
const book = await (await fetch('things.json')).json();
const T = book.things;
const GROUNDS = { sand: 'Sand', leaf: 'Grass', thatch: 'Dry veld', concrete: 'Paving', charcoal: 'Tar' };

/* ---------- the view ---------- */
const canvas = $('view');
let renderer;
try {
  renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'low-power' });
} catch (e) {
  $('hint').textContent = 'This browser cannot draw 3D. Try a newer browser or another phone or computer.';
  throw e;
}
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.shadowMap.autoUpdate = false;                         // shadows cost as much as the picture: only when something moved
const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xffffff, 60, 620);
const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 1400);
const sky = new THREE.HemisphereLight(0xffffff, 0xffffff, 1);
const sun = new THREE.DirectionalLight(0xffffff, 1);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.03;
scene.add(sky, sun, sun.target);
const floor = new THREE.Mesh(new THREE.CircleGeometry(700, 48).rotateX(-Math.PI / 2), new THREE.MeshLambertMaterial());
floor.position.y = -0.004;
floor.receiveShadow = true;
scene.add(floor);
const LIGHTS = {
  day: { sky: '#cfe3ec', top: '#eaf4fb', low: '#cdb796', hemi: 1.75, sun: '#fff3dc', power: 2.5, from: [-0.55, 1, 0.75] },
  late: { sky: '#f0cda6', top: '#e9c9c4', low: '#8f7a68', hemi: 1.35, sun: '#ffb469', power: 3.0, from: [-1.25, 0.55, 0.8] },
};

let painted;
const inColour = new Promise((done) => { painted = done; });      // on a slow line the models wait for their colours: without them they are black
const colours = new THREE.TextureLoader().load('colours.png', () => { painted(); draw(); }, undefined, () => painted());
colours.flipY = false;
colours.colorSpace = THREE.SRGBColorSpace;
colours.magFilter = THREE.NearestFilter;
const paint = new THREE.MeshLambertMaterial({ map: colours });
const glass = new THREE.MeshLambertMaterial({ map: colours, transparent: true, opacity: 0.22, depthWrite: false });

/* The camera listens after this page does, so a drag that starts on a chosen thing moves the thing instead. */
let drag = null;
canvas.addEventListener('pointerdown', down);
const eye = new OrbitControls(camera, canvas);
eye.maxPolarAngle = 88 * DEG;
eye.minDistance = 1.2;
eye.maxDistance = 160;
eye.screenSpacePanning = false;
eye.addEventListener('change', draw);

/* ---------- models, each fetched once ---------- */
const loader = new GLTFLoader();
const files = new Map();
function model(name) {
  if (!files.has(name)) {
    files.set(name, Promise.all([loader.loadAsync('m/' + name + '.glb'), inColour]).then(([g]) => {
      g.scene.traverse((o) => {
        if (!o.isMesh) return;
        const see = o.material.name === 'glass';
        o.material = see ? glass : paint;
        o.castShadow = !see;
        o.receiveShadow = !see;
        if (o.isSkinnedMesh) o.frustumCulled = false;
      });
      return g;
    }).catch((e) => { files.delete(name); throw e; }));
  }
  return files.get(name);
}

/* ---------- the street ---------- */
let street = { ground: 'sand', light: 'day', items: [] };       // item: {n, x, z, r, y, g, c}
const bodies = new Map();                                       // item -> its object in the scene
let chosen = [];
let pastLine = [], nextLine = [];
let nextGroup = 1;

const boxShape = new THREE.BoxGeometry(1, 1, 1).translate(0, 0.5, 0);
const waitPaint = new THREE.MeshLambertMaterial({ color: '#ffffff', transparent: true, opacity: 0.35, depthWrite: false });

function middle(name) {                                        // wall pieces start at one end, everything else at its middle
  const t = T[name];
  return t.len ? t.len / 2 : 0;
}

function show(item) {
  const body = new THREE.Group();
  body.userData.item = item;
  const wait = new THREE.Mesh(boxShape, waitPaint);
  wait.scale.set(...T[item.n].z);
  wait.position.x = middle(item.n);
  body.add(wait);
  bodies.set(item, body);
  scene.add(body);
  put(item);
  model(item.n).then((g) => {
    if (bodies.get(item) !== body) return;
    const inside = T[item.n].clips ? cloneBody(g.scene) : g.scene.clone();
    body.remove(wait);
    body.add(inside);
    if (T[item.n].clips) {
      body.userData.mixer = new THREE.AnimationMixer(inside);
      body.userData.clips = g.animations;
      pose(item);
    }
    draw();
  }).catch(() => {
    if (bodies.get(item) === body) say('“' + T[item.n].t + '” did not load. Check your internet, then remove it and add it again.');
  });
}

function put(item) {
  const body = bodies.get(item);
  body.position.set(item.x, item.y, item.z);
  body.rotation.y = item.r * DEG;
}

function pose(item) {
  const { mixer, clips } = bodies.get(item).userData;
  if (!mixer) return;
  mixer.stopAllAction();
  const clip = clips.find((c) => c.name === (item.c || 'idle'));
  const action = mixer.clipAction(clip).play();
  action.time = clip.duration * ((street.items.indexOf(item) * 0.37 + 0.1) % 1);
  mixer.update(0);
  draw();
}

function hide(item) {
  scene.remove(bodies.get(item));
  bodies.delete(item);
}

function lay(next) {                                           // show another street in place of this one
  for (const item of [...bodies.keys()]) hide(item);
  street = next;
  nextGroup = 1 + Math.max(0, ...street.items.map((i) => i.g || 0));
  street.items.forEach(show);
  dress();
  choose([]);
}

const copyOf = () => JSON.parse(JSON.stringify(street));
let lastKept = '';
function keep() {                                              // after every change: one step for Undo, and a copy in this browser
  const now = JSON.stringify(street);
  if (now === lastKept) return;
  if (lastKept) pastLine.push(lastKept);
  if (pastLine.length > 100) pastLine.shift();
  nextLine = [];
  lastKept = now;
  remember();
}
function remember() {
  $('undo').disabled = !pastLine.length;
  $('redo').disabled = !nextLine.length;
  try { localStorage.setItem('street', lastKept); } catch { /* private window: the street lives until the page closes */ }
  $('hint').hidden = street.items.length > 0;
}
function step(from, to, word) {
  if (!from.length) return;
  to.push(lastKept);
  lastKept = from.pop();
  lay(JSON.parse(lastKept));
  remember();
  say(word);
}

function dress() {
  const l = LIGHTS[street.light];
  scene.background = new THREE.Color(l.sky);
  scene.fog.color.set(l.sky);
  sky.color.set(l.top);
  sky.groundColor.set(l.low);
  sky.intensity = l.hemi;
  sun.color.set(l.sun);
  sun.intensity = l.power;
  floor.material.color.set(book.colours[street.ground]).lerp(new THREE.Color('#ffffff'), street.ground === 'charcoal' ? 0.05 : 0.18);
  for (const b of document.querySelectorAll('[data-light]')) b.setAttribute('aria-pressed', b.dataset.light === street.light);
  for (const b of $('grounds').children) b.setAttribute('aria-pressed', b.dataset.ground === street.ground);
  draw();
}

/* ---------- choosing ---------- */
const frame = new THREE.Group();
frame.renderOrder = 9;
const framePaint = new THREE.MeshBasicMaterial({ color: '#f5c02e', fog: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
for (let i = 0; i < 4; i++) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), framePaint);
  m.renderOrder = 9;
  frame.add(m);
}
frame.visible = false;
scene.add(frame);

function rim() {                                               // the yellow frame on the ground round what is chosen
  frame.visible = chosen.length > 0;
  if (!chosen.length) return;
  const one = chosen.length === 1 ? chosen[0] : null;
  let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9, y = 1e9;
  for (const item of chosen) {
    const [w, , d] = T[item.n].z, mid = middle(item.n), a = one ? 0 : item.r * DEG;
    for (const [px, pz] of [[mid - w / 2, -d / 2], [mid + w / 2, -d / 2], [mid - w / 2, d / 2], [mid + w / 2, d / 2]]) {
      const wx = (one ? 0 : item.x) + px * Math.cos(a) + pz * Math.sin(a), wz = (one ? 0 : item.z) - px * Math.sin(a) + pz * Math.cos(a);
      x0 = Math.min(x0, wx); x1 = Math.max(x1, wx); z0 = Math.min(z0, wz); z1 = Math.max(z1, wz);
    }
    y = Math.min(y, item.y);
  }
  const size = Math.max(x1 - x0, z1 - z0), gap = Math.min(0.12, 0.03 + size * 0.03), t = Math.min(0.09, 0.012 + size * 0.012);
  x0 -= gap; x1 += gap; z0 -= gap; z1 += gap;
  frame.position.set(one ? one.x : 0, y + 0.01, one ? one.z : 0);
  frame.rotation.y = one ? one.r * DEG : 0;
  const [a, b, c, d] = frame.children;
  a.position.set((x0 + x1) / 2, 0, z0); a.scale.set(x1 - x0 + t, 1, t);
  b.position.set((x0 + x1) / 2, 0, z1); b.scale.set(x1 - x0 + t, 1, t);
  c.position.set(x0, 0, (z0 + z1) / 2); c.scale.set(t, 1, z1 - z0 + t);
  d.position.set(x1, 0, (z0 + z1) / 2); d.scale.set(t, 1, z1 - z0 + t);
}

const family = (item) => (item.g ? street.items.filter((i) => i.g === item.g) : [item]);

function choose(items, aloud) {
  chosen = items;
  $('bar').hidden = !items.length;
  if (items.length) {
    $('name').textContent = items.length === 1 ? T[items[0].n].t : 'Set of ' + items.length + ' things';
    document.querySelector('[data-do=apart]').hidden = items.length === 1;
    const person = items.length === 1 && T[items[0].n].clips;
    $('poses').hidden = !person;
    if (person) for (const b of $('poses').children) b.setAttribute('aria-pressed', b.dataset.pose === (items[0].c || 'idle'));
    if (aloud) say($('name').textContent);
  }
  rim();
  draw();
}

/* ---------- moving ---------- */
const ray = new THREE.Raycaster();
const flat = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0);
const isPart = (n) => n.startsWith('build_') || n.startsWith('wall_');
const isSmall = (n) => !isPart(n) && !T[n].tile && Math.max(...T[n].z) < 0.95;

function aim(e) {
  const r = canvas.getBoundingClientRect();
  ray.setFromCamera(new THREE.Vector2(((e.clientX - r.left) / r.width) * 2 - 1, 1 - ((e.clientY - r.top) / r.height) * 2), camera);
}
function under(items) {                                        // what the ray meets first, leaving out the given things
  const list = [];
  for (const [item, body] of bodies) if (!items.includes(item)) list.push(body);
  return ray.intersectObjects(list, true)[0];
}
function owner(o) {
  while (o && !o.userData.item) o = o.parent;
  return o && o.userData.item;
}
function onFlat(y) {
  flat.constant = -y;
  const p = ray.ray.intersectPlane(flat, new THREE.Vector3());
  return p && Math.hypot(p.x - eye.target.x, p.z - eye.target.z) < 150 ? p : null;
}
function rest(x, z, items) {                                   // the top of the road, pavement or floor below a spot
  const list = [];
  for (const [item, body] of bodies) if (!items.includes(item) && (T[item.n].tile || item.n === 'build_floor_a' || item.n === 'build_stoep_a')) list.push(body);
  if (!list.length) return 0;
  ray.set(new THREE.Vector3(x, 3, z), new THREE.Vector3(0, -1, 0));
  const hit = ray.intersectObjects(list, true)[0];
  return hit ? Math.round(hit.point.y * 1000) / 1000 : 0;
}

const isUp = (hit) => hit.face && hit.face.normal.clone().transformDirection(hit.object.matrixWorld).y > 0.75;
function topUnder(items) {                                     // where a small thing would stand: a flat top, or the ground
  const hit = under(items);
  if (!hit) return onFlat(0);
  if (isUp(hit)) return hit.point;
  const way = ray.ray.direction.clone().setY(0).normalize();   // pointing at the side of a table means: on the table
  const from = hit.point.clone().addScaledVector(way, 0.12);
  ray.set(from.setY(hit.point.y + 0.9), new THREE.Vector3(0, -1, 0));
  const top = under(items);
  return top && isUp(top) ? top.point : null;
}

function shift(dx, dz) {                                       // move what is chosen from where the drag began
  const from = drag ? drag.from : chosen.map((i) => ({ ...i }));
  const lead = from[0];
  let x = lead.x + dx, z = lead.z + dz;
  if (T[lead.n].tile) ({ x, z } = snapTile(x, z));
  else if (isPart(lead.n)) {
    const near = snapPart({ ...lead, x, z }, street.items.filter((i) => !chosen.includes(i)), T);
    x = near.x; z = near.z;
  }
  const low = chosen.length === 1 && !T[lead.n].tile && !isPart(lead.n) ? rest(x, z, chosen) - (drag ? drag.low : rest(lead.x, lead.z, chosen)) : 0;
  chosen.forEach((item, i) => {
    item.x = round(from[i].x + x - lead.x);
    item.z = round(from[i].z + z - lead.z);
    item.y = Math.max(-2, round(from[i].y + low));
    put(item);
  });
  rim();
  draw();
}
const round = (v) => Math.round(v * 1000) / 1000;

function down(e) {
  if (!e.isPrimary) { if (drag) up(); return; }
  if (e.button !== 0) return;
  aim(e);
  const hit = under([]);
  let item = hit && owner(hit.object);
  if (chosen.length === 1 && item !== chosen[0] && isSmall(chosen[0].n)) {     // a small thing is hard to hit: close by counts
    const r = canvas.getBoundingClientRect(), c = chosen[0], s = new THREE.Vector3(c.x, c.y + T[c.n].z[1] / 2, c.z).project(camera);
    if (Math.hypot((s.x + 1) / 2 * r.width - e.clientX + r.left, (1 - s.y) / 2 * r.height - e.clientY + r.top) < 26) item = c;
  }
  drag = { x: e.clientX, y: e.clientY, item, id: e.pointerId, far: e.pointerType === 'mouse' ? 5 : 11, moves: false };
  if (item) { const s = new THREE.Vector3(item.x, item.y, item.z).project(camera); drag.foot = [(s.x + 1) / 2 * canvas.clientWidth, (1 - s.y) / 2 * canvas.clientHeight]; }
  // With a mouse any thing can be dragged at once. With a finger it has to be chosen first, so that a swipe turns the view.
  if (item && (chosen.includes(item) || e.pointerType === 'mouse')) {
    drag.holds = true;
    eye.enabled = false;
    canvas.setPointerCapture(e.pointerId);
  }
}
canvas.addEventListener('pointermove', (e) => {
  if (!drag || e.pointerId !== drag.id) return;
  if (!drag.moves) {
    if (Math.hypot(e.clientX - drag.x, e.clientY - drag.y) < drag.far) return;
    drag.moves = true;
    if (!drag.holds) return;
    if (!chosen.includes(drag.item)) choose(family(drag.item));
    drag.from = chosen.map((i) => ({ ...i }));
    $('stage').classList.add('moving');                        // the buttons step aside, so nothing is dragged behind them
    drag.low = rest(chosen[0].x, chosen[0].z, chosen);
  }
  if (!drag.holds) return;
  aim(e);
  if (chosen.length === 1 && isSmall(chosen[0].n)) {           // a small thing stands on whatever the pointer is over
    const item = chosen[0], top = topUnder(chosen);
    if (!top) return;
    item.x = round(top.x); item.z = round(top.z); item.y = round(top.y);
    put(item); rim(); draw();
    return;
  }
  // The foot of the thing follows the pointer, so it goes as far on the ground as it looks.
  const r = canvas.getBoundingClientRect(), old = drag.from[chosen.indexOf(drag.item)];
  aim({ clientX: r.left + drag.foot[0] + e.clientX - drag.x, clientY: r.top + drag.foot[1] + e.clientY - drag.y });
  const p = onFlat(Math.min(old.y, camera.position.y - 0.4));
  if (p) shift(p.x - old.x, p.z - old.z);
});
function up(e) {
  if (!drag || (e && e.pointerId !== drag.id)) return;
  const was = drag;
  drag = null;
  $('stage').classList.remove('moving');
  eye.enabled = true;
  if (was.holds && was.moves) keep();
  else if (!was.moves && e && e.type === 'pointerup') choose(was.item ? (chosen.includes(was.item) && was.item.g && chosen.length > 1 ? chosen : family(was.item)) : []);
}
canvas.addEventListener('pointerup', up);
canvas.addEventListener('pointercancel', up);

function turn(by) {
  const x = chosen.length === 1 ? chosen[0].x : chosen.reduce((s, i) => s + i.x, 0) / chosen.length;
  const z = chosen.length === 1 ? chosen[0].z : chosen.reduce((s, i) => s + i.z, 0) / chosen.length;
  const mid = chosen.length === 1 && T[chosen[0].n].len ? T[chosen[0].n].len / 2 : 0;
  for (const item of chosen) {
    const a = by * DEG, dx = item.x - x, dz = item.z - z;
    if (mid) {                                                 // a wall piece turns about its middle, not its end
      const was = item.r * DEG, now = (item.r + by) * DEG;
      item.x = round(item.x + mid * (Math.cos(was) - Math.cos(now)));
      item.z = round(item.z - mid * (Math.sin(was) - Math.sin(now)));
    } else {
      item.x = round(x + dx * Math.cos(a) + dz * Math.sin(a));
      item.z = round(z - dx * Math.sin(a) + dz * Math.cos(a));
    }
    item.r = (item.r + by + 360) % 360;
    put(item);
  }
}
const quarter = () => chosen.some((i) => T[i.n].tile || isPart(i.n));

function act(what) {
  if (what === 'done') return choose([]);
  if (!chosen.length) return;
  if (what === 'left' || what === 'right') turn((what === 'left' ? 1 : -1) * (quarter() ? 90 : 15));
  if (what === 'up' || what === 'down') for (const item of chosen) { item.y = Math.min(20, Math.max(-2, round(item.y + (what === 'up' ? 0.1 : -0.1)))); put(item); }
  if (what === 'remove') {
    const names = $('name').textContent;
    street.items = street.items.filter((i) => !chosen.includes(i));
    chosen.forEach(hide);
    choose([]);
    say(names + ' removed.');
  }
  if (what === 'apart') { for (const item of chosen) delete item.g; choose([chosen[0]]); say('Now each piece moves by itself.'); }
  if (what === 'copy') {
    if (full(chosen.length)) return;
    const g = chosen.length > 1 ? nextGroup++ : 0;
    const size = Math.max(...chosen.map((i) => i.x + T[i.n].z[0])) - Math.min(...chosen.map((i) => i.x));
    const step = chosen.length === 1 ? (T[chosen[0].n].tile ? 12 : T[chosen[0].n].len || T[chosen[0].n].z[0] + 0.15) : size + 0.5;
    const a = chosen.length === 1 ? chosen[0].r * DEG : 0;
    const more = chosen.map((i) => ({ ...i, x: round(i.x + step * Math.cos(a)), z: round(i.z - step * Math.sin(a)), ...(g ? { g } : {}) }));
    street.items.push(...more);
    more.forEach(show);
    choose(more);
  }
  rim();
  draw();
  keep();
}

/* ---------- adding ---------- */
function full(more) {
  if (street.items.length + more <= MOST) return false;
  say('This street is full: ' + MOST + ' things is the most.');
  return true;
}
function add(rows, at) {                                       // rows as in things.json: name, x, z, turn, height, movement
  if (full(rows.length)) return;
  const g = rows.length > 1 ? nextGroup++ : 0;
  let spot = at || eye.target;                                  // the middle of what the visitor looks at
  const wide = rows.length > 1 ? 5 : Math.hypot(T[rows[0][0]].z[0], T[rows[0][0]].z[2]) / 2;
  if (rows.some((r) => T[r[0]].tile)) spot = snapTile(spot.x, spot.z);
  else if (!at) {
    const high = rows.length > 1 ? 1 : T[rows[0][0]].z[1] / 2, list = [...bodies.values()];
    const clear = (x, z) => {                                  // nothing stands between the visitor and this spot
      const way = new THREE.Vector3(x, high, z).sub(camera.position), far = way.length();
      ray.set(camera.position, way.normalize());
      const hit = ray.intersectObjects(list, true)[0];
      return !hit || hit.distance > far;
    };
    spot = freeSpot(spot, Math.max(wide, 0.35), street.items, T, camera.position, clear);
  }
  const items = rows.map(([n, x, z, r, y, c]) => ({
    n, x: round(spot.x + x), z: round(spot.z + z), r, y: y || (rows.length === 1 ? T[n].y || 0 : 0), ...(g ? { g } : {}), ...(c ? { c } : {}) }));
  if (items.length === 1 && !T[items[0].n].tile && !isPart(items[0].n)) items[0].y = at && isSmall(items[0].n) ? round(at.y) : rest(items[0].x, items[0].z, items);
  if (items.length === 1 && isPart(items[0].n)) Object.assign(items[0], snapPart(items[0], street.items, T));
  street.items.push(...items);
  items.forEach(show);
  choose(items);
  seeAll(items);
  keep();
  say((items.length === 1 ? T[items[0].n].t : 'Set') + ' added.');
}

/* ---------- the tray ---------- */
const along = (n) => (T[n].z[2] > T[n].z[0] * 1.5 && n.startsWith('veh_') ? 90 : 0);  // cars show their side and stand along the road
let group = 'sets';
function cards() {
  const word = $('find').value.trim().toLowerCase();
  const list = $('cards');
  list.replaceChildren();
  const card = (key, title, src, rows) => {
    const b = document.createElement('button'), i = document.createElement('i'), img = new Image();
    img.loading = 'lazy'; img.alt = ''; img.src = src;
    i.append(img); b.append(i, title);
    b.draggable = true;
    b.addEventListener('click', () => add(rows));
    b.addEventListener('dragstart', (e) => { e.dataTransfer.setData('text/plain', key); e.dataTransfer.effectAllowed = 'copy'; });
    list.append(b);
  };
  const fits = (title, name) => word.split(/\s+/).every((w) => (title + ' ' + name).toLowerCase().includes(w));
  if (word ? true : group === 'sets') for (const [k, s] of Object.entries(book.sets)) if (!word || fits(s.t, k)) card('set:' + k, s.t, 'sets/' + k + '.webp', s.items);
  if (word || group !== 'sets') for (const [n, t] of Object.entries(T)) if (word ? fits(t.t, n + ' ' + book.sections[t.s]) : t.s === group) card(n, t.t, 'i/' + n + '.webp', [[n, 0, 0, along(n), 0]]);
  if (!list.children.length) {
    const p = document.createElement('p');
    p.textContent = 'Nothing here is called “' + $('find').value.trim() + '”. Try a shorter word.';
    list.append(p);
  }
  list.scrollTop = 0;
  for (const b of $('tabs').children) b.toggleAttribute('aria-current', !word && b.dataset.group === String(group));
}
[['sets', 'Ready sets'], ...book.sections.map((s, i) => [i, s])].forEach(([k, title]) => {
  const b = document.createElement('button');
  b.textContent = title;
  b.dataset.group = k;
  b.addEventListener('click', () => { group = k; $('find').value = ''; cards(); });
  $('tabs').append(b);
});
$('find').addEventListener('input', cards);
$('fold').addEventListener('click', () => {
  const shut = $('tray').classList.toggle('folded');
  $('fold').setAttribute('aria-expanded', !shut);
  $('fold').firstElementChild.textContent = shut ? 'Show things' : 'Hide';
});
$('find').addEventListener('focus', () => { if ($('tray').classList.contains('folded')) $('fold').click(); });
canvas.addEventListener('dragover', (e) => { e.preventDefault(); e.dataTransfer.dropEffect = 'copy'; });
canvas.addEventListener('drop', (e) => {
  e.preventDefault();
  const key = e.dataTransfer.getData('text/plain');
  const rows = key.startsWith('set:') ? book.sets[key.slice(4)]?.items : Object.hasOwn(T, key) ? [[key, 0, 0, along(key), 0]] : null;
  if (!rows) return;
  aim(e);
  const p = rows.length === 1 && isSmall(rows[0][0]) ? topUnder([]) : onFlat(0);
  if (p) add(rows, p);
});
for (const [k, title] of Object.entries(GROUNDS)) {
  const b = document.createElement('button');
  b.dataset.ground = k; b.title = title; b.setAttribute('aria-label', title);
  b.style.setProperty('--c', book.colours[k]);
  b.addEventListener('click', () => { street.ground = k; dress(); keep(); });
  $('grounds').append(b);
}
for (const b of document.querySelectorAll('[data-light]')) b.addEventListener('click', () => { street.light = b.dataset.light; dress(); keep(); });

/* ---------- the buttons ---------- */
for (const b of document.querySelectorAll('[data-do]')) b.addEventListener('click', () => act(b.dataset.do));
for (const b of $('poses').children) b.addEventListener('click', () => {
  chosen[0].c = b.dataset.pose;
  pose(chosen[0]);
  choose(chosen);
  keep();
});
$('undo').addEventListener('click', () => step(pastLine, nextLine, 'Undone.'));
$('redo').addEventListener('click', () => step(nextLine, pastLine, 'Done again.'));
addEventListener('keydown', (e) => {
  if (document.querySelector('dialog[open]') || /INPUT|TEXTAREA/.test(document.activeElement?.tagName)) return;
  const k = e.key.toLowerCase();
  if ((e.ctrlKey || e.metaKey) && k === 'z') { e.preventDefault(); return e.shiftKey ? $('redo').click() : $('undo').click(); }
  if ((e.ctrlKey || e.metaKey) && k === 'y') { e.preventDefault(); return $('redo').click(); }
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  if ((k === 'n' || k === 'b') && street.items.length) {
    const at = chosen.length ? street.items.indexOf(chosen[k === 'n' ? chosen.length - 1 : 0]) + (k === 'n' ? 1 : -1) : 0;
    return choose(family(street.items[(at + street.items.length) % street.items.length]), true);
  }
  if (!chosen.length) return;
  const move = { arrowleft: [-1, 0], arrowright: [1, 0], arrowup: [0, -1], arrowdown: [0, 1] }[k];
  if (move && (document.activeElement === canvas || document.activeElement === document.body)) {
    e.preventDefault();
    const big = T[chosen[0].n].tile ? 12 : isPart(chosen[0].n) ? 0.5 : e.shiftKey ? 1 : 0.1;     // arrows follow the way you look, in quarter turns
    const a = Math.round(eye.getAzimuthalAngle() / (Math.PI / 2)) * (Math.PI / 2);
    shift(big * (move[0] * Math.cos(a) + move[1] * Math.sin(a)), big * (-move[0] * Math.sin(a) + move[1] * Math.cos(a)));
    return keep();
  }
  const what = { r: e.shiftKey ? 'right' : 'left', '+': 'up', '=': 'up', '-': 'down', d: 'copy', delete: 'remove', backspace: 'remove', escape: 'done' }[k];
  if (what) { e.preventDefault(); act(what); }
});
for (const box of document.querySelectorAll('dialog')) {
  box.addEventListener('click', (e) => { if (e.target === box || e.target.hasAttribute('data-close')) box.close(); });
}

/* Start again */
const START_PICTURES = { pavement: 'shop_spaza_house_a', school: 'school_classroom_brick_a', savanna: 'animal_elephant_a', feast: 'party_marimba_a', parts: 'home_facebrick_a', coast: 'town_lifeguard_tower_a', farm: 'veh_tractor_a', rescue: 'rescue_fire_station_a' };
for (const [k, title] of [['', 'Empty ground'], ...Object.entries(book.starts).map(([a, s]) => [a, s.t])]) {
  const b = document.createElement('button');
  if (k) { const img = new Image(); img.alt = ''; img.loading = 'lazy'; img.src = 'i/' + START_PICTURES[k] + '.webp'; b.append(img); }
  b.append(title);
  b.addEventListener('click', () => { $('startbox').close(); begin(k); keep(); });
  $('starts').append(b);
}
$('start').addEventListener('click', () => $('startbox').showModal());

function begin(key) {
  const s = book.starts[key];
  lay({ ground: s ? s.ground : 'sand', light: 'day', items: s ? s.items.map(([n, x, z, r, y, c]) => ({ n, x, z, r, y, ...(c ? { c } : {}) })) : [] });
  if (s) lookAt(s.frame.flatMap(([xs, ys, zs]) => xs.flatMap((x) => ys.flatMap((y) => zs.map((z) => new THREE.Vector3(x, y, z))))), s.look[0], s.look[1]);
  else lookAt([new THREE.Vector3(-5, 0, -5), new THREE.Vector3(5, 2.5, 5), new THREE.Vector3(-5, 0, 5), new THREE.Vector3(5, 0, -5)], 25, 22);
}
function lookAt(points, across, high) {                        // far enough back to hold all the points
  const mid = new THREE.Box3().setFromPoints(points).getCenter(new THREE.Vector3());
  const way = new THREE.Vector3(Math.sin(across * DEG) * Math.cos(high * DEG), Math.sin(high * DEG), Math.cos(across * DEG) * Math.cos(high * DEG));
  for (let far = 3; far < 150; far *= 1.04) {
    camera.position.copy(mid).addScaledVector(way, far);
    camera.lookAt(mid);
    camera.updateMatrixWorld();
    if (points.every((p) => { const q = p.clone().project(camera); return Math.abs(q.x) < 0.95 && Math.abs(q.y) < 0.9 && q.z < 1; })) break;
  }
  eye.target.copy(mid);
  eye.update();
}
let glide = 0;
function seeAll(items) {                                       // step back, softly, until what was added is in the picture
  const points = [];
  for (const i of items) {
    const [w, h, d] = T[i.n].z, mid = middle(i.n), a = i.r * DEG;
    for (const px of [mid - w / 2, mid + w / 2]) for (const pz of [-d / 2, d / 2]) for (const y of [0, h]) points.push(new THREE.Vector3(i.x + px * Math.cos(a) + pz * Math.sin(a), i.y + y, i.z - px * Math.sin(a) + pz * Math.cos(a)));
  }
  const from = camera.position.clone(), way = from.clone().sub(eye.target), far = way.length();
  way.normalize();
  const fits = () => points.every((p) => { const q = p.clone().project(camera); return Math.abs(q.x) < 0.9 && q.y > -0.62 && q.y < 0.92 && q.z < 1; });
  camera.updateMatrixWorld();
  if (fits()) return;
  if (way.y < 0.2) { way.y = 0.2; way.normalize(); }           // a little higher, or the front row hides the rest
  for (let want = far; want < 140; want *= 1.05) {
    camera.position.copy(eye.target).addScaledVector(way, want);
    camera.lookAt(eye.target);
    camera.updateMatrixWorld();
    if (fits()) break;
  }
  const to = camera.position.clone(), start = performance.now(), mine = ++glide;
  if (calm.matches) { eye.update(); return; }
  const go = () => {
    if (mine !== glide || drag) return;
    const s = Math.min(1, (performance.now() - start) / 450), k = 1 - (1 - s) ** 3;
    camera.position.lerpVectors(from, to, k);
    eye.update();
    if (s < 1) requestAnimationFrame(go);
  };
  camera.position.copy(from);
  go();
}
function lookAtAll() {
  if (!street.items.length) return begin('');
  const points = [];
  for (const i of street.items) {
    if (Math.hypot(i.x, i.z) > 120) continue;                  // a mountain far away does not count
    const [w, h] = T[i.n].z;
    points.push(new THREE.Vector3(i.x - w / 2, i.y, i.z), new THREE.Vector3(i.x + w / 2, i.y + h, i.z));
  }
  lookAt(points.length ? points : [new THREE.Vector3(), new THREE.Vector3(3, 3, 3)], 18, 14);
}

/* Save a picture */
const SHAPES = { wide: [1920, 1080], square: [1440, 1440], tall: [1080, 1920] };
let shape = 'wide', shotUrl = '';
async function takePicture() {
  const [w, h] = SHAPES[shape], old = renderer.getSize(new THREE.Vector2()), sharp = renderer.getPixelRatio();
  const was = { fov: camera.fov, aspect: camera.aspect, rim: frame.visible };
  // Keep what the screen shows inside the picture, whatever its shape.
  const half = Math.tan((was.fov * DEG) / 2), need = Math.max(half, (half * was.aspect) / (w / h));
  camera.fov = (2 * Math.atan(shape === 'wide' ? half : need)) / DEG;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  frame.visible = false;
  renderer.setPixelRatio(1);
  renderer.setSize(w, h, false);
  light();
  renderer.shadowMap.needsUpdate = true;
  renderer.render(scene, camera);
  const paper = document.createElement('canvas');
  paper.width = w; paper.height = h;
  const pen = paper.getContext('2d');
  pen.drawImage(canvas, 0, 0);
  if ($('line').checked) {
    pen.font = '600 24px Archivo, sans-serif';
    const words = 'Models: mzansi-kit by Capys Corporation, CC BY 4.0', wide = pen.measureText(words).width;
    pen.fillStyle = '#2b2d31';
    pen.fillRect(0, h - 48, wide + 40, 48);
    pen.fillStyle = '#f5c02e';
    pen.fillRect(0, h - 48, 6, 48);
    pen.fillStyle = '#f4f2ec';
    pen.fillText(words, 22, h - 16);
  }
  Object.assign(camera, { fov: was.fov, aspect: was.aspect });
  camera.updateProjectionMatrix();
  frame.visible = was.rim;
  renderer.setPixelRatio(sharp);
  renderer.setSize(old.x, old.y, false);
  draw();
  const blob = await new Promise((ok) => paper.toBlob(ok, 'image/png'));
  if (shotUrl) URL.revokeObjectURL(shotUrl);
  shotUrl = URL.createObjectURL(blob);
  $('shot').src = shotUrl;
  $('get').href = shotUrl;
}
$('save').addEventListener('click', () => { $('savebox').showModal(); takePicture(); });
$('line').addEventListener('change', takePicture);
$('get').addEventListener('click', () => say('Picture saved. Look in your downloads.'));
for (const b of document.querySelectorAll('[data-shape]')) b.addEventListener('click', () => {
  shape = b.dataset.shape;
  for (const o of document.querySelectorAll('[data-shape]')) o.setAttribute('aria-pressed', o === b);
  takePicture();
});

/* A link that holds the whole street */
$('share').addEventListener('click', async () => {
  if (!street.items.length) return say('Put something in your street first.');
  $('link').value = location.href.split('#')[0] + '#' + await packStreet(street);
  $('linkbox').showModal();
  $('link').select();
});
$('copylink').addEventListener('click', async () => {
  $('link').select();
  let ok = true;
  try { await navigator.clipboard.writeText($('link').value); } catch { ok = document.execCommand('copy'); }
  $('linkbox').close();
  say(ok ? 'Link copied.' : 'Your browser did not copy it. Hold the link and choose Copy.');
});

let quietLater;
function say(words) {
  $('say').textContent = words;
  clearTimeout(quietLater);
  quietLater = setTimeout(() => { $('say').textContent = ''; }, 3200);
}

/* ---------- drawing, only when something changes or someone moves ---------- */
let due = false, last = 0;
let shade = true, beat = 0;
function draw(e) {
  if (!e || e.type !== 'change') shade = true;                 // turning the view alone moves no shadow
  if (!due) { due = true; requestAnimationFrame(tick); }
}
const alive = (i) => !i.c || i.c === 'idle' || i.c === 'wave' || i.c === 'sit';
function light() {                                             // the sun follows the view, so shadows stay sharp close by
  const want = camera.position.distanceTo(eye.target) * 0.9, reach = [6, 9, 14, 21, 32].find((r) => r > want) || 48;
  const l = LIGHTS[street.light], grain = reach / 8;
  sun.target.position.set(Math.round(eye.target.x / grain) * grain, 0, Math.round(eye.target.z / grain) * grain);
  sun.position.copy(sun.target.position).addScaledVector(new THREE.Vector3(...l.from).normalize(), 90);
  const spot = [reach, sun.target.position.x, sun.target.position.z, street.light].join();
  if (spot !== sun.userData.spot) { sun.userData.spot = spot; shade = true; }
  const c = sun.shadow.camera;
  if (c.right !== reach) { c.left = c.bottom = -reach; c.right = c.top = reach; c.near = 1; c.far = 200; c.updateProjectionMatrix(); }
}
function tick(now) {
  due = false;
  const gone = Math.min(0.1, (now - last) / 1000);
  last = now;
  let moving = false;
  if (!calm.matches) for (const [item, body] of bodies) if (body.userData.mixer && alive(item)) { body.userData.mixer.update(gone); moving = true; }
  light();
  if (shade || (moving && ++beat % 4 === 0)) renderer.shadowMap.needsUpdate = true;
  shade = false;
  renderer.render(scene, camera);
  if (moving && !document.querySelector('dialog[open]')) setTimeout(() => draw({ type: 'change' }), 30);
}
new ResizeObserver(() => {
  const w = canvas.clientWidth, h = canvas.clientHeight;
  if (!w || !h) return;
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  draw();
}).observe($('stage'));
document.addEventListener('visibilitychange', () => { if (!document.hidden) draw(); });
canvas.addEventListener('webglcontextrestored', draw);

/* ---------- open ---------- */
camera.aspect = canvas.clientWidth / canvas.clientHeight || 1;
camera.updateProjectionMatrix();
async function open() {
  const inLink = location.hash.length > 2 ? await unpackStreet(location.hash.slice(1), T, book.colours).catch(() => null) : null;
  let mine = null;
  try { mine = cleanStreet(JSON.parse(localStorage.getItem('street')), T, GROUNDS); } catch { /* none kept */ }
  if (inLink) {
    if (mine) { lay(mine); keep(); }                           // their own street stays one Undo away
    lay(inLink); lookAtAll();
    if (mine) say('Street from the link. Undo brings your own back.');
  } else if (location.hash.length > 2) { begin('pavement'); say('That link is broken or cut short, so here is a street to start from.'); }
  else if (mine && mine.items.length) { lay(mine); lookAtAll(); }
  else begin('pavement');
  if (location.hash) history.replaceState(null, '', location.pathname + location.search);
  keep();
}
addEventListener('hashchange', () => { if (location.hash.length > 2) open(); });
await open();
cards();
canvas.dataset.ready = '1';

/* For the tests, and for drawing the pictures of the ready sets: only with ?test in the address. */
if (new URLSearchParams(location.search).has('test')) Object.assign(window, { street: () => street, copyOf, camera, eye, bodies, add, choose, act, scene, renderer, draw, lookAt, lookAtAll, lay, floor, sky, sun, LIGHTS, THREE });
