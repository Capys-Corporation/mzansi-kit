// The street comes alive: people walk past, a taxi goes by. Small cut-out pictures over a still one, so that a cheap phone keeps up.
// Every moving thing can be touched too. Nothing moves for people who asked their device for less motion.
export async function alive({ canvas, back, about, view, light, slow }) {
  const pen = canvas.getContext('2d'), load = async (src) => { const i = new Image(); i.src = src; await i.decode(); return i; };
  const V = about.views[view], REF = about.views.wide;                 // the cut-outs were drawn for the wide picture; the tall one only stands closer
  const dots = (v, z) => (v.lens / 36) * v.w / (v.eye[2] - z);         // dots of a picture for one metre at this depth
  const sheet = {};
  async function paint(l) {
    if (sheet[l]) return;
    const [near, ...cuts] = await Promise.all([load('pictures/' + view + '-near-' + l + '.webp'), ...about.movers.map((m) => load('pictures/s/' + m.key + '-' + l + '.webp'))]);
    sheet[l] = { near, cuts };
  }
  await paint(light());
  const movers = about.movers.map((m, i) => { const x = view === 'tall' ? m.tall : m.start; return { ...m, i, x, on: true, t: x * 0.37 }; });
  let hot = -1, run = false, last = 0, frame = 0;

  const left = (z) => V.eye[0] - V.w / 2 / dots(V, z), right = (z) => V.eye[0] + V.w / 2 / dots(V, z);
  function place(m) {                                                  // where a cut-out lies in the picture, in dots of the picture
    const k = dots(V, m.z), scale = k / dots(REF, m.z), ground = V.h - (((m.y - V.eye[1]) / (V.eye[2] - m.z) + V.down) * V.lens / 36) * V.w;
    const foot = REF.h - (((m.y - REF.eye[1]) / (REF.eye[2] - m.z) + REF.down) * REF.lens / 36) * REF.w;
    const x = V.w / 2 + (m.x - V.eye[0]) * k + m.left * scale, w = m.w * scale, h = m.h * scale;
    return [x, ground - (foot - (REF.h - m.bottom - m.h)) * scale, w, h];
  }
  function cut(m) {
    const n = m.count < 2 ? 0 : Math.floor((m.t / m.seconds) * m.count) % m.count, c = m.across;
    return [(n % c) * m.w, Math.floor(n / c) * m.h, m.w, m.h];
  }
  const shapes = [];
  function shape(m) {                                                  // the thing in plain white, without its shadow: the line round it is made from this
    if (shapes[m.i]) return shapes[m.i];
    const from = sheet[light()].cuts[m.i], c = document.createElement('canvas');
    c.width = from.naturalWidth; c.height = from.naturalHeight;
    const p = c.getContext('2d');
    p.drawImage(from, 0, 0);
    const d = p.getImageData(0, 0, c.width, c.height);
    for (let i = 0; i < d.data.length; i += 4) { d.data[i] = d.data[i + 1] = d.data[i + 2] = 255; if (d.data[i + 3] < 190) d.data[i + 3] = 0; }
    p.putImageData(d, 0, 0);
    return (shapes[m.i] = c);
  }
  function draw() {
    const now = sheet[light()];
    if (!now) return;
    const box = canvas.getBoundingClientRect(), fine = Math.min(devicePixelRatio || 1, slow ? 1.5 : 2), W = Math.min(V.w, Math.round(box.width * fine)), H = Math.round(W * V.h / V.w);
    if (canvas.width !== W || canvas.height !== H) { canvas.width = W; canvas.height = H; }
    pen.setTransform(W / V.w, 0, 0, W / V.w, 0, 0);
    pen.clearRect(0, 0, V.w, V.h);
    let covered = false;
    for (const m of movers) {
      if (!covered && m.z > 4.9) { pen.drawImage(now.near, 0, 0, V.w, V.h); covered = true; }
      if (!m.on) continue;
      const at = place(m);
      if (at[0] > V.w || at[0] + at[2] < 0) continue;
      const lift = m.count < 2 && m.speed ? Math.sin(m.t * 9) * 0.8 : 0;                        // a vehicle on its springs
      if (m.i === hot) for (let a = 0; a < 8; a++) pen.drawImage(shape(m), ...cut(m), at[0] + Math.cos(a * 0.785) * 4, at[1] + lift + Math.sin(a * 0.785) * 4, at[2], at[3]);
      pen.drawImage(now.cuts[m.i], ...cut(m), at[0], at[1] + lift, at[2], at[3]);
    }
    if (!covered) pen.drawImage(now.near, 0, 0, V.w, V.h);
  }
  function step(past) {
    for (const m of movers) {
      m.t += past;
      if (!m.speed) continue;
      if (m.wait > 0) { m.wait -= past; continue; }
      m.x += m.speed * past;
      const over = m.w / dots(REF, m.z) + 1;
      if (m.speed > 0 ? m.x > right(m.z) + over : m.x < left(m.z) - over) {                   // gone: come back from the other side, after a while
        m.x = m.speed > 0 ? left(m.z) - over : right(m.z) + over;
        m.wait = 1 + Math.random() * (m.count < 2 ? 6 : 14);
      }
    }
    for (const a of movers) for (const b of movers) {                                         // nobody drives into the one in front
      if (a === b || a.count > 1 || b.count > 1 || a.z !== b.z || b.wait > 0) continue;
      const gap = (b.x - a.x) * Math.sign(a.speed);
      if (gap > 0 && gap < 13) a.x = b.x - 13 * Math.sign(a.speed);
    }
  }
  function tick(now) {
    if (!run) return;
    frame = requestAnimationFrame(tick);
    if (now - last < (slow ? 48 : 30)) return;                                                 // 20 to 30 pictures a second are plenty for a stroll
    step(Math.min(0.1, (now - last) / 1000));
    last = now;
    draw();
  }
  movers.sort((a, b) => a.z - b.z);
  draw();
  back?.();                                                                                    // now the still picture without the walkers may take over
  return {
    go() { if (!run) { run = true; last = performance.now(); frame = requestAnimationFrame(tick); } },
    stop() { run = false; cancelAnimationFrame(frame); },
    async light() { await paint(light()); draw(); },
    /** Which moving thing lies here (in shares of the picture)? */
    at(fx, fy, reach = 0) {
      const x = fx * V.w, y = fy * V.h;
      for (const m of [...movers].reverse()) {
        const [a, b, w, h] = place(m), k = w / m.w, body = m.body;                              // the thing itself, without its shadow
        if (m.on && x > a + body[0] * k - reach && x < a + body[2] * k + reach && y > b + body[1] * k - reach && y < b + body[3] * k + reach) return m;
      }
      return null;
    },
    who(key) { return movers.find((m) => m.key === key); },
    hot(m) { hot = m ? m.i : -1; if (!run) draw(); },
    spot(m) { const [a, b, w] = place(m), k = w / m.w; return [(a + ((m.body[0] + m.body[2]) / 2) * k) / V.w, (b + m.body[1] * k) / V.h]; },
  };
}
