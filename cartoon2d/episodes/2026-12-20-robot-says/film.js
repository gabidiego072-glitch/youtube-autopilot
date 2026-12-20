// "What if your toy robot did EVERYTHING you said?" A school sports field. A toy robot springs out of its box.
// "Robot, jump!" it jumps into the sky and crashes back down. "Robot, give me a hand!" it pops its hand off and gives
// it to Zoe. The PE coach jogs in, whistling: "Okay team, take five!" But then... the robot TAKES five things: her
// clipboard, her whistle, her headband (her afro poofs up), her sneaker (she hops) and Max's ball. "Give those back!"
// It throws everything back (the ball bonks her head). "Robot, cheer her up!" it lifts her high over its head and
// she laughs. "Robot, take a bow!" it snatches Zoe's hair bow and bows. Zoe: "What would YOU tell a robot?"
const fs = require('fs');
const R = require('../../lib/rig2.js');
const O = require('../../lib/outfits.js');
const K = R.K, C = O.JOBS.coach;
const LINES = JSON.parse(fs.readFileSync('lines.json', 'utf8'));
const AMP = JSON.parse(fs.readFileSync('amp.json', 'utf8'));
const VO = AMP.map(a => a.length / 30);
const DUR = [3.0, 2.6, 3.2, 3.4, 3.4, 3.0, 2.4, 2.6, 2.6, 3.2];
const OFF = [0.15, 0.3, 0.6, 1.2, 0.2, 0.2, 0.2, 0.4, 0.2, 0.3];
const SH = []; { let a = 0; DUR.forEach((d, i) => { SH.push({ start: a, vo: a + OFF[i], dur: d }); a += d; }); }
const TOTAL = SH[SH.length - 1].start + SH[SH.length - 1].dur;
const img = f => 'data:image/jpeg;base64,' + fs.readFileSync(f).toString('base64');
const WIDE = img('../../backgrounds/school_field_wide.jpg'), CLOSE = img('../../backgrounds/school_field_close.jpg');
// key moments (time inside the shot), shared with audio.py through the comments there
const JUMP = 1.3;                          // S1: the robot launches
const LAND = 0.3;                          // S2: it lands
const POP = 2.35;                          // S2: the hand pops off into Zoe's hand
const TK = [1.0, 1.35, 1.7, 2.05, 2.4];    // S4: the five takes (each dash lasts 0.32 s, the grab is at +0.16)
const THROW = [1.35, 1.45, 1.55, 1.65, 1.75]; // S5: the five things fly back (0.5 s each)
const LIFTH = 340;                         // S6-S8: how high the robot lifts the coach

// ---------- maths
const clamp = x => x < 0 ? 0 : x > 1 ? 1 : x;
const ease = x => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const eout = x => 1 - Math.pow(1 - clamp(x), 3);
const ein = x => Math.pow(clamp(x), 3);
const back = x => { x = clamp(x); const c = 1.6; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const lerp = (a, b, x) => a + (b - a) * x;
const L2 = (a, b, x) => [lerp(a[0], b[0], x), lerp(a[1], b[1], x)];
const prog = (t, a, b) => clamp((t - a) / (b - a));
const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const arc = (a, b, u, h) => { const p = L2(a, b, ease(u)); return [p[0], p[1] - Math.sin(Math.PI * clamp(u)) * h]; };
function track(keys, t, fn = ease) {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) { const [ta, a] = keys[i - 1], [tb, b] = keys[i]; const x = fn((t - ta) / (tb - ta)); return Array.isArray(a) ? L2(a, b, x) : lerp(a, b, x); }
  return keys[keys.length - 1][1];
}
// a few poses of our own next to the rig's
const POS = { ...R.POSES,
  fiveUp: { ...R.POSES.wave, la: [100, 40], ra: [8, -4] },
  hop: { torso: -2, head: -4, la: [-70, -50], ra: [70, 50], ll: [-6, 2], rl: [36, 86], crouch: 6 },
  dangle: { torso: 0, head: -6, la: [-120, -20], ra: [120, 20], ll: [-14, 30], rl: [16, 34], crouch: 0 },
  hips: { torso: 0, head: 4, la: [-30, -110], ra: [30, 110], ll: [-6, 3], rl: [6, -3], crouch: 0 },
};
function poseAt(keys, t, d = 0.3) {
  let cur = POS[keys[0][1]];
  for (let i = 1; i < keys.length; i++) { if (t < keys[i][0]) break; cur = R.lerpPose(cur, POS[keys[i][1]], back((t - keys[i][0]) / d)); }
  return cur;
}
function poseLag(keys, t) {
  const a = poseAt(keys, t), h = poseAt(keys, t - 0.06), u = poseAt(keys, t - 0.03), l = poseAt(keys, t - 0.1);
  return { ...a, head: h.head, la: [u.la[0], l.la[1]], ra: [u.ra[0], l.ra[1]] };
}
function faceAt(keys, t, d = 0.14) {
  let cur = R.FACES[keys[0][1]];
  for (let i = 1; i < keys.length; i++) { if (t < keys[i][0]) break; cur = R.lerpFace(cur, R.FACES[keys[i][1]], clamp((t - keys[i][0]) / d)); }
  return cur;
}
function lineAmp(i, T) { const k = Math.floor((T - SH[i].vo) * 30); return k >= 0 && k < AMP[i].length ? AMP[i][k] : 0; }
function talkOf(who, T) { for (let i = 0; i < SH.length; i++) if (LINES[i][0] === who) { const a = lineAmp(i, T); if (a) return a; } return 0; }
const blinkAt = (T, seed) => { const p = (T + seed * 1.7) % 3.3; return p < 0.13 ? Math.sin(p / 0.13 * Math.PI) : 0; };
const sacc = (T, seed) => [(hash(Math.floor(T * 1.7 + seed)) - 0.5) * 0.16, (hash(Math.floor(T * 1.7 + seed) + 9) - 0.5) * 0.1];
function gest(P, talk, T, arm = 'la') {
  if (talk < 0.05) return P;
  const o = { ...P, head: P.head + Math.sin(T * 8) * talk * 5, torso: P.torso + Math.sin(T * 5) * talk * 2 };
  if (arm) o[arm] = [P[arm][0] + Math.sin(T * 6.5) * talk * 18, P[arm][1] + Math.sin(T * 9 + 1) * talk * 24];
  return o;
}
const idle = (P, T, seed) => ({ ...P, torso: P.torso + Math.sin(T * 1.1 + seed) * 1.2, head: P.head + Math.sin(T * 1.7 + seed * 2) * 2 });
// a jog: legs scissor, a bob on every step and the afro bouncing with it (hairBob)
function jog(T, sp = 9) { const c = Math.sin(T * sp);
  return { pose: { ...POS.run, ll: [-34 * c, 30 + 14 * Math.max(0, c)], rl: [34 * c, 30 + 14 * Math.max(0, -c)], la: [60 * c, 70], ra: [-60 * c, 70] },
    dy: -Math.abs(Math.cos(T * sp)) * 22, hairBob: Math.cos(T * sp * 2) * 0.7 }; }

// ---------- cast
const STY = { Z: { shirt: '#7c5cff', hair: 'pony' }, M: { shirt: '#ff8a1f' }, G: C.style };
const SEED = { G: 0.4, M: 1.3, Z: 2.1 };
const HOME = { M: { x: 200, y: 1600, s: 0.92, face: 1 }, Z: { x: 440, y: 1590, s: 0.92, face: 1 }, G: { x: 880, y: 1615, s: 1.0, face: -1 } };
const RHOME = [665, 1672];
function actor(who, st, T) {
  const talk = st.talk ?? (st.puff ? 0 : talkOf(who, T)); const s0 = sacc(T, SEED[who] * 3);
  const look = st.look ? [st.look[0] + s0[0], st.look[1] + s0[1]] : undefined;
  return R.draw({ t: T, blink: blinkAt(T, SEED[who]), style: st.style || STY[who], talk, vis: 0.5 + 0.5 * Math.sin(T * 21 + SEED[who] * 5),
    browUp: Math.max(0, talk - 0.65) * 30, shadow: 0, ...HOME[who], ...st, look, pose: idle(st.pose, T, SEED[who]) });
}
const shadowAt = (x, y, rx, o = 0.2) => `<ellipse cx="${x + 10}" cy="${y + 4}" rx="${rx}" ry="${rx * 0.17}" fill="#2d4a2a" opacity="${o}"/>`;

