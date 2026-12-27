// The rules of the street that need no screen: what a street may hold, the link, and how pieces find each other.
export const MOST = 400;
const POSES = ['idle', 'sit', 'walk', 'run', 'wave'];
const num = (v, low, high) => (typeof v === 'number' && Number.isFinite(v) ? Math.min(high, Math.max(low, v)) : 0);

/** A street from outside (a link, or an older visit) as this page may show it: known things and sane numbers only. */
export function cleanStreet(raw, things, grounds) {
  if (!raw || !Array.isArray(raw.items)) return null;
  const items = raw.items.filter((i) => i && typeof i.n === 'string' && Object.hasOwn(things, i.n)).slice(0, MOST).map((i) => {
    const out = { n: i.n, x: num(i.x, -500, 500), z: num(i.z, -500, 500), r: ((num(i.r, -3600, 3600) % 360) + 360) % 360, y: num(i.y, -2, 30) };
    if (Number.isInteger(i.g) && i.g > 0 && i.g < 1e6) out.g = i.g;
    if (things[i.n].clips && POSES.includes(i.c)) out.c = i.c;
    return out;
  });
  return { ground: typeof raw.ground === 'string' && Object.hasOwn(grounds, raw.ground) ? raw.ground : 'sand', light: raw.light === 'late' ? 'late' : 'day', items };
}

const through = async (bytes, stream) => new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(stream)).arrayBuffer());
const cm = (v) => Math.round(v * 100);

/** The whole street as text for a link: names once, then centimetres, squeezed. */
export async function packStreet(s) {
  const names = [...new Set(s.items.map((i) => i.n))];
  const rows = s.items.map((i) => [names.indexOf(i.n), cm(i.x), cm(i.z), Math.round(i.r), cm(i.y), i.g || 0, POSES.indexOf(i.c || 'idle')]);
  const plain = new TextEncoder().encode(JSON.stringify([1, s.ground, s.light, names, rows]));
  const packed = typeof CompressionStream === 'function';
  const bytes = packed ? await through(plain, new CompressionStream('deflate')) : plain;
  let text = '';
  for (const b of bytes) text += String.fromCharCode(b);
  return (packed ? 'z' : 'p') + btoa(text).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}

export async function unpackStreet(text, things, grounds) {
  if (text.length > 60000) throw new Error('too long');
  const bytes = Uint8Array.from(atob(text.slice(1).replace(/-/g, '+').replace(/_/g, '/')), (c) => c.charCodeAt(0));
  const plain = text[0] === 'z' ? await through(bytes, new DecompressionStream('deflate')) : bytes;
  if (plain.length > 500000) throw new Error('too big');
  const [, ground, light, names, rows] = JSON.parse(new TextDecoder().decode(plain));
  const out = cleanStreet({ ground, light, items: rows.map(([n, x, z, r, y, g, c]) => ({ n: names[n], x: x / 100, z: z / 100, r, y: y / 100, g, c: POSES[c] })) }, things, grounds);
  if (!out || !out.items.length) throw new Error('empty');
  return out;
}

/** Road tiles are 12 m and lie in one grid. */
export const snapTile = (x, z) => ({ x: Math.round(x / 12) * 12, z: Math.round(z / 12) * 12 });

const HALF = 0.1;                                              // half the thickness of a wall
const way = (r) => [Math.cos((r * Math.PI) / 180), -Math.sin((r * Math.PI) / 180)];

/** Where a wall piece goes when it is let go near another: end against end, or round a corner. */
export function snapPart(item, others, things, reach = 0.45) {
  const spot = { x: Math.round(item.x * 10) / 10, z: Math.round(item.z * 10) / 10 };
  const len = things[item.n].len;
  if (!len) return spot;
  const [dx, dz] = way(item.r);
  let best = reach;
  for (const o of others) {
    const long = things[o.n].len;
    if (!long || Math.hypot(o.x - item.x, o.z - item.z) > len + long + 1) continue;
    const [ox, oz] = way(o.r), same = dx * ox + dz * oz;
    const corner = Math.abs(same) < 0.01 && o.n.startsWith('build_') && item.n.startsWith('build_') ? HALF : 0;
    if (!corner && Math.abs(Math.abs(same) - 1) > 0.001) continue;
    for (const [px, pz, out] of [[o.x, o.z, -1], [o.x + ox * long, o.z + oz * long, 1]]) {
      for (const [ex, ez, mine] of [[0, 0, -1], [dx * len, dz * len, 1]]) {     // my start, or my far end, against theirs
        const c = corner * (mine > 0 && out < 0 ? -1 : 1);     // one of the two walls fills the corner: the one that starts there
        const x = px + c * (ox * out + dx * mine) - ex, z = pz + c * (oz * out + dz * mine) - ez;
        const off = Math.hypot(x - item.x, z - item.z);
        if (off < best) { best = off; spot.x = Math.round(x * 1000) / 1000; spot.z = Math.round(z * 1000) / 1000; }
      }
    }
  }
  return spot;
}

/** The nearest open spot for something this wide: rings round the wanted place, further out each time. Only the half
 *  towards `near` (where the visitor looks from), so that a new thing never hides behind a house. */
export function freeSpot(want, wide, items, things, near = { x: want.x, z: want.z + 10 }, seen = () => true) {
  let first = null, looks = 0;
  const front = Math.atan2(near.z - want.z, near.x - want.x);
  const solid = items.filter((i) => !things[i.n].tile && !/^build_(floor|roof|stoep)/.test(i.n)).map((i) => {
    const t = things[i.n], mid = t.len ? t.len / 2 : 0, [dx, dz] = way(i.r);
    return [i.x + dx * mid, i.z + dz * mid, Math.hypot(t.z[0], t.z[2]) / 2];
  });
  const open = (x, z) => solid.every(([a, b, r]) => Math.hypot(a - x, b - z) > r * 0.85 + wide * 0.85);
  for (let ring = 0; ring < 60; ring++) {
    for (let k = 0; k <= ring * 4; k++) {                      // straight in front first, then further to both sides
      const a = front + (k % 2 ? -1 : 1) * Math.ceil(k / 2) * (Math.PI / 2 / Math.max(1, ring * 2)), far = ring * 0.5;
      const x = want.x + Math.cos(a) * far, z = want.z + Math.sin(a) * far;
      if (!open(x, z)) continue;
      first = first || { x, z };
      if (looks++ > 60) return first;                          // looking costs time: enough is enough
      if (seen(x, z)) return { x, z };
    }
  }
  return first || want;
}
