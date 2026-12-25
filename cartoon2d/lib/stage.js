// The stage every episode shares (Dec 25): maths, acting, camera, captions, hook, cuts and a few ready effects.
// An episode only writes its cast, its props and its shots:
//   const S = require('../../lib/stage.js');
//   module.exports = S.stage({ DUR, OFF, STY, SEED, HOME, GROUND, bg: 'toy_shop', hi: /GLOBE/, rows: [3, 6], shot(i, t, T) {...} });
// shot() returns { cam: {z, c, rot?}, ch: { M: {...rig state}, ... } } plus any of:
//   bg      another background (name in backgrounds/) or an svg string (starts with '<')
//   order   who is drawn first (default ['G', 'Z', 'M']);  a.front = 0 draws that actor before `mid`
//   back    svg behind everybody;  mid  between front: 0 actors and the rest;  fx  in front;  over  after the light
//   near    out-of-focus things close to the lens: [svg, depth] pairs, they slide `depth` times more than the world
//   light   svg over the world (multiply, soft-light...);  screen  svg fixed to the lens (rain, flakes, a button)
//   defs    extra <defs>;  shake  0..1;  shadow: false on an actor removes its ground shadow
const fs = require('fs');
const path = require('path');
const R = require('./rig2.js');
const K = R.K;

// ---------- maths
const clamp = (x, a = 0, b = 1) => (x < a ? a : x > b ? b : x);
const ease = x => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const eout = x => 1 - Math.pow(1 - clamp(x), 3);
const ein = x => Math.pow(clamp(x), 3);
const back = x => { x = clamp(x); const c = 1.6; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const lerp = (a, b, x) => a + (b - a) * x;
const L2 = (a, b, x) => [lerp(a[0], b[0], x), lerp(a[1], b[1], x)];
const prog = (t, a, b) => clamp((t - a) / (b - a));
const bell = (t, a, b) => Math.sin(prog(t, a, b) * Math.PI);
const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const ring = (s, f = 17, d = 6) => (s < 0 ? 0 : Math.exp(-s * d) * Math.cos(s * f)); // a wobble that dies: squash after a landing
function track(keys, t, fn = ease) {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) { const [ta, a] = keys[i - 1], [tb, b] = keys[i], x = fn((t - ta) / (tb - ta)); return Array.isArray(a) ? a.map((v, k) => lerp(v, b[k], x)) : lerp(a, b, x); }
  return keys[keys.length - 1][1];
}
// a quadratic hop from a to b, `h` px over the straight line
const arc = (a, b, h, u) => [lerp(a[0], b[0], u), lerp(a[1], b[1], u) - 4 * h * u * (1 - u)];