// ---------- the toy robot: spring legs, a box body with blinking lights, a screen face with LED eyes, telescopic
// arms with claws. o: {x, y (feet), s, f, sq, tilt, L (spring length), eyes, look, blink, talk, lt/rt (world claw
// targets, or la/ra local), noR, band, whistle, bow, op}
const RM = '#a9c8e8', RM2 = '#cfe2f5', RD = '#1d2b3a', RC = '#6ff3ff', RJ = '#7f97b0';
function robot(o, T) {
  const f = o.f || 1, s = o.s || 1.0, sq = o.sq || 0, tilt = o.tilt || 0;
  const kx = s * (1 + sq * 0.22) * f, ky = s * (1 - sq * 0.22), L = o.L ?? 46, b = -(16 + L), hy = b - 252;
  const rr = (v, a) => { const c = Math.cos(a * Math.PI / 180), si = Math.sin(a * Math.PI / 180); return [v[0] * c - v[1] * si, v[0] * si + v[1] * c]; };
  const W = p => { const r = rr([p[0] * kx, p[1] * ky], tilt); return [o.x + r[0], o.y + r[1]]; };
  const Lc = p => { const r = rr([p[0] - o.x, p[1] - o.y], -tilt); return [r[0] / kx, r[1] / ky]; };
  let g = '';
  for (const sd of [-1, 1]) { const x0 = sd * 32, n = 6; let d = `M${x0} -16`;
    for (let k = 1; k <= n; k++) d += ` L${x0 + (k < n ? (k % 2 ? 15 : -15) : 0)} ${-16 - L * k / n}`;
    g += `<path d="${d}" stroke="${K}" stroke-width="16" fill="none" stroke-linejoin="round" stroke-linecap="round"/><path d="${d}" stroke="#d7dde4" stroke-width="7" fill="none" stroke-linejoin="round" stroke-linecap="round"/>`;
    g += `<rect x="${x0 - 30}" y="-22" width="60" height="24" rx="11" fill="#ff8a1f" stroke="${K}" stroke-width="6"/>`; }
  g += `<rect x="-17" y="${b - 140}" width="34" height="24" fill="${RJ}" stroke="${K}" stroke-width="6"/>`;
  g += `<rect x="-64" y="${b - 124}" width="128" height="124" rx="24" fill="${RM}" stroke="${K}" stroke-width="8"/><rect x="-52" y="${b - 110}" width="14" height="92" rx="7" fill="#fff" opacity=".45"/>`;
  g += `<rect x="-38" y="${b - 98}" width="76" height="54" rx="12" fill="${RD}" stroke="${K}" stroke-width="5"/>`;
  ['#ff5a6e', '#ffd23b', '#5cd16a'].forEach((c, k) => { g += `<circle cx="${-22 + k * 22}" cy="${b - 71}" r="8" fill="${c}" opacity="${Math.sin(T * 7 + k * 2.1) > 0 ? 1 : 0.35}"/>`; });
  const sway = Math.sin(T * 5) * 6 + (o.antLag || 0);
  g += `<path d="M0 ${hy} L${sway} ${hy - 50}" stroke="${K}" stroke-width="7"/><circle cx="${sway}" cy="${hy - 58}" r="13" fill="#ff4f5e" stroke="${K}" stroke-width="5"/><circle cx="${sway - 4}" cy="${hy - 62}" r="4" fill="#fff"/>`;
  if (o.whistle) g += `<path d="M${sway} ${hy - 50} L${sway + 34} ${hy - 6}" stroke="#e8393b" stroke-width="4"/>${C.whistle(sway + 40, hy + 2, 0.7, 30)}`;
  if (o.bow) g += `<path transform="translate(${sway},${hy - 40})" d="M0 0 l-28 -22 l4 38z M0 0 l28 -22 l-4 38z" fill="#ff4f8b" stroke="${K}" stroke-width="5" stroke-linejoin="round"/>`;
  g += `<rect x="-80" y="${hy}" width="160" height="116" rx="30" fill="${RM2}" stroke="${K}" stroke-width="8"/>`;
  g += [-1, 1].map(sd => `<circle cx="${sd * 84}" cy="${hy + 58}" r="13" fill="#ff8a1f" stroke="${K}" stroke-width="5"/>`).join('');
  g += `<rect x="-62" y="${hy + 20}" width="124" height="80" rx="18" fill="${RD}" stroke="${K}" stroke-width="4"/>`;
  const ey = hy + 54, lx = (o.look || 0) * 10, bl = o.blink || 0, E = o.eyes || 'norm';
  const eye = (cx, mode) => {
    if (mode === 'happy') return `<path d="M${cx - 15} ${ey + 8} q15 -26 30 0" stroke="${RC}" stroke-width="7" fill="none" stroke-linecap="round"/>`;
    if (mode === 'heart') { const p = 1 + 0.12 * Math.sin(T * 14); return `<path transform="translate(${cx},${ey}) scale(${1.25 * p})" d="M0 10 C-22 -4 -12 -22 0 -10 C12 -22 22 -4 0 10Z" fill="#ff6fa8"/>`; }
    if (mode === 'x') return `<path d="M${cx - 12} ${ey - 12} l24 24 M${cx + 12} ${ey - 12} l-24 24" stroke="#ff6f6f" stroke-width="7" stroke-linecap="round"/>`;
    if (mode === 'wide') return `<rect x="${cx - 13}" y="${ey - 22}" width="26" height="44" rx="12" fill="${RC}"/>`;
    const h = 32 * (1 - bl) + 4; return `<rect x="${cx - 13}" y="${ey - 22}" width="26" height="44" rx="12" fill="${RC}" opacity=".2"/><rect x="${cx - 9}" y="${ey - h / 2}" width="18" height="${h}" rx="8" fill="${RC}"/>`;
  };
  g += E === 'wink' ? eye(-26 + lx, 'norm') + eye(26 + lx, 'happy') : eye(-26 + lx, E) + eye(26 + lx, E);
  if (E === 'scan') g += `<rect x="-54" y="${ey - 30 + ((T * 90) % 60)}" width="108" height="5" fill="${RC}" opacity=".5"/>`;
  const tk = o.talk || 0;
  g += tk > 0.05 ? `<path d="M-22 ${ey + 32} ${[...Array(8)].map((_, k) => `L${-22 + k * 6.3} ${ey + 32 + (k % 2 ? -1 : 1) * tk * 9}`).join(' ')}" stroke="${RC}" stroke-width="5" fill="none" stroke-linejoin="round"/>`
    : `<path d="M-16 ${ey + 30} q16 ${E === 'x' ? -8 : 12} 32 0" stroke="${RC}" stroke-width="5" fill="none" stroke-linecap="round"/>`;
  if (o.band) g += `<path d="M-80 ${hy + 8} Q0 ${hy - 10} 80 ${hy + 8} L82 ${hy + 26} Q0 ${hy + 8} -82 ${hy + 26}Z" fill="#e8393b" stroke="${K}" stroke-width="5" stroke-linejoin="round"/><path d="M-78 ${hy + 16} Q0 ${hy - 1} 78 ${hy + 16}" stroke="#fff" stroke-width="4" fill="none"/>`;
  // arms (local side -1 and +1): from the shoulder to a claw, rings show the telescope
  const ends = {};
  for (const sd of [-1, 1]) {
    const key = sd < 0 ? 'l' : 'r', sh = [sd * 60, b - 104];
    const def = [sd * 90 + Math.sin(T * 3 + sd) * 4, b - 26 + Math.sin(T * 2.4 + sd) * 5];
    const e = o[key + 't'] ? Lc(o[key + 't']) : (o[key + 'a'] || def);
    const pts = o[key + 'el'] ? [sh, Lc(o[key + 'el']), e] : [sh, e];
    const q = pts[pts.length - 2], dx = e[0] - q[0], dy = e[1] - q[1], a = Math.atan2(dy, dx) * 180 / Math.PI;
    let rings = '';
    for (let n = 1; n < pts.length; n++) { const A = pts[n - 1], B = pts[n], ex = B[0] - A[0], ey2 = B[1] - A[1], len = Math.hypot(ex, ey2) || 1;
      for (let k = 26; k < len - 16; k += 26) { const p = [A[0] + ex * k / len, A[1] + ey2 * k / len]; rings += `<path d="M${p[0] - ey2 / len * 9} ${p[1] + ex / len * 9} L${p[0] + ey2 / len * 9} ${p[1] - ex / len * 9}" stroke="${K}" stroke-width="4"/>`; } }
    const pd = 'M' + pts.map(p => `${p[0]} ${p[1]}`).join(' L');
    g += `<path d="${pd}" stroke="${K}" stroke-width="24" stroke-linecap="round" stroke-linejoin="round" fill="none"/><path d="${pd}" stroke="${RJ}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round" fill="none"/>${rings}`;
    if (pts.length > 2) g += `<circle cx="${pts[1][0]}" cy="${pts[1][1]}" r="12" fill="${RM}" stroke="${K}" stroke-width="5"/>`;
    g += `<circle cx="${sh[0]}" cy="${sh[1]}" r="14" fill="${RM}" stroke="${K}" stroke-width="5"/>`;
    const open = o[key + 'open'] ?? 0.3;
    if (key === 'r' && o.noR) g += `<path transform="translate(${e[0]},${e[1]}) rotate(${a})" d="M0 0 l8 -10 l8 20 l8 -20 l8 20 l6 -8" stroke="${K}" stroke-width="5" fill="none" stroke-linejoin="round"/>`;
    else g += claw(e, a, open);
    ends[key] = W([e[0] + Math.cos(a * Math.PI / 180) * 18, e[1] + Math.sin(a * Math.PI / 180) * 18]);
  }
  const svg = `<g opacity="${o.op ?? 1}" transform="translate(${o.x},${o.y}) rotate(${tilt}) scale(${kx},${ky})">${g}</g>`;
  return { svg, lhand: ends.l, rhand: ends.r, head: W([0, hy + 58]), top: W([0, hy - 80]), chest: W([0, b - 70]) };
}
function claw(e, a, open = 0.3, s = 1) {
  const q = 10 + open * 16;
  return `<g transform="translate(${e[0]},${e[1]}) rotate(${a}) scale(${s})"><path d="M4 -8 q20 -${q} 32 -3" stroke="${K}" stroke-width="14" fill="none" stroke-linecap="round"/><path d="M4 8 q20 ${q} 32 3" stroke="${K}" stroke-width="14" fill="none" stroke-linecap="round"/>
    <path d="M4 -8 q20 -${q} 32 -3" stroke="#c7cfd6" stroke-width="6" fill="none" stroke-linecap="round"/><path d="M4 8 q20 ${q} 32 3" stroke="#c7cfd6" stroke-width="6" fill="none" stroke-linecap="round"/>
    <circle r="15" fill="#9aa6b2" stroke="${K}" stroke-width="5"/></g>`;
}

