// Finding a model: the parts that need no screen.
const plain = (s) => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
const split = (s) => plain(s).split(/[^a-z0-9]+/).filter(Boolean);
const stem = (w) => (w.length > 3 && w.endsWith('s') && !w.endsWith('ss') ? w.slice(0, -1) : w);

/** Models that fit every word, best first: words of the title count most (the last one names the thing: a minibus taxi before a taxi driver), then other words for the thing, then the start of a word. */
export function search(models, groups, text) {
  const want = split(text).map(stem);
  if (!want.length) return models.slice();
  const rows = [];
  for (const m of models) {
    const title = split(m.t).map(stem), other = split((m.w || '') + ' ' + m.n.replace(/_/g, ' ')).map(stem), family = split(groups[m.g].title).map(stem);
    let score = 0;
    for (const w of want) {
      const one = title.includes(w) ? (title[title.length - 1] === w ? 11 : 10) : title.some((t) => t.startsWith(w)) ? 7 : other.includes(w) ? 8 : other.some((t) => t.startsWith(w)) ? 4 : family.some((t) => t.startsWith(w)) ? 2
        : w.length > 3 && title.concat(other).some((t) => t.includes(w)) ? 1 : 0;
      if (!one) { score = 0; break; }
      score += one;
    }
    if (score) rows.push([score - title.length * 0.1, m]);
  }
  return rows.sort((a, b) => b[0] - a[0]).map((r) => r[1]);
}

/** The first look: some favourites, then one of every group in turn, so that the list never starts with dozens of a kind. */
export function order(models, first = []) {
  const lead = first.map((n) => models.find((m) => m.n === n)).filter(Boolean), used = new Set(lead), piles = [];
  for (const m of models) if (!used.has(m)) (piles[m.g] = piles[m.g] || []).push(m);
  const out = [...lead];
  for (let i = 0; out.length < models.length; i++) for (const p of piles) if (p && p[i]) out.push(p[i]);
  return out;
}

const metre = (v) => (v < 1 ? Math.round(v * 100) + ' cm' : v.toFixed(1) + ' m');
export const size = ([w, h, d]) => metre(w) + ' wide, ' + metre(h) + ' high, ' + metre(d) + ' deep';
export const weight = (b) => (b >= 1e6 ? (b >= 1e7 ? Math.round(b / 1e6) : (b / 1e6).toFixed(1)) + ' MB' : Math.max(1, Math.round(b / 1e3)) + ' kB');