// ---------- acting
const POS = { ...R.POSES,
  sitfall: { torso: -16, head: -8, la: [-90, -40], ra: [90, 40], ll: [60, 30], rl: [74, 40], crouch: 70 },
  poke: { torso: 10, head: 4, la: [-10, 10], ra: [78, 4], ll: [-8, 3], rl: [12, -3], crouch: 8 },
  cradle: { torso: 4, head: 12, la: [20, 70], ra: [30, 70], ll: [-6, 3], rl: [8, -3], crouch: 4 },
  tiptoe: { torso: 12, head: -4, la: [-40, -70], ra: [40, 70], ll: [-10, 14], rl: [14, 6], crouch: 12 },
  fall: { torso: -10, head: -8, la: [-130, -30], ra: [130, 30], ll: [-40, 40], rl: [44, -30], crouch: 0 },
  hug: { torso: 6, head: 6, la: [60, 40], ra: [70, 40], ll: [-8, 6], rl: [10, 8], crouch: 6 },
  hips: { torso: 2, head: 0, la: [-52, 92], ra: [52, -92], ll: [-7, 3], rl: [7, -3], crouch: 0 },
  bow: { torso: 34, head: 16, la: [30, 60], ra: [-40, -20], ll: [-4, 2], rl: [6, -2], crouch: 4 },
};
function poseAt(keys, t, d = 0.3) {
  let cur = POS[keys[0][1]];
  for (let i = 1; i < keys.length; i++) { if (t < keys[i][0]) break; cur = R.lerpPose(cur, POS[keys[i][1]], back((t - keys[i][0]) / d)); }
  return cur;
}
function poseLag(keys, t) { // the head and the forearms arrive a little later than the body
  const a = poseAt(keys, t), h = poseAt(keys, t - 0.06), u = poseAt(keys, t - 0.03), l = poseAt(keys, t - 0.1);
  return { ...a, head: h.head, la: [u.la[0], l.la[1]], ra: [u.ra[0], l.ra[1]] };
}
function faceAt(keys, t, d = 0.14) {
  let cur = R.FACES[keys[0][1]];
  for (let i = 1; i < keys.length; i++) { if (t < keys[i][0]) break; cur = R.lerpFace(cur, R.FACES[keys[i][1]], clamp((t - keys[i][0]) / d)); }
  return cur;
}
const blinkAt = (T, seed) => { const p = (T + seed * 1.7) % 3.3; return p < 0.13 ? Math.sin((p / 0.13) * Math.PI) : 0; };
const sacc = (T, seed) => [(hash(Math.floor(T * 1.7 + seed)) - 0.5) * 0.16, (hash(Math.floor(T * 1.7 + seed) + 9) - 0.5) * 0.1];
function gest(P, talk, T, arm = 'la') { // the hand that talks
  if (talk < 0.05) return P;
  const o = { ...P, head: P.head + Math.sin(T * 8) * talk * 5, torso: P.torso + Math.sin(T * 5) * talk * 2 };
  if (arm) o[arm] = [P[arm][0] + Math.sin(T * 6.5) * talk * 18, P[arm][1] + Math.sin(T * 9 + 1) * talk * 24];
  return o;
}
const idle = (P, T, seed) => ({ ...P, torso: P.torso + Math.sin(T * 1.1 + seed) * 1.2, head: P.head + Math.sin(T * 1.7 + seed * 2) * 2 });

// ---------- ready props and effects
const SPK = 'M0 -16 L4 -4 L16 0 L4 4 L0 16 L-4 4 L-16 0 L-4 -4Z';
const blob = (x, y, rx, col = '#1a2140', o = 0.24) => `<ellipse cx="${x}" cy="${y + 4}" rx="${rx}" ry="${rx * 0.16}" fill="${col}" opacity="${o}"/>`;
const puff = (x, y, u, w, n = 12, col = '#eef2ff') => (u <= 0 || u >= 1 ? '' : Array.from({ length: n }, (_, k) => { const a = (Math.PI * (k + 0.5)) / n, d = w * (0.75 + 0.6 * eout(u) * (0.7 + 0.5 * hash(k)));
  return `<circle cx="${(x - Math.cos(a) * d).toFixed(1)}" cy="${(y - Math.sin(a) * d * 0.75 * eout(u) * (0.4 + hash(k + 11)) + 120 * u * u).toFixed(1)}" r="${((20 + 44 * hash(k + 3)) * (1 - u * 0.7)).toFixed(1)}" fill="${col}" stroke="${K}" stroke-width="4" opacity="${(1 - u * u).toFixed(2)}"/>`; }).join(''));
const cloud = (x, y, u, r, n = 11, col = '#ffffff') => { // a cartoon POOF all round a point
  if (u <= 0 || u >= 1) return ''; const e = eout(u), P = Array.from({ length: n }, (_, k) => { const a = (k / n) * 6.283 + hash(k) * 0.4, d = r * e * (0.6 + 0.35 * hash(k + 4)); return [x + Math.cos(a) * d, y + Math.sin(a) * d * 0.85, r * (0.34 + 0.16 * hash(k + 9)) * (1 - u * u)]; });
  return `<g opacity="${(1 - ein(u)).toFixed(2)}">${P.map(p => `<circle cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="${(p[2] + 5).toFixed(1)}" fill="${K}"/>`).join('')}${P.map(p => `<circle cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="${p[2].toFixed(1)}" fill="${col}"/>`).join('')}${u < 0.6 ? `<circle cx="${x}" cy="${y}" r="${(r * 0.6 * (1 - u)).toFixed(1)}" fill="${col}"/>` : ''}</g>`; };
