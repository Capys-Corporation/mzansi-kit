// node --test site/test.mjs [with SITE=<finished page folder> also looks at the finished page]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync, statSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { search, order, size, weight } from './find.js';

const G = [{ title: 'Vehicles' }, { title: 'People' }, { title: 'Street and yard' }, { title: 'Food' }];
const M = [
  { n: 'people_taxi_driver_a', t: 'Taxi driver', g: 1 }, { n: 'veh_taxi_minibus_a', t: 'Minibus taxi', g: 0, w: 'kombi van' }, { n: 'street_robot_a', t: 'Robot', g: 2, w: 'traffic light stoplight signal' },
  { n: 'food_mealies_roasted_a', t: 'Roasted mealies', g: 3, w: 'corn maize' }, { n: 'shop_cafe_corner_a', t: 'Corner cafe', g: 2 }, { n: 'food_koeksister_a', t: 'Koeksisters', g: 3 },
];
const find = (q) => search(M, G, q).map((m) => m.t);

test('the thing itself comes before what is only about it', () => assert.deepEqual(find('taxi'), ['Minibus taxi', 'Taxi driver']));
test('words from elsewhere find our things', () => { assert.deepEqual(find('traffic light'), ['Robot']); assert.equal(find('corn')[0], 'Roasted mealies'); assert.deepEqual(find('KOMBI'), ['Minibus taxi']); });
test('one or many, capitals and accents do not matter', () => { assert.deepEqual(find('Taxis'), find('taxi')); assert.deepEqual(find('koeksîster'), ['Koeksisters']); });
test('every word must fit', () => assert.deepEqual(find('taxi corn'), []));
test('no words give everything, nonsense gives nothing', () => { assert.equal(find('  ').length, M.length); assert.deepEqual(find('<b>'), []); assert.deepEqual(find('xyz'), []); });
test('the first look has the favourites first and every model once', () => {
  const o = order(M, ['street_robot_a', 'not_there']);
  assert.equal(o[0].n, 'street_robot_a'); assert.equal(new Set(o).size, M.length);
});
test('sizes and weights read like a person says them', () => {
  assert.equal(size([0.0432, 2.33, 5.35]), '4 cm wide, 2.3 m high, 5.3 m deep'.replace('5.3 m', (5.35).toFixed(1) + ' m'));
  assert.equal(weight(203344), '203 kB'); assert.equal(weight(2.4e6), '2.4 MB'); assert.equal(weight(193e6), '193 MB');
});

const site = process.env.SITE;
test('the finished page has every file it names, and fits on GitHub', { skip: !site && 'no finished page' }, () => {
  const b = JSON.parse(readFileSync(join(site, 'models.json'), 'utf8')), miss = [];
  const need = (f) => { if (!existsSync(join(site, f)) || !statSync(join(site, f)).size) miss.push(f); };
  for (const m of b.models) { need(`m/${m.n}.glb`); need(`z/${m.n}.zip`); need(`t/${m.n}.webp`); assert.equal(statSync(join(site, `m/${m.n}.glb`)).size, m.b, m.n); }
  for (const g of [...b.groups, { key: 'all' }]) need(`pictures/kind_${g.key}.webp`);
  for (const v of ['wide', 'tall']) { need(`pictures/${v}-ids.png`); for (const l of ['day', 'dusk']) for (const k of ['', 'back-', 'near-']) need(`pictures/${v}-${k}${l}.webp`); }
  assert.ok(b.street.wide?.length > 50 && b.street.tall?.length > 50, 'the street can be touched');
  const s = JSON.parse(readFileSync(join(site, 'street.json'), 'utf8')), known = new Set(b.models.map((m) => m.n));
  for (const m of s.movers) { assert.ok(known.has(m.name), m.name); for (const l of ['day', 'dusk']) need(`pictures/s/${m.key}-${l}.webp`); }
  for (const f of b.films || []) { assert.ok(f.title && f.say && f.time); for (const k of ['file', 'small', 'poster']) need(f[k]); if (f.words) need(f.words); }
  for (const x of b.made || []) { need(x.picture); assert.ok(x.alt && x.title && x.say); if (x.link) need(x.link + 'index.html'); }
  for (const n of [...b.street.wide, ...b.street.tall, ...b.street.strip]) assert.ok(known.has(n), n);
  const page = readFileSync(join(site, 'index.html'), 'utf8');
  assert.doesNotMatch(page, /\{\{/, 'the addresses are filled in');
  for (const [, f] of page.matchAll(/(?:src|srcset|href)="((?!https?:|#|mailto:|LICENSE)[^"]+)"/g)) need(f);
  assert.deepEqual(miss, []);
  assert.equal(b.groups.reduce((n, g) => n + g.count, 0), b.models.length);
  let total = 0, widest = 0;
  const walk = (d) => { const list = readdirSync(d, { withFileTypes: true }); widest = Math.max(widest, list.length); for (const f of list) f.isDirectory() ? walk(join(d, f.name)) : total += statSync(join(d, f.name)).size; };
  walk(site);
  assert.ok(total < 1e9, 'GitHub Pages holds 1 GB, this is ' + total); assert.ok(widest <= 3000, 'too many files in one folder');
});
test('nothing on the page comes from another server', () => {
  for (const f of ['index.html', 'style.css', 'app.js', 'alive.js', 'viewer.js', 'find.js', 'light.js']) {
    const t = readFileSync(new URL('./' + f, import.meta.url), 'utf8');
    assert.doesNotMatch(t, /(src|srcset|poster)="https?:|url\(['"]?https?:|import[^;]*['"]https?:|fetch\(['"`]https?:/, f);
  }
});
test('each example says something while its models are on the way', () => {
  for (const n of ['game', 'lesson', 'app']) { const t = readFileSync(new URL(`./made/${n}/index.html`, import.meta.url), 'utf8'); assert.match(t, /id="wait" role="status"/, n); assert.match(t, /body\[data-ready\] #wait\{display:none\}/, n); }
});