// ---------- props
const ball = (x, y, s = 1, r = 0) => `<g transform="translate(${x},${y}) rotate(${r}) scale(${s})"><circle r="36" fill="#fff" stroke="${K}" stroke-width="6"/>
  <path d="M0 -12 L11 -4 L7 10 L-7 10 L-11 -4Z" fill="${K}"/><path d="M0 -12 V-34 M11 -4 L32 -12 M7 10 L20 28 M-7 10 L-20 28 M-11 -4 L-32 -12" stroke="${K}" stroke-width="4"/></g>`;
const sneaker = (x, y, s = 1, r = 0, f = 1) => `<g transform="translate(${x},${y}) rotate(${r}) scale(${s * f},${s})"><path d="M-30 -10 h50 q16 0 16 14 v8 h-70 q0 -22 4 -22z" fill="#fff" stroke="${K}" stroke-width="6" stroke-linejoin="round"/><path d="M-14 -10 l6 10 M-2 -10 l6 10" stroke="#e8393b" stroke-width="4"/><path d="M-34 8 h70" stroke="#e8393b" stroke-width="5"/></g>`;
const bandAt = (x, y, s = 0.6, r = 0) => `<g transform="translate(${x},${y}) rotate(${r}) scale(${s}) translate(0,124)">${C.band()}</g>`;
const box = (x, y, open) => `<g transform="translate(${x},${y})"><rect x="-90" y="-130" width="180" height="130" fill="#ff5a6e" stroke="${K}" stroke-width="8"/><rect x="-18" y="-130" width="36" height="130" fill="#ffd23b" stroke="${K}" stroke-width="5"/>
  <rect x="-90" y="-130" width="180" height="20" fill="#000" opacity=".12"/>${open ? '' : lid(0, -130, 0)}</g>`;
const lid = (x, y, r) => `<g transform="translate(${x},${y}) rotate(${r})"><rect x="-100" y="-34" width="200" height="36" rx="6" fill="#ff5a6e" stroke="${K}" stroke-width="8"/><rect x="-18" y="-34" width="36" height="36" fill="#ffd23b" stroke="${K}" stroke-width="5"/>
  <path d="M0 -34 q-50 -50 -60 -10 q30 10 60 10 q30 0 60 -10 q-10 -40 -60 10z" fill="#ffd23b" stroke="${K}" stroke-width="6" stroke-linejoin="round"/></g>`;
const CONF = ['#ff5a6e', '#ffd23b', '#5cd16a', '#5aa9e6', '#c9b3ff'];
function confetti(src, u, n = 40, up = 1) { if (u <= 0 || u >= 1) return ''; let o = '';
  for (let k = 0; k < n; k++) { const a = -Math.PI / 2 + (hash(k * 3) - 0.5) * 2.2, sp = (300 + 500 * hash(k * 7)) * up;
    const x = src[0] + Math.cos(a) * sp * eout(u) + Math.sin(u * 8 + k) * 20, y = src[1] + Math.sin(a) * sp * eout(u) + 500 * u * u;
    o += `<rect transform="translate(${x},${y}) rotate(${u * 900 * (hash(k) - 0.5) + k * 30})" x="-7" y="-4" width="14" height="8" fill="${CONF[k % 5]}" opacity="${1 - u * u}"/>`; }
  return o; }
function dust(x, y, u, w = 1) { if (u <= 0 || u >= 1) return ''; let o = '';
  for (let k = 0; k < 9; k++) { const d = (k - 4) / 4, r = (26 + 18 * hash(k)) * (0.5 + u) * w;
    o += `<circle cx="${x + d * 160 * eout(u) * w}" cy="${y - 10 - Math.abs(d) * 10 - 30 * u}" r="${r}" fill="#efe9d8" stroke="${K}" stroke-width="4" opacity="${(1 - u) * 0.9}"/>`; }
  return o; }
const star = (x, y, s, o = 1, c = '#fffbe0') => `<path transform="translate(${x},${y}) scale(${s})" d="M0 -12 L3 -3 L12 0 L3 3 L0 12 L-3 3 L-12 0 L-3 -3Z" fill="${c}" opacity="${o}" stroke="${K}" stroke-width="${o > 0.3 ? 1.5 : 0}"/>`;
const speed = (x, y, dir, o) => o <= 0 ? '' : [0, 1, 2, 3].map(k => `<path d="M${x - dir * (60 + k * 14)} ${y - 120 + k * 60} h${-dir * (90 + 40 * hash(k))}" stroke="#fff" stroke-width="9" stroke-linecap="round" opacity="${o * 0.9}"/>`).join('');
const pop = (x, y, txt, u, col = '#ffe36b') => u <= 0 || u >= 1 ? '' : `<text x="${x}" y="${y - 60 * eout(u)}" font-family="Luckiest Guy" font-size="${130 * back(clamp(u * 3))}" text-anchor="middle" fill="${col}" stroke="${K}" stroke-width="12" paint-order="stroke" opacity="${1 - ein(u)}">${txt}</text>`;