const sparkles = (x, y, u, n = 6, r = 120, cols = ['#ffe36b', '#fff', '#9fe0ff']) => (u <= 0 || u >= 1 ? '' : Array.from({ length: n }, (_, k) => { const a = (k / n) * 6.283, d = r * eout(u), sz = 1.6 * (1 - u) + 0.3;
  return `<path transform="translate(${(x + Math.cos(a) * d).toFixed(1)},${(y + Math.sin(a) * d * 0.8).toFixed(1)}) scale(${sz.toFixed(2)}) rotate(${(u * 200).toFixed(0)})" d="${SPK}" fill="${cols[k % cols.length]}" stroke="${K}" stroke-width="2.5"/>`; }).join(''));
const lines = (x, y, u, r0, r1, n = 12, col = '#fff', w = 12) => (u <= 0 || u >= 1 ? '' : `<path d="${Array.from({ length: n }, (_, k) => { const a = (k / n) * 6.283 + 0.13, p = lerp(r0, r1, eout(u)), q = lerp(r0, r1, eout(clamp(u * 1.6 - 0.6))); return `M${(x + Math.cos(a) * p).toFixed(1)} ${(y + Math.sin(a) * p).toFixed(1)} L${(x + Math.cos(a) * q).toFixed(1)} ${(y + Math.sin(a) * q).toFixed(1)}`; }).join(' ')}" stroke="${K}" stroke-width="${w + 9}" stroke-linecap="round"/><path d="${Array.from({ length: n }, (_, k) => { const a = (k / n) * 6.283 + 0.13, p = lerp(r0, r1, eout(u)), q = lerp(r0, r1, eout(clamp(u * 1.6 - 0.6))); return `M${(x + Math.cos(a) * p).toFixed(1)} ${(y + Math.sin(a) * p).toFixed(1)} L${(x + Math.cos(a) * q).toFixed(1)} ${(y + Math.sin(a) * q).toFixed(1)}`; }).join(' ')}" stroke="${col}" stroke-width="${w}" stroke-linecap="round"/>`);
const confetti = (x, y, t, n = 40, pow = 900) => (t <= 0 ? '' : Array.from({ length: n }, (_, k) => { const a = -Math.PI / 2 + (hash(k) - 0.5) * 2.2, v = pow * (0.5 + 0.6 * hash(k + 40)), px = x + Math.cos(a) * v * (1 - Math.exp(-1.6 * t)) / 1.6 + Math.sin(t * 5 + k) * 12, py = y + Math.sin(a) * v * (1 - Math.exp(-1.6 * t)) / 1.6 + 260 * t * t;
  return `<rect x="-11" y="-7" width="22" height="14" rx="3" transform="translate(${px.toFixed(1)},${py.toFixed(1)}) rotate(${(k * 40 + t * 400 * (hash(k + 3) - 0.5)).toFixed(0)}) scale(1,${Math.cos(t * 9 + k).toFixed(2)})" fill="${['#ff5a6e', '#ffd23b', '#4fb3ff', '#7be07b', '#c78bff'][k % 5]}" stroke="${K}" stroke-width="2.5"/>`; }).join(''));
// where a point must be BEFORE an actor is tilted, so that it ends at p after it (hands on a wall, feet on a slope)
const unrot = (p, c, deg) => { const a = (-deg * Math.PI) / 180, x = p[0] - c[0], y = p[1] - c[1]; return [c[0] + x * Math.cos(a) - y * Math.sin(a), c[1] + x * Math.sin(a) + y * Math.cos(a)]; };
// a soft curve through points, with a dark outline
function curve(P, w, col, dash = '') {
  let d = `M${P[0]}`; for (let k = 1; k < P.length - 1; k++) { const m = [(P[k][0] + P[k + 1][0]) / 2, (P[k][1] + P[k + 1][1]) / 2]; d += ` Q${P[k]} ${k === P.length - 2 ? P[k + 1] : m}`; }
  if (P.length === 2) d += ` L${P[1]}`;
  return `<path d="${d}" stroke="${K}" stroke-width="${w + 9}" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="${d}" stroke="${col}" stroke-width="${w}" fill="none" stroke-linecap="round" stroke-linejoin="round" ${dash ? `stroke-dasharray="${dash}"` : ''}/>`;
}

