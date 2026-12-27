// node street/test.mjs : the rules in street.js, against the real list of things (python street/build.py --only-page first).
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { cleanStreet, packStreet, unpackStreet, snapPart, snapTile, freeSpot, MOST } from './street.js';
const book = JSON.parse(readFileSync(process.argv[2] || new URL('../out/street/things.json', import.meta.url)));
const T = book.things, G = book.colours;
const full = (rows) => rows.map(([n, x, z, r, y, c]) => ({ n, x, z, r, y, ...(c ? { c } : {}) }));

for (const [k, s] of Object.entries(book.starts)) {              // every ready street comes back from its link as it went in
  const street = { ground: s.ground, light: 'late', items: full(s.items) };
  const text = await packStreet(street), back = await unpackStreet(text, T, G);
  assert.equal(back.items.length, street.items.length, k);
  back.items.forEach((b, i) => { const a = street.items[i]; assert.equal(b.n, a.n); for (const q of 'xzy') assert.ok(Math.abs(b[q] - a[q]) < 0.0051, k + a.n); assert.ok(Math.abs(b.r - a.r) <= 0.5 || Math.abs(b.r - a.r) >= 359.5); });
  assert.equal(back.light, 'late'); assert.ok(text.length < 1500, k + ' link ' + text.length);
}
const bad = cleanStreet({ ground: '__proto__', items: [{ n: 'constructor' }, { n: '<img src=x>' }, null, { n: 'road_cone_a', x: 1e99, z: NaN, r: 'x', y: Infinity, g: -3, c: 'fly' }] }, T, G);
assert.deepEqual(bad, { ground: 'sand', light: 'day', items: [{ n: 'road_cone_a', x: 500, z: 0, r: 0, y: 0 }] });
assert.equal(cleanStreet({ items: Array(9999).fill({ n: 'road_cone_a' }) }, T, G).items.length, MOST);
for (const t of ['z', 'zAAAA', 'p', 'pe30', 'x!!', 'z' + 'A'.repeat(70000)]) await assert.rejects(unpackStreet(t, T, G), t.slice(0, 9));
assert.deepEqual(snapTile(17.9, -6.5), { x: 12, z: -12 });

for (const [k, s] of Object.entries(book.sets)) if (!/road/.test(k)) {  // each outside wall of a ready house, moved a little, goes back to its place
  const walls = full(s.items).filter((i) => i.n.startsWith('build_wall'));
  walls.forEach((w, i) => {
    const got = snapPart({ ...w, x: w.x + 0.13, z: w.z - 0.09 }, walls.filter((o) => o !== w), T);
    assert.ok(Math.hypot(got.x - w.x, got.z - w.z) < 0.002, k + ' wall ' + i + ' ' + JSON.stringify([w, got]));
  });
}
const crowd = full(book.starts.pavement.items);                 // a new thing never lands inside another
for (const n of ['veh_taxi_minibus_a', 'people_gogo_a', 'nature_baobab_a']) {
  const wide = Math.hypot(T[n].z[0], T[n].z[2]) / 2, p = freeSpot({ x: 0, z: 0 }, wide, crowd, T);
  assert.ok(p.z >= -0.01, n + ' behind the shop');
  for (const i of crowd) assert.ok(Math.hypot(i.x - p.x, i.z - p.z) > wide * 0.8, n + ' in ' + i.n);
}
console.log('street: all good');