// ---------- who has what (the five things)
const ALL_G = () => ({ clip: 'G', whistle: 'G', band: 'G', shoe: 'G', ball: 'M' });
const ORDER = ['clip', 'whistle', 'band', 'shoe', 'ball'];

// ---------- shots
const P = n => POS[n];
function shot(i, t, T) {
  const ch = {}; let cam;
  ch.Z = { pose: P('stand'), fx: R.FACES.happy, look: [0.6, 0] };
  ch.M = { pose: P('stand'), fx: R.FACES.happy, look: [0.6, 0] };
  ch.G = null; ch.R = { x: RHOME[0], y: RHOME[1], f: -1 }; ch.own = ALL_G(); ch.fly = []; ch.fx = []; ch.count = [];
  ch.box = i <= 2;
  const BOX = [870, 1560];
  switch (i) {
    case 0: { // hook: the lid is already flying, the robot springs out of its box, flips and lands. Ta-da!
      const u = prog(t, -0.18, 0.85), from = [BOX[0], 1440], to = RHOME;
      const p = arc(from, to, u, 420);
      const land = prog(t, 0.85, 1.25);
      ch.R = { x: p[0], y: u < 1 ? p[1] : to[1], f: -1, tilt: u < 1 ? -360 * ease(u) : 0, sq: u < 1 ? -0.25 : 0.55 * Math.sin(Math.PI * land) * (1 - land),
        L: u < 1 ? 70 : 46, eyes: t < 1.0 ? 'wide' : 'happy', la: t > 1.1 ? [-70, -150 - 10 * Math.sin(T * 8)] : undefined, ra: t > 1.1 ? [70, -150 - 10 * Math.cos(T * 8)] : undefined };
      ch.lid = { p: arc([BOX[0], 1430], [990, 1615], prog(t, -0.25, 1.2), 520), r: 380 * eout(prog(t, -0.25, 1.2)) };
      ch.fx.push(confetti([BOX[0], 1430], prog(t, -0.12, 1.9), 46, 1.1));
      if (land > 0) ch.fx.push(dust(to[0], to[1], prog(t, 0.85, 1.4), 0.8));
      ch.Z = { pose: poseLag([[0, 'shock'], [1.15, 'cheer']], t), fx: faceAt([[0, 'shock'], [1.15, 'laugh']], t), look: [0.9, -0.3], hands: { l: 'open', r: 'open' } };
      ch.M = { pose: poseLag([[0, 'shock'], [1.2, 'cheer']], t), fx: faceAt([[0, 'shock'], [1.2, 'grin']], t), look: [0.9, -0.4], hands: { r: 'open' }, hold: 1 };
      cam = { z: track([[0, 1.05], [3.0, 1.02]], t), c: track([[0, [566, 1100]], [3.0, [570, 1090]]], t), sh: land > 0 && land < 0.4 ? 8 : 0 };
      break;
    }
    case 1: { // "Robot, jump!" crouch... BOING: it shoots up out of the frame; the kids look up
      const cr = prog(t, JUMP - 0.35, JUMP), up = prog(t, JUMP, JUMP + 0.5);
      ch.R = { f: -1, eyes: t < 1.0 ? 'norm' : 'happy', look: -0.8, L: up > 0 ? 46 + 60 * (1 - up) : 46 - 26 * ease(cr), sq: up > 0 ? -0.35 : 0.3 * ease(cr),
        y: RHOME[1] - 2400 * ein(up * 1.15), la: [-90, -30 + 20 * cr], ra: [90, -30 + 20 * cr] };
      if (up > 0) ch.fx.push(dust(RHOME[0], RHOME[1], prog(t, JUMP, JUMP + 0.7), 1));
      ch.M = { pose: gest(poseLag([[0, 'stand'], [0.25, 'point'], [JUMP + 0.1, 'look_up']], t), talkOf('M', T), T, 'la'), fx: faceAt([[0, 'grin'], [JUMP + 0.1, 'shock']], t), look: t > JUMP ? [0.3, -1] : [0.9, 0.2], hands: { r: 'point' }, hold: 1 };
      ch.Z = { pose: poseLag([[0, 'stand'], [JUMP + 0.15, 'look_up']], t), fx: faceAt([[0, 'curious'], [JUMP + 0.15, 'shock']], t), look: t > JUMP ? [0.4, -1] : [0.9, 0.2] };
      if (t > JUMP + 0.95) ch.fx.push(star(760, 420, 2.4 * Math.sin(Math.PI * prog(t, JUMP + 0.95, JUMP + 1.3)), 1, '#ffe36b'));
      cam = { z: track([[0, 1.2], [JUMP, 1.24], [JUMP + 0.6, 1.0], [2.6, 0.98]], t, eout), c: track([[0, [470, 1180]], [JUMP, [480, 1190]], [JUMP + 0.6, [560, 950]], [2.6, [560, 930]]], t), sh: up > 0 && up < 0.3 ? 8 : 0 };
      break;
    }
    case 2: { // it crashes back down (dizzy X eyes); "Robot, give me a hand!" its hand pops off into Zoe's hand
      const fall = prog(t, 0, LAND), land = prog(t, LAND, LAND + 0.45);
      const reach = ease(prog(t, 1.75, POP)), ret = ease(prog(t, POP + 0.1, POP + 0.5));
      const zh = [HOME.Z.x + 135, 1255]; // where Zoe holds out her hand
      ch.R = { f: -1, y: fall < 1 ? RHOME[1] - 1500 * (1 - ein(fall)) : RHOME[1], sq: fall < 1 ? -0.3 : 0.6 * Math.sin(Math.PI * land) * (1 - land), eyes: t < LAND + 0.7 ? 'x' : 'happy',
        tilt: land > 0 && land < 1 ? Math.sin(land * 12) * 6 * (1 - land) : 0, noR: t > POP, ropen: t > POP - 0.15 ? 0.9 : 0.3, look: -0.8 };
      if (reach > 0 && ret < 1) { const home = [RHOME[0] - 95, RHOME[1] - 130]; ch.R.rt = L2(L2(home, [zh[0] + 22, zh[1] - 6], reach), home, ret); }
      if (t > POP) ch.zclaw = true;
      if (land > 0) ch.fx.push(dust(RHOME[0], RHOME[1], prog(t, LAND, LAND + 0.7), 1.1));
      ch.Z = { pose: gest(poseLag([[0, 'shock'], [0.6, 'stand'], [1.4, 'offer'], [POP + 0.25, 'shock'], [POP + 0.6, 'belly']], t), talkOf('Z', T) * 0.6, T, 'la'),
        fx: faceAt([[0, 'shock'], [0.6, 'grin'], [POP + 0.05, 'shock'], [POP + 0.55, 'laugh']], t), look: [0.9, 0.3], hands: { r: t < POP + 0.25 ? 'open' : 'mitt' } };
      if (t > 1.4) ch.Z.ik = { r: t < POP + 0.25 ? zh : L2(zh, [HOME.Z.x + 160, 1150], ease(prog(t, POP + 0.25, POP + 0.6))) };
      ch.M = { pose: poseLag([[0, 'look_up'], [LAND, 'shock'], [POP + 0.3, 'belly']], t), fx: faceAt([[0, 'shock'], [LAND + 0.5, 'curious'], [POP + 0.3, 'laugh']], t), look: [0.8, 0.2], hold: 1 };
      cam = { z: track([[0, 1.2], [LAND, 1.24], [3.2, 1.32]], t), c: track([[0, [450, 1200]], [LAND, [440, 1220]], [3.2, [450, 1230]]], t), sh: land > 0 && land < 0.25 ? 13 : 0 };
      break;
    }
    case 3: { // the coach jogs in, whistle in her mouth (TWEET TWEET), spits it out: "A robot? Okay team, take five!"
      const run = ease(prog(t, 0, 1.15)); const j = jog(T);
      const stop = t > 1.15;
      ch.G = { x: lerp(1300, HOME.G.x, run), y: HOME.G.y + (stop ? 0 : j.dy), pose: stop ? gest(poseLag([[1.15, 'stand'], [2.55, 'fiveUp']], t), talkOf('G', T) * 0.7, T, 'ra') : j.pose,
        hairBob: stop ? 0.5 * Math.sin((t - 1.15) * 14) * Math.exp(-(t - 1.15) * 4) : j.hairBob, fx: faceAt([[0, 'happy'], [1.2, 'curious'], [2.0, 'grin']], t), look: [-0.8, 0.3],
        puff: t > 0.35 && t < 1.05 ? Math.min(1, 0.6 + 0.4 * Math.sin(t * 20)) : 0, hands: { l: 'open' } };
      ch.whistleMouth = t < 1.15; ch.whistleDrop = prog(t, 1.15, 1.45);
      ch.claw = prog(t, 0, 0.45); // the hand flies back from Zoe to the robot
      ch.R = { f: 1, eyes: t < 1.2 ? 'norm' : (t < 2.6 ? 'scan' : 'happy'), look: 0.8, noR: ch.claw < 1 };
      ch.Z = { pose: poseLag([[0, 'stand'], [0.5, 'shrug'], [1.3, 'stand']], t), fx: faceAt([[0, 'happy'], [0.5, 'sheepish'], [1.3, 'curious']], t), look: [0.9, -0.1] };
      ch.M = { pose: poseLag([[0, 'stand']], t), fx: faceAt([[0, 'happy'], [1.3, 'curious']], t), look: [0.9, -0.1], hold: 1 };
      cam = { z: track([[0, 1.0], [3.4, 1.03]], t), c: track([[0, [600, 1180]], [3.4, [580, 1160]]], t) };
      break;
    }
    case 4: { // "But then... the robot took five things." five zips: clipboard, whistle, headband, sneaker, ball. 1 2 3 4 5!
      const D = 0.32; let rx = RHOME[0], ry = RHOME[1], dir = 1, sp = 0; const own = ALL_G(); let reachT = null;
      const G = HOME.G, M = HOME.M;
      // [robot x during the grab, claw target, how high it jumps]
      const TG = [[G.x - 160, [G.x + 42, G.y - 110], 0], [G.x - 160, [G.x, G.y - 232], 0], [G.x - 245, [G.x - 140, G.y - 530], 400], [G.x - 160, [G.x + 15, G.y - 15], 0],
        [M.x + 140, [M.x - 86, M.y - 228], 0]];
      TK.forEach((tk, k) => { const p = prog(t, tk, tk + D); if (p > 0 && p < 1) { const tri = p < 0.5 ? eout(p * 2) : 1 - ease((p - 0.5) * 2); rx = lerp(RHOME[0], TG[k][0], tri); ry = RHOME[1] - TG[k][2] * tri;
          dir = p < 0.5 ? Math.sign(TG[k][0] - RHOME[0]) : -Math.sign(TG[k][0] - RHOME[0]); sp = Math.sin(Math.PI * p); if (p > 0.3 && p < 0.7) reachT = TG[k][1]; }
        if (t > tk + D / 2) { own[ORDER[k]] = 'R'; ch.count.push({ n: k + 1, u: prog(t, tk + D / 2, tk + D / 2 + 1.0) }); } });
      ch.own = own;
      ch.R = { x: rx, y: ry, f: rx < RHOME[0] - 5 ? -1 : 1, eyes: t < TK[0] ? 'norm' : (t > TK[4] + 0.4 ? 'happy' : 'wide'), tilt: dir * sp * 14, look: 0.6, blur: sp, zipDir: dir };
      if (reachT) { ch.R.rt = reachT; ch.R.ropen = 0.9; }
      const bare = own.band === 'R', shoeless = own.shoe === 'R';
      ch.G = { pose: poseLag([[0, 'stand'], [TK[0] + 0.2, 'shock'], [TK[3] + 0.2, 'hop'], [TK[4] + 0.4, 'hands_head']], t), fx: faceAt([[0, 'grin'], [TK[0] + 0.15, 'shock'], [TK[4] + 0.4, 'panic']], t),
        look: [-0.7, 0.5], hairBob: bare ? 0.9 + 0.3 * Math.sin((t - TK[2]) * 16) * Math.exp(-(t - TK[2]) * 4) : 0, bare: shoeless ? 1 : undefined,
        y: G.y - (shoeless ? Math.abs(Math.sin((t - TK[3]) * 9)) * 30 : 0) };
      ch.Z = { pose: poseLag([[0, 'stand'], [TK[1], 'shock']], t), fx: faceAt([[0, 'curious'], [TK[1], 'shock']], t), look: [0.9, -0.1] };
      ch.M = { pose: poseLag([[0, 'stand'], [TK[4] + 0.15, 'shock']], t), fx: faceAt([[0, 'curious'], [TK[4] + 0.15, 'shock']], t), look: [0.9, -0.1], hold: own.ball === 'M' };
      cam = { z: track([[0, 1.0], [3.4, 1.03]], t), c: track([[0, [585, 1160]], [3.4, [578, 1150]]], t), sh: TK.some(tk => t > tk && t < tk + 0.12) ? 6 : 0 };
      break;
    }
    case 5: { // "Hey! Give those back!" (hopping, afro poofed) - the robot throws it all back; the ball bonks her head
      const own = { clip: 'R', whistle: 'R', band: 'R', shoe: 'R', ball: 'R' };
      const fl = []; ORDER.forEach((k, n) => { const u = prog(t, THROW[n], THROW[n] + 0.5); if (u > 0) { own[k] = u >= 1 ? (k === 'ball' ? null : 'G') : null; if (u < 1) fl.push({ k, u }); } });
      const bonk = THROW[4] + 0.5, back2 = prog(t, bonk, bonk + 0.45);
      if (t > bonk) { if (back2 < 1) fl.push({ k: 'ball2', u: back2 }); else own.ball = 'M'; }
      ch.own = own; ch.fly = fl;
      const bare = own.band !== 'G', shoeless = own.shoe !== 'G', hop = shoeless ? Math.abs(Math.sin(t * 9)) * 30 : 0;
      ch.G = { pose: shoeless ? gest(poseLag([[0, 'hop']], t), talkOf('G', T) * 0.6, T, 'ra') : poseLag([[0, 'stand'], [bonk, 'look_up'], [bonk + 0.5, 'stand']], t),
        fx: faceAt([[0, 'angry'], [THROW[0] + 0.2, 'shock'], [bonk + 0.05, 'panic'], [bonk + 0.45, 'sheepish']], t), look: [-0.8, 0.3], y: HOME.G.y - hop, blush: t > bonk + 0.45 ? 1 : 0,
        hairBob: bare ? 0.9 + 0.15 * Math.sin(t * 18) : -0.6 * Math.exp(-(t - THROW[2] - 0.5) * 5) * Math.cos((t - THROW[2] - 0.5) * 20), bare: shoeless ? 1 : undefined, sweat: t < 1.2 ? 1 : 0 };
      if (t > bonk && t < bonk + 0.35) ch.fx.push(star(HOME.G.x - 50, HOME.G.y - 720, 2.2, 1, '#ffe36b'), star(HOME.G.x + 60, HOME.G.y - 700, 1.6, 1, '#ffe36b'));
      ch.R = { x: RHOME[0] - 30, f: 1, eyes: t < THROW[0] ? 'happy' : 'norm', look: 0.8 };
      if (t > THROW[0] - 0.15 && t < THROW[4] + 0.5) { const k = Math.sin(Math.PI * clamp((t - THROW[0] + 0.15) / (THROW[4] - THROW[0] + 0.6))); // arms swing up and out, never across its screen face
        ch.R.la = L2([-90, -36], [-104, -380], k); ch.R.ra = L2([90, -36], [110, -250], Math.abs(Math.sin(k * 4))); }
      // the kids are off to the left, out of this closer shot (the ball bounces back to Max off screen)
      ch.Z = { x: 150, pose: P('stand'), fx: R.FACES.worry, look: [0.9, -0.2] }; ch.M = null;
      cam = { z: track([[0, 1.3], [THROW[0], 1.28], [bonk, 1.26], [bonk + 0.1, 1.4], [3.0, 1.38]], t, eout), c: track([[0, [780, 1210]], [THROW[0], [770, 1200]], [3.0, [770, 1210]]], t), sh: t > bonk && t < bonk + 0.2 ? 9 : 0 };
      break;
    }
    case 6: { // "Robot, cheer her up!" it scoots under the coach, its arms telescope up to her waist... and LIFTS
      const go = ease(prog(t, 0.9, 1.3)), lift = eout(prog(t, 1.75, 2.35));
      const rx = lerp(RHOME[0], HOME.G.x - 40, go);
      const G = HOME.G; const hip = (sd, l) => [G.x + sd * 46, G.y - l - 165 * G.s + 12];
      ch.R = { x: rx, y: RHOME[1] + 30 * go, f: 1, eyes: t < 1.3 ? 'happy' : 'heart', look: 0.4, sq: 0.25 * Math.sin(Math.PI * prog(t, 1.5, 1.8)) };
      if (t > 1.3) { const r = ease(prog(t, 1.3, 1.7)); const l = LIFTH * lift; ch.R.lt = L2([rx - 80, RHOME[1] - 220], hip(-1, l), r); ch.R.rt = L2([rx + 80, RHOME[1] - 220], hip(1, l), r); ch.R.lopen = 0.1; ch.R.ropen = 0.1; }
      ch.G = { y: G.y - LIFTH * lift, pose: poseLag([[0, 'stand'], [1.4, 'shock'], [2.0, 'dangle']], t), fx: faceAt([[0, 'sheepish'], [1.4, 'shock']], t), look: [-0.5, 0.6], hairBob: lift > 0 ? -0.6 * (1 - lift) + 0.3 * Math.sin(t * 16) * lift : 0 };
      ch.gShadowY = G.y;
      ch.Z = { pose: gest(poseLag([[0, 'stand'], [0.2, 'explain'], [2.0, 'shock']], t), talkOf('Z', T) * 0.6, T, 'la'), fx: faceAt([[0, 'grin'], [2.0, 'shock']], t), look: [0.9, -0.3] };
      ch.M = { pose: poseLag([[0, 'stand'], [2.0, 'shock']], t), fx: faceAt([[0, 'curious'], [2.0, 'shock']], t), look: [0.9, -0.5], hold: 1 };
      if (go > 0 && go < 1) { ch.R.tilt = 10 * Math.sin(Math.PI * go); ch.fx.push(speed(rx, RHOME[1] - 100, 1, Math.sin(Math.PI * go))); }
      cam = { z: track([[0, 1.06], [1.6, 1.03], [2.4, 1.0]], t), c: track([[0, [560, 1150]], [1.3, [590, 1140]], [2.4, [600, 1100]]], t) };
      break;
    }
    case 7: { // "Whoa! Ha ha ha!" high over the robot's head, bounced up and down, the coach laughs; heart eyes, confetti
      const G = HOME.G; const bob = Math.abs(Math.sin(t * 6.5)) * 50, l = LIFTH + bob;
      const rx = HOME.G.x - 40; const hip = sd => [G.x + sd * 46, G.y - l - 165 * G.s + 12];
      ch.R = { x: rx, y: RHOME[1] + 30, f: 1, eyes: 'heart', lt: hip(-1), rt: hip(1), lopen: 0.1, ropen: 0.1, sq: 0.15 * Math.sin(t * 13), L: 40 + 10 * Math.sin(t * 13) };
      ch.G = { y: G.y - l, pose: poseLag([[0, 'dangle'], [0.4, 'cheer']], t), fx: faceAt([[0, 'shock'], [0.45, 'laugh']], t), look: [-0.4, 0.5], hairBob: Math.cos(t * 13) * 0.8, hands: { l: 'open', r: 'open' } };
      ch.G.pose = { ...ch.G.pose, ll: [-20 + 18 * Math.sin(t * 11), 30], rl: [20 - 18 * Math.sin(t * 11 + 1), 34] };
      ch.gShadowY = G.y;
      ch.Z = { pose: poseLag([[0, 'shock'], [0.6, 'cheer']], t), fx: faceAt([[0, 'shock'], [0.6, 'laugh']], t), look: [0.8, -0.8] };
      ch.M = { pose: poseLag([[0, 'shock'], [0.7, 'belly']], t), fx: faceAt([[0, 'shock'], [0.7, 'laugh']], t), look: [0.8, -0.8], hold: 1 };
      ch.fx.push(confetti([rx, RHOME[1] - 300], prog(t, 0.5, 2.6), 50, 1.3));
      cam = { z: track([[0, 1.0], [2.6, 1.05]], t), c: track([[0, [600, 1100]], [2.6, [590, 1100]]], t) };
      break;
    }
    case 8: { // "Robot, take a bow!" it sets her down... zips to Zoe, snatches her hair bow, wears it, and bows
      const down = ease(prog(t, 0, 0.45)), dash = prog(t, 1.15, 1.75), grab = 1.45;
      const G = HOME.G, Z = HOME.Z, l = LIFTH * (1 - down);
      let rx = HOME.G.x - 40;
      if (t > 0.6) rx = lerp(HOME.G.x - 40, RHOME[0], ease(prog(t, 0.6, 1.0)));
      const zipX = Z.x + 175;
      if (dash > 0 && dash < 1) rx = lerp(RHOME[0], zipX, dash < 0.5 ? eout(dash * 2) : 1 - ease((dash - 0.5) * 2));
      const bowing = prog(t, 1.9, 2.25) * (1 - prog(t, 2.45, 2.6));
      ch.R = { x: rx, y: RHOME[1] + 30 * (1 - ease(prog(t, 0.6, 1.0))), f: -1, eyes: t < 1.0 ? 'heart' : (t < 1.9 ? 'wide' : 'happy'), bow: t > grab, tilt: -24 * ease(bowing) + (dash > 0 && dash < 1 ? -10 * Math.sin(Math.PI * dash) : 0), look: -0.7,
        la: bowing > 0 ? [-40, -150] : undefined, ra: bowing > 0 ? [80, -60] : undefined, blur: dash > 0 && dash < 1 ? Math.sin(Math.PI * dash) : 0, zipDir: dash < 0.5 ? -1 : 1 };
      if (t < 0.5) { const hip = sd => [G.x + sd * 46, G.y - l - 165 * G.s + 12]; ch.R.f = 1; ch.R.lt = hip(-1); ch.R.rt = hip(1); }
      // the snatch: the telescopic arm arcs up over Zoe's head (an elbow above her) and down to the bow at the back
      const bowW = [Z.x - 70 * Z.s, Z.y - 545 * Z.s];
      if (dash > 0.3 && dash < 0.65) { ch.R.rel = [Z.x + 120, bowW[1] - 170]; ch.R.rt = bowW; ch.R.ropen = 0.9; }
      if (dash > 0 && dash < 1) ch.fx.push(speed(rx, RHOME[1] - 100, dash < 0.5 ? -1 : 1, Math.sin(Math.PI * dash)));
      const landG = prog(t, 0.4, 0.7);
      ch.G = { y: G.y - l, pose: poseLag([[0, 'cheer'], [0.45, 'stand'], [0.8, 'fistbump']], t), fx: faceAt([[0, 'laugh'], [0.8, 'grin']], t), look: [-0.6, 0.3], hands: { r: t > 0.8 ? 'thumb' : 'mitt' },
        hairBob: landG > 0 && landG < 1 ? -0.8 * Math.sin(Math.PI * landG) : 0, squash: landG > 0 && landG < 1 ? 0.25 * Math.sin(Math.PI * landG) : 0 };
      ch.gShadowY = G.y;
      ch.Z = { pose: poseLag([[0, 'cheer'], [0.6, 'stand'], [grab + 0.05, 'shock'], [grab + 0.5, 'hands_head']], t), fx: faceAt([[0, 'laugh'], [0.6, 'happy'], [grab + 0.02, 'shock'], [grab + 0.5, 'worry']], t), look: [0.8, -0.2], nobow: t > grab };
      ch.M = { pose: gest(poseLag([[0, 'belly'], [0.3, 'point'], [grab + 0.4, 'belly']], t), talkOf('M', T), T, 'la'), fx: faceAt([[0, 'laugh'], [0.3, 'grin'], [grab + 0.4, 'laugh']], t), look: [0.8, 0.1], hands: { r: 'point' }, hold: 1 };
      cam = { z: track([[0, 1.03], [1.1, 1.05], [2.6, 1.1]], t), c: track([[0, [590, 1120]], [1.1, [560, 1150]], [2.6, [550, 1160]]], t) };
      break;
    }
    case 9: { // Zoe, no bow, hands on hips: "My bow!" then to us: "What would YOU tell a robot?" The robot waves, winks
      ch.R = { f: -1, bow: true, eyes: t < 2.3 ? 'heart' : (t < 2.8 ? 'wink' : 'happy'), ra: [70 + 20 * Math.sin(T * 9), -230], look: -0.3 };
      ch.Z = { pose: gest(poseLag([[0, 'hips'], [1.0, 'explain']], t), talkOf('Z', T) * 0.5, T, 'la'), fx: faceAt([[0, 'stern'], [0.9, 'grin'], [2.4, 'laugh']], t), look: t < 0.9 ? [0.9, 0] : [0.05, 0.15], nobow: 1,
        hands: { l: t > 1.0 ? 'open' : 'mitt', r: t > 1.0 ? 'open' : 'mitt' } };
      ch.M = { pose: poseLag([[0, 'belly']], t), fx: R.FACES.laugh, look: [0.6, 0], hold: 1 };
      cam = { z: track([[0, 1.25], [3.2, 1.34]], t), c: track([[0, [440, 1210]], [3.2, [440, 1220]]], t) };
      break;
    }
  }
  return { cam, ch };
}