const HERE = path.join(__dirname, '..', 'backgrounds');
const IMG = {};
const image = n => (IMG[n] = IMG[n] || 'data:image/jpeg;base64,' + fs.readFileSync(path.join(HERE, n + '.jpg')).toString('base64'));
const COL = { G: '#9fe0ff', M: '#ffb04a', Z: '#c9b3ff', N: '#9df07a' };

function stage(E) {
  const LINES = JSON.parse(fs.readFileSync('lines.json', 'utf8')), AMP = JSON.parse(fs.readFileSync('amp.json', 'utf8'));
  const VO = AMP.map(a => a.length / 30), SH = []; { let a = 0; E.DUR.forEach((d, i) => { SH.push({ start: a, vo: a + E.OFF[i], dur: d }); a += d; }); }
  SH.forEach((s, i) => { const end = E.OFF[i] + VO[i]; if (end > s.dur + 0.02) console.error(`shot ${i}: the line ends at ${end.toFixed(2)} s and the shot lasts ${s.dur} s`); });
  const TOTAL = SH[SH.length - 1].start + SH[SH.length - 1].dur, GROUND = E.GROUND || 1740, colors = { ...COL, ...(E.COL || {}) };
  const talkOf = (who, T) => { for (let i = 0; i < SH.length; i++) if (LINES[i][0] === who) { const k = Math.floor((T - SH[i].vo) * 30); if (k >= 0 && k < AMP[i].length && AMP[i][k]) return AMP[i][k]; } return 0; };
  const HOME = E.HOME;
  function actor(who, st, T) {
    const seed = E.SEED[who] ?? 1, talk = st.talk ?? talkOf(who, T), s0 = sacc(T, seed * 3);
    const look = st.look ? [st.look[0] + s0[0], st.look[1] + s0[1]] : undefined;
    const o = { t: T, blink: blinkAt(T, seed), style: E.STY[who], talk, vis: 0.5 + 0.5 * Math.sin(T * 21 + seed * 5), browUp: Math.max(0, talk - 0.65) * 30, shadow: 0, soft: 1, ...HOME[who], ...st, look };
    o.pose = st.still ? st.pose : idle(st.pose || POS.stand, T, seed);
    const d = R.draw(o);
    // lit (Dec 31): coloured light from one side ({col, o, dx, dy} = where it comes from): a soft edge of that colour on everything he is made of
    if (st.lit && st.lit.o > 0.02) { const l = st.lit, q = `lit_${who}`; d.svg = `<filter id="${q}" x="-30%" y="-30%" width="160%" height="160%" color-interpolation-filters="sRGB"><feOffset in="SourceAlpha" dx="${-l.dx}" dy="${-l.dy}" result="o"/><feComposite in="SourceAlpha" in2="o" operator="out"/><feGaussianBlur stdDeviation="${l.soft ?? 7}" result="e"/><feFlood flood-color="${l.col}" flood-opacity="${Math.min(1, l.o)}"/><feComposite in2="e" operator="in"/><feComposite in2="SourceAlpha" operator="in" result="c"/><feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="c"/></feMerge></filter><g filter="url(#${q})">${d.svg}</g>`; }
    // behind(d) / wear(d) (Dec 31): things drawn with him, behind or in front (a parachute, a helmet that lands); they turn with his tilt
    if (typeof st.behind === 'function') d.svg = st.behind(d) + d.svg; if (st.wear) d.svg += st.wear(d);
    // tilt (Dec 25): the whole character turned by some degrees round its feet (or round `pivot`): walls, falls, somersaults
    if (st.tilt) { const p = st.pivot || [o.x, o.y]; d.svg = `<g transform="rotate(${st.tilt} ${p[0]} ${p[1]})">${d.svg}</g>`; }
    // clipY (Dec 25): nothing of him is drawn under that height of the world (somebody coming out of snow, water, a hole)
    if (st.clipY) d.svg = `<clipPath id="cy_${who}"><rect x="-3000" y="-3000" width="7000" height="${3000 + st.clipY}"/></clipPath><g clip-path="url(#cy_${who})">${d.svg}</g>`;
    // ghost (Dec 25): a see-through copy in one colour (an echo, a memory); the episode defines the filter `ghost_<name>` in E.defs
    const g = st.ghost ?? HOME[who]?.ghost; if (g) d.svg = `<g opacity="${st.ghostO ?? 0.9}" filter="url(#ghost_${g})">${d.svg}</g>`;
    return d;
  }
  const X = { SH, VO, LINES, TOTAL, GROUND, talkOf, actor };
  const wide = c => ({ ...c, z: Math.max(c.z, 0.89) });
  const fit = c => { if (c.free) return c; const o = wide(c), hw = 540 / o.z, hh = 960 / o.z; o.c = [clamp(o.c[0], -70 + hw, 1150 - hw), clamp(o.c[1], -124 + hh, 2044 - hh)]; return o; };
  const at = T => { let i = SH.length - 1; for (let k = 0; k < SH.length; k++) if (T < SH[k].start + SH[k].dur) { i = k; break; } return i; };
  function frame(T) {
    const i = at(T), t = T - SH[i].start, s = { back: [], mid: [], fx: [], over: [], near: [], ...E.shot(i, t, T, X) }, ch = s.ch || {};
    s.cam = fit(s.cam); const c = { rot: 0, ...s.cam }, sh = s.shake || 0;
    c.c = [c.c[0] + Math.sin(T * 0.7) * 3 + sh * 26 * Math.sin(T * 71), c.c[1] + Math.sin(T * 0.9) * 2.5 + sh * 26 * Math.sin(T * 83 + 1)];
    const n = fit(E.shot(i, Math.min(t + 1 / 30, SH[i].dur - 0.001), T + 1 / 30, X).cam);
    const vx = (n.c[0] - s.cam.c[0]) * c.z, vy = (n.c[1] - s.cam.c[1]) * c.z, vz = (n.z - s.cam.z) * 260, mb = Math.min(7, Math.hypot(vx, vy, vz) * 0.22);
    const mbF = mb > 2 ? `<filter id="mb" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="${Math.abs(vx) > Math.abs(vy) ? mb : mb * 0.15} ${Math.abs(vy) >= Math.abs(vx) ? mb : mb * 0.15}"/></filter>` : '';
    const name = s.bg || E.bg, closeO = clamp((c.z - 1.12) / 0.15) * (s.soft ?? 0.5);
    const bg = name[0] === '<' ? name : `<image href="${image(name + '_wide')}" x="-70" y="-124" width="1220" height="2168" preserveAspectRatio="none"/>${closeO > 0 ? `<image href="${image(name + '_close')}" x="-70" y="-124" width="1220" height="2168" preserveAspectRatio="none" opacity="${closeO}"/>` : ''}`;
    let far = '', front = '';
    for (const who of s.order || ['G', 'Z', 'M']) {
      const a = ch[who]; if (!a) continue; const home = HOME[who] || {}, y = a.y ?? home.y, x = a.x ?? home.x;
      const shadow = a.shadow === false || a.tilt ? '' : a.y === undefined || Math.abs(y - GROUND) < 150 ? blob(x, home.y ?? GROUND, 88 * ((a.s ?? home.s ?? 0.95) / 0.95), E.shadeCol) : '';
      const d = actor(who, a, T), svg = (typeof a.behind === 'string' ? a.behind : '') + d.svg + (a.after ? a.after(d) : '');
      if (a.front === 0) far += shadow + svg; else front += shadow + svg;
    }
    const world = bg + s.back.join('') + far + s.mid.join('') + front + s.fx.join('') + (s.light || '') + s.over.join('');
    const near = s.near.map(([svg, k = 1.5]) => `<g transform="translate(540,960) scale(${c.z * k}) translate(${-540 - (c.c[0] - 540) * 1},${-960 - (c.c[1] - 960) * 1})" filter="url(#near)">${svg}</g>`).join('');
    const defs = `<defs>${mbF}<filter id="near" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="9"/></filter>
      <radialGradient id="vig" cx="50%" cy="48%" r="75%"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="${E.vig || '#101430'}" stop-opacity=".4"/></radialGradient>${E.defs || ''}${s.defs || ''}</defs>`;
    return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${defs}<rect width="1080" height="1920" fill="${E.base || '#141a4a'}"/>
      <g ${mbF ? 'filter="url(#mb)"' : ''}><g transform="translate(540,960) rotate(${c.rot}) scale(${c.z}) translate(${-c.c[0]},${-c.c[1]})">${world}</g></g>${near}${s.screen || ''}
      <rect width="1080" height="1920" fill="url(#vig)"/>${s.hook === false ? '' : hook(T)}${caption(T)}${transition(T)}</svg>`;
  }
  function transition(T) { for (let k = 1; k < SH.length; k++) { const d = T - SH[k].start; if (d >= 0 && d < 0.07) return `<rect width="1080" height="1920" fill="#000" opacity="${0.25 * (1 - d / 0.07)}"/>`; } return ''; }
  function hook(T) {
    const end = Math.min(SH[0].dur, SH[0].vo + VO[0] + 0.5); if (T > end) return '';
    const words = LINES[0][1].split(' '), v = VO[0], st = SH[0].vo, cut = E.rows || [3, 6]; let o = '', idx = 0;
    [words.slice(0, cut[0]), words.slice(cut[0], cut[1]), words.slice(cut[1])].filter(r => r.length).forEach((row, r) => {
      const len = row.join(' ').length, size = Math.min(r === 1 ? 112 : 92, 1000 / (len * 0.56)); let spans = '';
      row.forEach(wd => { const a = clamp((T - st - (idx / words.length) * v) / 0.12); spans += `<tspan opacity="${a}" fill="${E.hi.test(wd) ? '#ffd23b' : '#fff'}">${wd} </tspan>`; idx++; });
      o += `<text x="540" y="${(E.hookY || 250) + r * 112}" font-family="Luckiest Guy" font-size="${size.toFixed(0)}" text-anchor="middle" stroke="#1d2b3a" stroke-width="16" paint-order="stroke" stroke-linejoin="round">${spans}</text>`; });
    return `<g opacity="${1 - clamp((T - end + 0.3) / 0.3)}">${o}</g>`;
  }
  function caption(T) {
    for (let i = 1; i < SH.length; i++) { const sc = SH[i], v = VO[i]; if (!LINES[i][1].trim() || T < sc.vo || T > sc.vo + v + 0.35 || T > sc.start + sc.dur) continue;
      const words = LINES[i][1].split(' '), tot = words.reduce((a, w) => a + w.length + 2, 0), p = ((T - sc.vo) / v) * tot, startOf = [];
      let c = 0, k = 0; for (const w of words) { startOf.push(c); c += w.length + 2; }
      for (k = 0; k < words.length - 1; k++) if (startOf[k + 1] > p) break;
      const g = Math.floor(k / 3) * 3, grp = words.slice(g, g + 3);
      const spans = grp.map((w, j) => { const q = g + j; if (startOf[q] > p + 0.01) return `<tspan fill="#fff" opacity="0">${w}</tspan>`; return `<tspan fill="${q === k ? colors[LINES[i][0]] || '#ffd23b' : '#fff'}">${w}</tspan>`; }).join(' ');
      const f = Math.min(1, 940 / (grp.join(' ').length * 50)), age = ((p - startOf[k]) / tot) * v, sc2 = f * (1 + 0.18 * Math.max(0, 1 - age / 0.12)), rot = (hash(i * 10 + g) - 0.5) * 4;
      return `<g transform="translate(540,${E.capY || 1560}) rotate(${rot}) scale(${sc2})"><text x="0" y="9" font-family="Luckiest Guy" font-size="88" text-anchor="middle" fill="#000" stroke="#000" stroke-width="16" stroke-linejoin="round" opacity=".3">${spans.replace(/fill="[^"]*"/g, '')}</text>
        <text x="0" y="0" font-family="Luckiest Guy" font-size="88" text-anchor="middle" stroke="#000" stroke-width="16" paint-order="stroke" stroke-linejoin="round">${spans}</text></g>`;
    }
    return '';
  }
  return { frame, TOTAL, SH, VO };
}
module.exports = { R, K, stage, clamp, ease, eout, ein, back, lerp, L2, prog, bell, hash, ring, track, arc, POS, poseAt, poseLag, faceAt, gest, idle, blinkAt, SPK, blob, puff, cloud, sparkles, lines, confetti, curve, unrot, image };