function frame(T) {
  let i = SH.length - 1; for (let k = 0; k < SH.length; k++) if (T < SH[k].start + SH[k].dur) { i = k; break; }
  const t = T - SH[i].start; const s = shot(i, t, T); const ch = s.ch;
  const LIFT = 170;
  const fit = cm => { const o = { ...cm, c: [cm.c[0], cm.c[1] - LIFT - 150] }; const hw = 540 / o.z, hh = 960 / o.z;
    o.c = [Math.min(1150 - hw, Math.max(-70 + hw, o.c[0])), Math.min(2044 - hh, Math.max(-124 + hh, o.c[1]))]; return o; };
  s.cam = fit(s.cam); const c = { ...s.cam };
  c.c = [c.c[0] + Math.sin(T * 0.7) * 3, c.c[1] + Math.sin(T * 0.9) * 2.5];
  const n = fit(shot(i, Math.min(t + 1 / 30, SH[i].dur - 0.001), T + 1 / 30).cam);
  const vx = (n.c[0] - s.cam.c[0]) * c.z, vy = (n.c[1] - s.cam.c[1]) * c.z, vz = (n.z - s.cam.z) * 260;
  const mb = Math.min(9, Math.hypot(vx, vy, vz) * 0.3);
  const mbF = mb > 2 ? `<filter id="mb" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="${Math.abs(vx) > Math.abs(vy) ? mb : mb * 0.15} ${Math.abs(vy) >= Math.abs(vx) ? mb : mb * 0.15}"/></filter>` : '';
  const closeO = clamp((c.z - 1.22) / 0.2);
  const bg = `<image href="${WIDE}" x="-70" y="-124" width="1220" height="2168" preserveAspectRatio="none"/>${closeO > 0 ? `<image href="${CLOSE}" x="-70" y="-124" width="1220" height="2168" preserveAspectRatio="none" opacity="${closeO}"/>` : ''}`;
  let w = '';
  const own = ch.own;
  // the box and its flying lid (behind everyone)
  if (ch.box) w += box(870, 1560, true) + (ch.lid ? lid(ch.lid.p[0], ch.lid.p[1], ch.lid.r) : lid(990, 1615, 380 % 360));
  // shadows
  for (const who of ['G', 'Z', 'M']) { const a = ch[who]; if (!a) continue; const x = a.x ?? HOME[who].x, y = who === 'G' && ch.gShadowY ? ch.gShadowY : (a.y ?? HOME[who].y), sc = a.s ?? HOME[who].s;
    w += shadowAt(x, who === 'G' ? Math.max(y, HOME.G.y) : y, 80 * sc); }
  const RX = ch.R.x ?? RHOME[0], RYg = RHOME[1] + (ch.R.y > RHOME[1] ? ch.R.y - RHOME[1] : 0);
  w += shadowAt(RX - 10, RYg, 70 * clamp(1 - (RHOME[1] - (ch.R.y ?? RHOME[1])) / 900) + 10, 0.24);
  const drawn = {};
  const pieces = [];
  // the coach and kids
  for (const who of ['G', 'Z', 'M']) {
    const a = ch[who]; if (!a) continue;
    const st = { ...a, face: a.face ?? HOME[who].face };
    if (who === 'G') st.style = C.make({ band: own.band === 'G', whistle: own.whistle === 'G' && !ch.whistleMouth && !(ch.whistleDrop > 0 && ch.whistleDrop < 1) });
    if (who === 'M' && a.hold && own.ball === 'M') st.ik = { ...(st.ik || {}), l: [(a.x ?? HOME.M.x) - 80, (a.y ?? HOME.M.y) - 250] };
    drawn[who] = actor(who, st, T);
    let svg = drawn[who].svg;
    const f = st.face;
    if (who === 'G') {
      if (own.clip === 'G') svg += C.clipboard(drawn.G.rhand[0] - 18, drawn.G.rhand[1] + 30, 0.9, -8);
      if (ch.whistleMouth) { const m = drawn.G.mouth; svg += `<path d="M${drawn.G.head[0] - 30} ${drawn.G.head[1] + 110} L${m[0]} ${m[1] + 8} M${drawn.G.head[0] + 30} ${drawn.G.head[1] + 110} L${m[0]} ${m[1] + 8}" stroke="#e8393b" stroke-width="5"/>` + C.whistle(m[0] - 26, m[1] + 6, 0.85, 180); }
      if (ch.whistleDrop > 0 && ch.whistleDrop < 1) { const m = drawn.G.mouth, ch2 = [drawn.G.head[0] + 4, drawn.G.head[1] + 220]; const p = L2(m, ch2, eout(ch.whistleDrop));
        svg += C.whistle(p[0], p[1] + Math.sin(ch.whistleDrop * 9) * 10 * (1 - ch.whistleDrop), 0.85, lerp(180, 20, ch.whistleDrop)); }
    }
    if (who === 'Z' && ch.zclaw) svg += claw([drawn.Z.rhand[0] + 4, drawn.Z.rhand[1] - 14], -70 + Math.sin(T * 7) * 12, 0.2 + 0.6 * Math.abs(Math.sin(T * 9)), 0.95);
    if (who === 'M' && a.hold && own.ball === 'M') svg += ball(drawn.M.lhand[0] - 6, drawn.M.lhand[1] + 22, 0.95, T * 20);
    pieces.push([who, svg]);
  }
  // the robot (with afterimages on a fast zip)
  const ro = { x: RHOME[0], y: RHOME[1], ...ch.R, band: own.band === 'R', whistle: own.whistle === 'R', blink: blinkAt(T, 0.9) };
  const rd = robot(ro, T);
  let rs = '';
  if (ch.R.blur > 0.2) for (const k of [3, 2, 1]) { const gx = ro.x - (ch.R.zipDir || 1) * k * 55 * ch.R.blur; rs += robot({ ...ro, x: gx, op: 0.12 * (4 - k) }, T).svg; }
  rs += rd.svg;
  if (own.clip === 'R') rs += C.clipboard(rd.rhand[0], rd.rhand[1] - 20, 0.8, 12);
  if (own.ball === 'R') rs += ball(rd.lhand[0], rd.lhand[1] - 26, 0.85, 0);
  if (own.shoe === 'R') rs += sneaker(rd.head[0] + 92 * (ro.f || 1), rd.head[1] + 40, 0.8, 30 * (ro.f || 1), ro.f || 1);
  if (ch.claw !== undefined && ch.claw < 1 && drawn.Z) { const p = arc([drawn.Z.rhand[0], drawn.Z.rhand[1] - 14], rd.rhand, ch.claw, 140); rs += claw(p, ch.claw * 720, 0.4, 0.95); }
  // things in flight (S5): they come back to the coach from behind her (so nothing crosses her face), except the ball,
  // which loops high over her head and bonks it from above
  let flyB = '', flyF = '';
  for (const it of ch.fly) {
    const G = drawn.G; if (!G) continue;
    if (it.k === 'clip') { const p = arc(rd.rhand, [G.rhand[0] - 18, G.rhand[1] + 30], it.u, 200); flyB += C.clipboard(p[0], p[1], 0.85, it.u * 360); }
    if (it.k === 'whistle') { const p = arc(rd.top, [G.head[0] + 4, G.head[1] + 220], it.u, 260); flyB += C.whistle(p[0], p[1], 0.85, it.u * 540); }
    if (it.k === 'band') { const p = arc(rd.head, [G.head[0], G.head[1] - 120 * HOME.G.s], it.u, 300); flyB += bandAt(p[0], p[1], lerp(0.5, HOME.G.s, it.u), (1 - it.u) * 400); }
    if (it.k === 'shoe') { const p = arc([rd.head[0] + 92, rd.head[1] + 40], [G.head[0] + 40, HOME.G.y - 10], it.u, 240); flyB += sneaker(p[0], p[1], lerp(0.8, 0.95, it.u), it.u * 360, -1); }
    if (it.k === 'ball') { const p = arc([rd.lhand[0], rd.lhand[1] - 26], [G.head[0], G.head[1] - 130], it.u, 600); flyF += ball(p[0], p[1], 0.9, it.u * 500); }
    if (it.k === 'ball2') { const p = arc([G.head[0], G.head[1] - 130], [HOME.M.x - 80, HOME.M.y - 220], it.u, 220); flyF += ball(p[0], p[1], 0.9, 500 + it.u * 400); }
  }
  // draw order, back to front: Zoe, Max (his face stays clear of her ponytail), things flying behind the coach, the coach,
  // the robot (closest to the camera), then the ball
  const byWho = Object.fromEntries(pieces);
  w += (byWho.Z || '') + (byWho.M || '') + flyB + (byWho.G || '') + rs + flyF;
  for (const e of ch.fx) w += e;
  // the count of things taken: big numbers in a row above everyone's heads (screen space)
  const counts = ch.count.map(e => pop(540 + (e.n - 3) * 150, 700 - (e.n % 2) * 40, e.n, e.u)).join('');
  const sh = c.sh ? `translate(${Math.sin(T * 71) * c.sh},${Math.cos(T * 53) * c.sh})` : '';
  const defs = `<defs>${mbF}<radialGradient id="vig" cx="50%" cy="48%" r="75%"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#1d2b10" stop-opacity=".3"/></radialGradient></defs>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${defs}<rect width="1080" height="1920" fill="#bfe3f5"/>
    <g ${mbF ? 'filter="url(#mb)"' : ''}><g transform="${sh} translate(540,960) scale(${c.z}) translate(${-c.c[0]},${-c.c[1]})">${bg}<g transform="translate(0,${-LIFT})">${w}</g></g></g>
    <rect width="1080" height="1920" fill="#ffd98a" opacity=".07"/><rect width="1080" height="1920" fill="url(#vig)"/>
    ${counts}${hook(T)}${caption(T)}${transition(T)}</svg>`;
}
function transition(T) { for (let k = 1; k < SH.length; k++) { const d = T - SH[k].start; if (d >= 0 && d < 0.07) return `<rect width="1080" height="1920" fill="#000" opacity="${0.25 * (1 - d / 0.07)}"/>`; } return ''; }
function hook(T) {
  if (T > SH[0].start + 2.95) return '';
  const words = LINES[0][1].split(' '), v = VO[0], st = SH[0].vo; let o = '';
  const rows = [words.slice(0, 4), words.slice(4, 7), words.slice(7)];
  let idx = 0;
  rows.forEach((row, r) => { let spans = ''; row.forEach(wd => { const at = st + idx / words.length * v; const a = clamp((T - at) / 0.12);
      spans += `<tspan opacity="${a}" fill="${/robot|EVERYTHING/.test(wd) ? '#7fe8ff' : '#fff'}">${wd} </tspan>`; idx++; });
    const size = r === 1 ? 92 : 80;
    o += `<text x="540" y="${250 + r * 104}" font-family="Luckiest Guy" font-size="${size}" text-anchor="middle" stroke="#1d2b3a" stroke-width="16" paint-order="stroke" stroke-linejoin="round">${spans}</text>`; });
  const fade = 1 - clamp((T - SH[0].start - 2.55) / 0.4);
  return `<g opacity="${fade}">${o}</g>`;
}
const COL = { G: '#7fc8ff', M: '#ffb04a', Z: '#c9b3ff', N: '#9df07a' };
function caption(T) {
  for (let i = 1; i < SH.length; i++) { const sc = SH[i], v = VO[i]; if (T < sc.vo || T > sc.vo + v + 0.35) continue;
    const words = LINES[i][1].split(' '); const tot = words.reduce((a, w) => a + w.length + 2, 0); const p = (T - sc.vo) / v * tot;
    let c = 0, k = 0; const startOf = []; for (let j = 0; j < words.length; j++) { startOf.push(c); c += words[j].length + 2; }
    for (k = 0; k < words.length - 1; k++) if (startOf[k + 1] > p) break;
    const g = Math.floor(k / 3) * 3, grp = words.slice(g, g + 3);
    const spans = grp.map((w, j) => { const idx = g + j; if (startOf[idx] > p + 0.01) return `<tspan fill="#fff" opacity="0">${w}</tspan>`; return `<tspan fill="${idx === k ? COL[LINES[i][0]] : '#fff'}">${w}</tspan>`; }).join(' ');
    const fit = Math.min(1, 940 / (grp.join(' ').length * 50)), age = (p - startOf[k]) / tot * v, sc2 = fit * (1 + 0.18 * Math.max(0, 1 - age / 0.12)), rot = (hash(i * 10 + g) - 0.5) * 4;
    return `<g transform="translate(540,330) rotate(${rot}) scale(${sc2})"><text x="0" y="9" font-family="Luckiest Guy" font-size="88" text-anchor="middle" fill="#000" stroke="#000" stroke-width="16" stroke-linejoin="round" opacity=".3">${spans.replace(/fill="[^"]*"/g, '')}</text>
      <text x="0" y="0" font-family="Luckiest Guy" font-size="88" text-anchor="middle" stroke="#000" stroke-width="16" paint-order="stroke" stroke-linejoin="round">${spans}</text></g>`;
  }
  return '';
}
module.exports = { frame, TOTAL, SH, VO };
