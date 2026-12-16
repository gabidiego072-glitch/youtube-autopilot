// "What if every puddle was a portal?" A rainy street. Max jumps into one puddle and pops out of another; Zoe
// joins in; the soaked mail carrier delivers by puddle ("Express delivery!")... until the sun comes out and the
// puddles dry up with a parcel stuck half way. Zoe waters a new puddle: the parcel pops out. The carrier winks.
const fs = require('fs');
const R = require('../../lib/rig2.js');
const O = require('../../lib/outfits.js');
const K = R.K;
const LINES = JSON.parse(fs.readFileSync('lines.json', 'utf8'));
const AMP = JSON.parse(fs.readFileSync('amp.json', 'utf8'));
const VO = AMP.map(a => a.length / 30);
const DUR = [3.2, 2.4, 3.0, 2.8, 3.0, 2.2, 3.0, 3.2, 3.0, 2.8];
const OFF = [0.2, 0.25, 0.2, 0.25, 0.35, 0.2, 0.25, 0.3, 0.2, 0.3];
const SH = []; { let a = 0; DUR.forEach((d, i) => { SH.push({ start: a, vo: a + OFF[i], dur: d }); a += d; }); }
const TOTAL = SH[SH.length - 1].start + SH[SH.length - 1].dur;
const t0 = i => SH[i].start;
const img = f => 'data:image/jpeg;base64,' + fs.readFileSync(f).toString('base64');
const WIDE = img('../../backgrounds/rain_street_wide.jpg'), CLOSE = img('../../backgrounds/rain_street_close.jpg');

// ---------- maths
const clamp = x => x < 0 ? 0 : x > 1 ? 1 : x;
const ease = x => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const eout = x => 1 - Math.pow(1 - clamp(x), 3);
const back = x => { x = clamp(x); const c = 1.6; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const lerp = (a, b, x) => a + (b - a) * x;
const L2 = (a, b, x) => [lerp(a[0], b[0], x), lerp(a[1], b[1], x)];
const prog = (t, a, b) => clamp((t - a) / (b - a));
const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
function track(keys, t, fn = ease) {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) { const [ta, a] = keys[i - 1], [tb, b] = keys[i]; const x = fn((t - ta) / (tb - ta)); return Array.isArray(a) ? L2(a, b, x) : lerp(a, b, x); }
  return keys[keys.length - 1][1];
}
function poseAt(keys, t, d = 0.3) {
  let cur = R.POSES[keys[0][1]];
  for (let i = 1; i < keys.length; i++) { if (t < keys[i][0]) break; cur = R.lerpPose(cur, R.POSES[keys[i][1]], back((t - keys[i][0]) / d)); }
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
function walk(P, t, amp = 22) { const s = Math.sin(t * 9); return { ...P, ll: [s * amp, Math.max(0, -s) * 36], rl: [-s * amp, Math.max(0, s) * 36], la: [P.la[0] - s * 14, P.la[1]], ra: [P.ra[0] + s * 14, P.ra[1]] }; }

// ---------- cast (raincoats for the kids, the mail carrier from the job wardrobe)
const STY = {
  Z: { shirt: '#ffd23b', hair: 'pony', scarf: '#ff6f91' },
  M: { shirt: '#ff8a1f', scarf: '#3f7fe0' },
  G: O.JOBS.mail_carrier.style,
};
const SEED = { G: 0.4, M: 1.3, Z: 2.1 };
const HOME = { Z: { x: 300, y: 1470, s: 0.86, face: 1 }, M: { x: 790, y: 1450, s: 0.88, face: -1 }, G: { x: 640, y: 1330, s: 0.98, face: -1 } };
function actor(who, st, T) {
  const talk = st.talk ?? talkOf(who, T); const s0 = sacc(T, SEED[who] * 3);
  const look = st.look ? [st.look[0] + s0[0], st.look[1] + s0[1]] : undefined;
  return R.draw({ t: T, blink: blinkAt(T, SEED[who]), style: STY[who], talk, vis: 0.5 + 0.5 * Math.sin(T * 21 + SEED[who] * 5),
    browUp: Math.max(0, talk - 0.65) * 30, shadow: 0, ...HOME[who], ...st, look, pose: idle(st.pose, T, SEED[who]) });
}

// ---------- puddles: name -> centre and radius (world coords on the wide plate)
const PUD = { A: [230, 1500, 150], B: [820, 1560, 160], C: [520, 1700, 170], D: [930, 1760, 130], E: [560, 1400, 120], N: [430, 1580, 150], F: [130, 1415, 55] };
// a puddle: glassy sky reflection, rim, rain rings; dry = 0..1 shrinks it; glow = portal shimmer
function puddle(name, T, dry = 0, glow = 0) {
  const [x, y, r0] = PUD[name]; const r = r0 * (1 - dry); if (r < 3) return '';
  const ry = r * 0.3; const id = 'pg' + name;
  const blob = (k, g) => { const n = 14; let d = '';
    const pts = [...Array(n).keys()].map(j => { const a = j / n * 6.283; const q = 1 + g * (hash(j * 7 + x) - 0.5) * 0.35; return [x + Math.cos(a) * r * k * q, y + Math.sin(a) * ry * k * q]; });
    pts.forEach((p, j) => { const nx = pts[(j + 1) % n]; const m = [(p[0] + nx[0]) / 2, (p[1] + nx[1]) / 2]; d += j ? ` Q${p[0]} ${p[1]} ${m[0]} ${m[1]}` : `M${(pts[n - 1][0] + p[0]) / 2} ${(pts[n - 1][1] + p[1]) / 2} Q${p[0]} ${p[1]} ${m[0]} ${m[1]}`; });
    return d + 'Z'; };
  let o = `<radialGradient id="${id}" cx="50%" cy="30%" r="75%"><stop offset="0" stop-color="#d9efff" stop-opacity=".85"/><stop offset=".6" stop-color="#7fb0d8" stop-opacity=".75"/><stop offset="1" stop-color="#3e6d96" stop-opacity=".8"/></radialGradient>
    <path d="${blob(1.08, 1)}" fill="#2b3f55" opacity=".28"/>
    <path d="${blob(1, 1)}" fill="url(#${id})" stroke="#2a3f55" stroke-width="3" stroke-opacity=".55"/>
    <path d="M${x - r * 0.5} ${y - ry * 0.55} Q${x - r * 0.25} ${y - ry * 0.85} ${x + r * 0.05} ${y - ry * 0.8}" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round" opacity=".55"/>`;
  if (glow > 0) o += `<ellipse cx="${x}" cy="${y}" rx="${r * (0.55 + 0.1 * Math.sin(T * 9))}" ry="${ry * (0.55 + 0.1 * Math.sin(T * 9))}" fill="none" stroke="#c9f3ff" stroke-width="6" opacity="${glow * 0.8}"/>
    <ellipse cx="${x}" cy="${y}" rx="${r * 0.3}" ry="${ry * 0.3}" fill="#e8fbff" opacity="${glow * 0.5}"/>`;
  if (dry < 0.5) for (let k = 0; k < 2; k++) { const u = (T * 1.3 + hash(k + x) + k * 0.5) % 1; const cx = x + (hash(Math.floor(T * 1.3 + k * 0.5) + x + k) - 0.5) * r; const cy = y + (hash(Math.floor(T * 1.3) + y + k) - 0.5) * ry;
    o += `<ellipse cx="${cx}" cy="${cy}" rx="${8 + u * 40}" ry="${(8 + u * 40) * 0.3}" fill="none" stroke="#e6f6ff" stroke-width="3" opacity="${(1 - u) * 0.8 * (1 - dry * 2)}"/>`; }
  return o;
}
// rings spreading out from a splash
function rings(name, u, s = 1) { if (u <= 0 || u >= 1) return ''; const [x, y, r] = PUD[name]; let o = '';
  for (let k = 0; k < 3; k++) { const v = clamp(u * 1.4 - k * 0.2); if (v <= 0 || v >= 1) continue;
    o += `<ellipse cx="${x}" cy="${y}" rx="${r * (0.3 + 0.9 * v) * s}" ry="${r * 0.3 * (0.3 + 0.9 * v) * s}" fill="none" stroke="#fff" stroke-width="${6 * (1 - v)}" opacity="${1 - v}"/>`; }
  return o; }
// drops flying up from a splash
function splash(name, u, s = 1) { if (u <= 0 || u >= 1) return ''; const [x, y, r] = PUD[name]; let o = '';
  for (let k = 0; k < 11; k++) { const a = -Math.PI * (0.1 + 0.8 * hash(k + x)); const sp = (220 + 260 * hash(k * 3 + y)) * s;
    const px = x + Math.cos(a) * sp * u * 0.9, py = y + Math.sin(a) * sp * u * 1.5 + 900 * u * u * s;
    o += `<ellipse cx="${px}" cy="${py}" rx="${(13 - 7 * u) * s}" ry="${(18 - 9 * u) * s}" fill="#d6efff" stroke="${K}" stroke-width="3" opacity="${1 - u * u}"/>`; }
  o += `<path d="M${x - r * 0.5} ${y} Q${x - r * 0.35} ${y - 130 * s * Math.sin(u * Math.PI)} ${x} ${y - 40 * s * Math.sin(u * Math.PI)} Q${x + r * 0.35} ${y - 130 * s * Math.sin(u * Math.PI)} ${x + r * 0.5} ${y}" fill="#d6efff" stroke="${K}" stroke-width="4" opacity="${1 - u}"/>`;
  return o; }

// ---------- props
function parcel(p, s = 1, rot = 0, col = '#c98d4e') {
  return `<g transform="translate(${p[0]},${p[1]}) rotate(${rot}) scale(${s})"><rect x="-46" y="-40" width="92" height="74" rx="6" fill="${col}" stroke="${K}" stroke-width="6"/>
    <path d="M-46 -6 H46 M0 -40 V34" stroke="#f2d39b" stroke-width="10"/><rect x="10" y="4" width="28" height="18" fill="#fff" stroke="${K}" stroke-width="3"/></g>`;
}
function letter(p, s = 1, rot = 0) {
  return `<g transform="translate(${p[0]},${p[1]}) rotate(${rot}) scale(${s})"><rect x="-38" y="-25" width="76" height="50" rx="4" fill="#fff" stroke="${K}" stroke-width="5"/>
    <path d="M-38 -25 L0 4 L38 -25" stroke="${K}" stroke-width="4" fill="none"/><rect x="20" y="-19" width="12" height="14" fill="#ff5a6e"/></g>`;
}
const PCOL = ['#c98d4e', '#b9774a', '#d9a35f', '#a86e3f'];
function stack(p, n, T, wob = 1) { let o = ''; // a wobbly stack of parcels held in both hands
  for (let k = 0; k < n; k++) o += parcel([p[0] + Math.sin(T * 3 + k) * 6 * k * wob, p[1] - 22 - k * 66], 0.82, Math.sin(T * 2.4 + k * 1.3) * 4 * wob, PCOL[k % 4]);
  return o; }
function can(p, tilt) { // a green watering can in Zoe's hand
  return `<g transform="translate(${p[0]},${p[1]}) rotate(${tilt})"><path d="M-30 -40 h70 l8 76 h-86z" fill="#4fbf6a" stroke="${K}" stroke-width="6" stroke-linejoin="round"/>
    <path d="M40 -10 L110 -60" stroke="${K}" stroke-width="16" stroke-linecap="round"/><path d="M40 -10 L110 -60" stroke="#4fbf6a" stroke-width="8" stroke-linecap="round"/>
    <ellipse cx="116" cy="-64" rx="14" ry="9" fill="#2f8f48" stroke="${K}" stroke-width="5" transform="rotate(-35 116 -64)"/>
    <path d="M-22 -40 Q4 -90 30 -40" stroke="${K}" stroke-width="7" fill="none"/></g>`;
}
const star = (x, y, s, o = 1, c = '#fffbe0') => `<path transform="translate(${x},${y}) scale(${s})" d="M0 -12 L3 -3 L12 0 L3 3 L0 12 L-3 3 L-12 0 L-3 -3Z" fill="${c}" opacity="${o}" stroke="${K}" stroke-width="${o > 0.3 ? 1.5 : 0}"/>`;
const shadowAt = (x, y, rx, o = 0.22) => `<ellipse cx="${x + 10}" cy="${y + 4}" rx="${rx}" ry="${rx * 0.17}" fill="#1f2f45" opacity="${o}"/>`;

// A trip through two puddles: jump into `a` (feet first, sink), pop out of `b`, land at `land`.
// Returns {x, y, sink (0 above .. 1 under), at: 'a'|'b', pose, air} for time t.
function hop(a, b, land, t, t1, t2, opts = {}) {
  const [ax, ay] = PUD[a], [bx, by] = PUD[b]; const jumpH = opts.h ?? 260; const H = 520;
  const up = t1 - 0.45; // take-off
  if (t < up) return { x: opts.from?.[0] ?? ax, y: opts.from?.[1] ?? ay - 10, sink: 0, at: null, pose: 'stand', air: 0 };
  if (t < t1) { const u = prog(t, up, t1); const fx = opts.from?.[0] ?? ax, fy = opts.from?.[1] ?? ay - 10;
    return { x: lerp(fx, ax, u), y: lerp(fy, ay, u) - Math.sin(u * Math.PI) * jumpH, sink: 0, at: null, pose: 'jump', air: 1 }; }
  if (t < t1 + 0.28) { const u = prog(t, t1, t1 + 0.28); return { x: ax, y: ay + u * u * H, sink: u, at: a, pose: 'cheer', air: 0 }; }
  if (t < t2) return { x: ax, y: ay + H, sink: 1, at: a, pose: 'cheer', air: 0, gone: true };
  if (t < t2 + 0.3) { const u = eout(prog(t, t2, t2 + 0.3)); return { x: bx, y: by + (1 - u) * H - u * 170, sink: 1 - u, at: b, pose: 'cheer', air: 1 }; }
  if (t < t2 + 0.6) { const u = prog(t, t2 + 0.3, t2 + 0.6); const l = land || [bx + 140, by - 30];
    return { x: lerp(bx, l[0], u), y: lerp(by - 170, l[1], u * u), sink: 0, at: null, pose: 'jump', air: 1 }; }
  const l = land || [bx + 140, by - 30];
  return { x: l[0], y: l[1], sink: 0, at: null, pose: 'cheer', air: 0, landed: t - t2 - 0.6 };
}

// ---------- shots
const P = n => R.POSES[n];
function shot(i, t, T) {
  const ch = {}; let cam, plate = false;
  const wet = { dry: 0, glow: 0 };
  ch.Z = { pose: P('stand'), fx: R.FACES.happy, look: [0.6, 0] };
  ch.M = { pose: P('stand'), fx: R.FACES.happy, look: [-0.6, 0] };
  ch.pud = ['A', 'B', 'C', 'D', 'E'];
  switch (i) {
    case 0: { // hook: Max jumps into the puddle on the left... and pops out of the one on the right
      const h = hop('A', 'B', [800, 1450], t, 1.05, 1.55, { from: [230, 1420] });
      ch.M = { x: h.x, y: h.y, pose: poseLag([[0, 'stand'], [0.5, 'duck'], [0.65, h.pose]], t), fx: faceAt([[0, 'grin'], [1.55, 'laugh']], t), look: t < 1.5 ? [0.4, 0.6] : [-0.5, -0.1], face: t < 1.5 ? 1 : -1, clip: h.at, sink: h.sink, gone: h.gone, talk: 0 };
      ch.Z = { x: 470, y: 1330, s: 0.8, pose: poseLag([[0, 'stand'], [1.0, 'point'], [1.75, 'shock']], t), fx: faceAt([[0, 'happy'], [1.0, 'curious'], [1.75, 'shock']], t), look: t < 1.5 ? [-0.8, 0.3] : [0.8, 0.2], face: t < 1.5 ? -1 : 1, hands: { r: 'point' } };
      ch.splashA = [1.05, 'A']; ch.splashB = [1.55, 'B'];
      wet.glow = prog(t, 0.8, 1.05) * (1 - prog(t, 1.9, 2.3));
      cam = { z: track([[0, 1.0], [3.2, 1.08]], t), c: track([[0, [530, 1290]], [3.2, [540, 1320]]], t) };
      break;
    }
    case 1: { // close on Zoe: "Max?! How are you over THERE?"
      ch.Z = { pose: gest(poseLag([[0, 'shock'], [0.3, 'point']], t), talkOf('Z', T), T, 'la'), fx: faceAt([[0, 'shock'], [0.7, 'curious']], t), look: [0.9, -0.05], hands: { r: 'point' } };
      ch.M = { pose: poseLag([[0, 'cool']], t), fx: R.FACES.smug, look: [-0.9, 0], x: 860, y: 1440 };
      ch.pud = [];
      plate = true;
      cam = { z: track([[0, 1.9], [2.4, 2.0]], t), c: [330, 1060] };
      break;
    }
    case 2: { // "Watch this!" — Max puffs his cheeks, dives into B... and pops up behind Zoe out of C
      const h = hop('B', 'C', [470, 1630], t, 1.35, 2.05, { from: [790, 1450], h: 200 });
      const puff = t > 0.75 && t < 1.7 ? 1 : 0;
      ch.M = { x: h.x, y: h.y, pose: gest(poseLag([[0, 'cool'], [0.6, 'fists'], [0.85, 'duck'], [0.9, h.pose]], t), talkOf('M', T) * 0.4, T, 'la'),
        fx: faceAt([[0, 'grin'], [2.05, 'laugh']], t), puff, look: [-0.7, 0], face: -1, clip: h.at, sink: h.sink, gone: h.gone };
      ch.Z = { x: 300, y: 1470, pose: poseLag([[0, 'stand'], [2.15, 'shock']], t), fx: faceAt([[0, 'curious'], [2.1, 'shock']], t), look: t < 2.1 ? [0.9, 0.2] : [0.6, 0.5], face: 1,
        y2: t > 2.1 && t < 2.45 ? -Math.sin(prog(t, 2.1, 2.45) * Math.PI) * 70 : 0 };
      ch.splashA = [1.35, 'B']; ch.splashB = [2.05, 'C'];
      wet.glow = prog(t, 1.1, 1.35) * (1 - prog(t, 2.3, 2.7));
      cam = { z: track([[0, 1.02], [3.0, 1.06]], t), c: track([[0, [560, 1360]], [3.0, [540, 1400]]], t) };
      break;
    }
    case 3: { // "My turn!" — Zoe hops E -> D, Max hops C -> A: a chain of splashes
      const hz = hop('E', 'D', [930, 1690], t, 0.95, 1.4, { from: [300, 1470], h: 280 });
      const hm = hop('C', 'A', [250, 1440], t, 1.45, 1.9, { from: [470, 1630], h: 180 });
      ch.Z = { x: hz.x, y: hz.y, pose: gest(poseLag([[0, 'cheer'], [0.4, 'duck'], [0.5, hz.pose]], t), talkOf('Z', T) * 0.4, T, ''), fx: faceAt([[0, 'grin'], [1.4, 'laugh']], t),
        look: [0.6, 0.3], face: t < 1.4 ? 1 : -1, clip: hz.at, sink: hz.sink, gone: hz.gone, s: 0.86 };
      ch.M = { x: hm.x, y: hm.y, pose: poseLag([[0, 'cheer'], [0.95, 'duck'], [1.0, hm.pose]], t), fx: faceAt([[0, 'laugh']], t), look: [0, 0.5], face: -1, clip: hm.at, sink: hm.sink, gone: hm.gone };
      ch.splashA = [0.95, 'E']; ch.splashB = [1.4, 'D']; ch.splashC = [1.45, 'C']; ch.splashD = [1.9, 'A'];
      wet.glow = 0.6 * prog(t, 0.6, 0.95) * (1 - prog(t, 2.1, 2.5));
      cam = { z: track([[0, 0.96], [2.8, 1.0]], t), c: track([[0, [560, 1430]], [2.8, [560, 1450]]], t) };
      break;
    }
    case 4: { // the mail carrier trudges in under the rain with a teetering tower of parcels
      const arrive = 1.7;
      const x = lerp(1080, 690, ease(prog(t, 0, arrive)));
      let pose = poseLag([[0, 'holdc']], t); if (t < arrive) pose = walk(pose, t * 1.2, 16);
      ch.G = { x, pose: gest(pose, talkOf('G', T) * 0.3, T, ''), fx: faceAt([[0, 'worry'], [arrive + 0.5, 'sheepish']], t), look: [-0.6, -0.3], sweat: 1, hands: { l: 'open', r: 'open' } };
      ch.G.ik = { l: [x - 200, 1200], r: [x - 110, 1190] };
      ch.gStack = 5;
      ch.Z = { x: 930, y: 1690, pose: P('stand'), fx: R.FACES.curious, look: [-0.4, -0.6], face: -1 };
      ch.M = { x: 250, y: 1440, pose: P('stand'), fx: R.FACES.curious, look: [0.8, -0.3], face: 1 };
      cam = { z: track([[0, 1.0], [3.0, 1.12]], t), c: track([[0, [620, 1260]], [3.0, [660, 1200]]], t) };
      break;
    }
    case 5: { // Max: "Use the puddles!" — closer, pointing down at the puddle
      ch.M = { x: 330, y: 1450, pose: gest(poseLag([[0, 'stand'], [0.15, 'point_down']], t), talkOf('M', T), T, 'la'), fx: faceAt([[0, 'grin']], t), look: [0.7, 0.2], face: 1, hands: { r: 'point' } };
      ch.G = { x: 690, pose: poseLag([[0, 'holdc']], t), fx: faceAt([[0, 'sheepish'], [1.3, 'curious']], t), look: [-0.8, 0.4], hands: { l: 'open', r: 'open' } };
      ch.G.ik = { l: [490, 1200], r: [580, 1190] };
      ch.gStack = 5;
      ch.Z = null;
      wet.glow = 0.7 * prog(t, 0.6, 1.0);
      ch.pud = ['A', 'E'];
      cam = { z: track([[0, 1.35], [2.2, 1.45]], t), c: track([[0, [510, 1180]], [2.2, [520, 1200]]], t) };
      break;
    }
    case 6: { // "Express delivery!" — he drops parcel after parcel into the puddle; they pop out on a doorstep far away
      const drops = [0.55, 0.95, 1.3, 1.62, 1.92];
      const left = drops.filter(d => t < d).length;
      ch.G = { x: 690, pose: gest(poseLag([[0, 'holdc'], [0.4, 'offer'], [2.2, 'cheer']], t), talkOf('G', T) * 0.5, T, ''), fx: faceAt([[0, 'grin'], [2.1, 'laugh']], t), look: [-0.4, 0.6], hands: { l: 'open', r: 'open' } };
      ch.G.ik = t < 2.2 ? { l: [490, 1200], r: [580, 1190] } : undefined;
      ch.gStack = t < 2.2 ? left : 0;
      ch.drops = drops;
      ch.M = { x: 330, y: 1450, pose: poseLag([[0, 'point_down'], [1.0, 'cheer']], t), fx: R.FACES.laugh, look: [0.6, 0.3], face: 1 };
      ch.Z = { x: 930, y: 1690, pose: poseLag([[0, 'stand'], [1.2, 'cheer']], t), fx: R.FACES.laugh, look: [-0.6, -0.3], face: -1 };
      ch.pud = ['A', 'B', 'C', 'D', 'E'];
      wet.glow = 0.8;
      cam = { z: track([[0, 1.0], [2.0, 1.0], [3.0, 1.04]], t), c: track([[0, [600, 1300]], [3.0, [560, 1290]]], t) };
      break;
    }
    case 7: { // "But then... the sun came out." Rain stops, the puddles dry up — a parcel stuck half way out of the ground
      const sun = prog(t, 0.3, 1.6);
      ch.sun = sun; wet.dry = ease(prog(t, 1.0, 2.6));
      ch.G = { x: 690, pose: poseLag([[0, 'cheer'], [1.2, 'shock']], t), fx: faceAt([[0, 'laugh'], [1.3, 'worry']], t), look: [-0.3, 0.7] };
      ch.M = { x: 330, y: 1450, pose: poseLag([[0, 'cheer'], [1.4, 'shock']], t), fx: faceAt([[0, 'laugh'], [1.5, 'shock']], t), look: [0.4, 0.4], face: 1 };
      ch.Z = { x: 930, y: 1690, pose: poseLag([[0, 'stand'], [1.0, 'look_up'], [2.0, 'shock']], t), fx: faceAt([[0, 'curious'], [2.0, 'shock']], t), look: t < 2.0 ? [-0.3, -1] : [-0.6, 0.3], face: -1 };
      ch.stuck = 1; ch.pud = ['A', 'B', 'C', 'D', 'E', 'N'];
      cam = { z: track([[0, 1.0], [1.6, 1.0], [3.2, 1.18]], t), c: track([[0, [600, 1300]], [1.6, [600, 1300]], [3.2, [560, 1440]]], t) };
      break;
    }
    case 8: { // "Don't worry, I got this!" — Zoe waters a brand-new puddle; the parcel pops out into the carrier's arms
      const pour = [0.9, 1.9], pop = 2.15;
      ch.sun = 1; wet.dry = 1;
      ch.newPud = ease(prog(t, pour[0] + 0.1, pour[1]));
      ch.Z = { x: 300, y: 1480, pose: gest(poseLag([[0, 'stand'], [0.5, 'offer']], t), talkOf('Z', T) * 0.5, T, 'la'), fx: faceAt([[0, 'grin']], t), look: [0.6, 0.5], face: 1 };
      ch.can = t > pour[0] && t < pour[1] + 0.2 ? 35 : 0;
      ch.Z.ik = { r: [410, 1300] };
      ch.G = { x: 690, pose: poseLag([[0, 'stand'], [pop - 0.25, 'offer'], [pop + 0.15, 'holdc']], t), fx: faceAt([[0, 'worry'], [pop, 'shock'], [pop + 0.3, 'laugh']], t), look: [-0.5, 0.5], hands: { l: 'open', r: 'open' } };
      if (t > pop + 0.1) ch.G.ik = { l: [630, 1140], r: [740, 1140] };
      ch.popParcel = pop;
      ch.M = { x: 960, y: 1600, pose: poseLag([[0, 'stand'], [pop + 0.1, 'cheer']], t), fx: faceAt([[0, 'curious'], [pop, 'laugh']], t), look: [-0.6, -0.3], face: -1 };
      ch.stuck = t < pop ? 1 : 0;
      cam = { z: track([[0, 1.15], [3.0, 1.1]], t), c: track([[0, [500, 1360]], [3.0, [540, 1320]]], t) };
      break;
    }
    case 9: { // "Best route ever!" — he winks; the kids cheer; Max puffs his cheeks and jumps into the new puddle (loop)
      const wink = t > 0.75 && t < 1.3 ? 1 : 0;
      ch.sun = 1; wet.dry = 1; ch.newPud = 1;
      ch.G = { x: 690, pose: gest(poseLag([[0, 'holdc'], [0.6, 'cool']], t), talkOf('G', T) * 0.5, T, 'la'), fx: faceAt([[0, 'laugh'], [0.7, 'smug']], t), wink, look: [-0.7, 0.1], hands: { r: 'open' } };
      ch.gParcel = true;
      const h = hop('N', 'N', [430, 1470], t, 2.2, 9, { from: [960, 1600], h: 300 });
      ch.M = { x: h.x, y: h.y, pose: poseLag([[0, 'cheer'], [1.5, 'duck'], [1.6, h.pose]], t), fx: faceAt([[0, 'laugh'], [1.4, 'grin']], t), puff: t > 1.5 ? 1 : 0, look: [-0.4, 0.4], face: -1, clip: h.at, sink: h.sink, gone: h.gone };
      ch.Z = { x: 300, y: 1480, pose: poseLag([[0, 'cheer']], t), fx: R.FACES.laugh, look: [0.6, -0.1], face: 1 };
      ch.splashA = [2.2, 'N'];
      wet.glow = 0; ch.pud = [];
      cam = { z: track([[0, 1.25], [1.2, 1.35], [2.0, 1.1]], t), c: track([[0, [640, 1130]], [1.2, [650, 1080]], [2.0, [560, 1300]]], t) };
      break;
    }
  }
  return { cam, ch, plate, wet };
}

// ---------- weather
function rain(T, amt, near) {
  if (amt <= 0) return ''; let o = ''; const n = Math.round((near ? 16 : 90) * amt);
  for (let k = 0; k < n; k++) { const sp = near ? 2600 : 1500 + hash(k) * 700; const x = (hash(k + 11 + (near ? 500 : 0)) * 1240 + T * 180) % 1240 - 80;
    const y = (hash(k + 3 + (near ? 500 : 0)) * 2100 + T * sp) % 2100 - 80; const l = near ? 120 : 40 + hash(k + 7) * 40;
    o += `<path d="M${x} ${y} l${-l * 0.12} ${l}" stroke="#e6f2ff" stroke-width="${near ? 5 : 2.5}" stroke-linecap="round" opacity="${(near ? 0.45 : 0.6) * amt}"/>`; }
  return o;
}
function sunFx(T, s) {
  if (s <= 0) return '';
  const SUN = [960, -40];
  const rays = [...Array(12).keys()].map(k => { const a = k / 12 * 6.28 + T * 0.05; return `<path d="M${SUN[0]} ${SUN[1]} L${SUN[0] + Math.cos(a - 0.05) * 2400} ${SUN[1] + Math.sin(a - 0.05) * 2400} L${SUN[0] + Math.cos(a + 0.05) * 2400} ${SUN[1] + Math.sin(a + 0.05) * 2400}Z" fill="#fff4c8" opacity="${0.09 * s}"/>`; }).join('');
  return `<radialGradient id="sg"><stop offset="0" stop-color="#fffbe6" stop-opacity="${0.9 * s}"/><stop offset="1" stop-color="#ffe9a0" stop-opacity="0"/></radialGradient>
    <circle cx="${SUN[0]}" cy="${SUN[1]}" r="${520 + Math.sin(T * 1.3) * 20}" fill="url(#sg)"/>${rays}`;
}

function drawSunk(svg, name, sink, id) { // clip a character at the puddle's waterline while it sinks or rises
  if (!name) return svg; const [x, y] = PUD[name];
  return `<clipPath id="${id}" clipPathUnits="userSpaceOnUse"><rect x="-2000" y="-4000" width="5000" height="${4000 + y}"/></clipPath><g clip-path="url(#${id})">${svg}</g>`;
}

function frame(T) {
  let i = SH.length - 1; for (let k = 0; k < SH.length; k++) if (T < SH[k].start + SH[k].dur) { i = k; break; }
  const t = T - SH[i].start; const s = shot(i, t, T); const ch = s.ch;
  const LIFT = 170;
  const fit = cm => { const o = { ...cm, c: [cm.c[0], cm.c[1] - LIFT] }; if (!s.plate) { const hw = 540 / o.z, hh = 960 / o.z;
    o.c = [Math.min(1150 - hw, Math.max(-70 + hw, o.c[0])), Math.min(2044 - hh, Math.max(-124 + hh, o.c[1]))]; } return o; };
  s.cam = fit(s.cam); const c = { ...s.cam };
  c.c = [c.c[0] + Math.sin(T * 0.7) * 3, c.c[1] + Math.sin(T * 0.9) * 2.5];
  const n = fit(shot(i, Math.min(t + 1 / 30, SH[i].dur - 0.001), T + 1 / 30).cam);
  const vx = (n.c[0] - s.cam.c[0]) * c.z, vy = (n.c[1] - s.cam.c[1]) * c.z, vz = (n.z - s.cam.z) * 260;
  const mb = Math.min(9, Math.hypot(vx, vy, vz) * 0.3);
  const mbF = mb > 2 ? `<filter id="mb" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="${Math.abs(vx) > Math.abs(vy) ? mb : mb * 0.15} ${Math.abs(vy) >= Math.abs(vx) ? mb : mb * 0.15}"/></filter>` : '';
  const sun = ch.sun || 0;
  let plateSvg = '';
  if (s.plate) { const k = 1.2, w = 941 * 1.1477 * k, h = 1672 * 1.1477 * k; plateSvg = `<image href="${CLOSE}" x="${540 - w / 2 - (c.c[0] - 540) * 0.2}" y="${960 - h / 2 + 60}" width="${w}" height="${h}" preserveAspectRatio="none" filter="url(#dof)"/>`; }
  const m = [1 + 0.16 * sun, 0.05 * sun, 1 + 0.1 * sun, 0.04 * sun, 1 - 0.06 * sun];
  let bg = s.plate ? '' : `<filter id="sunf"><feColorMatrix type="matrix" values="${m[0]} 0 0 0 ${m[1]}  0 ${m[2]} 0 0 ${m[3]}  0 0 ${m[4]} 0 0  0 0 0 1 0"/></filter>
    <image href="${WIDE}" x="-70" y="-124" width="1220" height="2168" preserveAspectRatio="none" filter="url(#sunf)"/>`;
  if (!s.plate && sun > 0) bg += sunFx(T, sun);
  let w = '';
  // puddles on the ground (behind everyone)
  if (!s.plate) {
    for (const p of ch.pud) w += puddle(p, T, s.wet.dry, s.wet.glow);
    if (ch.drops) w += puddle('F', T, 0, s.wet.glow);
    if (ch.newPud) w += puddle('N', T, 1 - ch.newPud, 0);
    if (ch.stuck) { const [nx, ny] = PUD.N; w += `<clipPath id="stk" clipPathUnits="userSpaceOnUse"><rect x="0" y="0" width="2000" height="${ny + 6}"/></clipPath><g clip-path="url(#stk)">${parcel([nx + 10, ny - 8], 1.25, 22, PCOL[1])}</g>`
      + `<path d="M${nx - 80} ${ny + 4} Q${nx} ${ny + 22} ${nx + 90} ${ny + 2}" stroke="#4a3a2e" stroke-width="7" fill="none" opacity="${s.wet.dry}"/>`; }
    if (ch.popParcel) { const u = prog(t, ch.popParcel, ch.popParcel + 0.5); if (u > 0 && u < 1) w += parcel(L2([440, 1560], [690, 1110], eout(u)).map((v, k) => k ? v - Math.sin(u * Math.PI) * 220 : v), 0.85, 360 * u, PCOL[1]) + splash('N', u * 1.2, 0.7); }
  }
  const order = ['G', 'Z', 'M'];
  for (const who of order) { const a = ch[who]; if (!a || a.gone || a.clip) continue; const x = a.x ?? HOME[who].x, y = a.y ?? HOME[who].y, sc = a.s ?? HOME[who].s; w += shadowAt(x, y, 80 * sc); }
  const drawn = {};
  // ripples & splashes under the characters
  for (const key of ['splashA', 'splashB', 'splashC', 'splashD']) { const sp = ch[key]; if (!sp) continue; w += rings(sp[1], prog(t, sp[0], sp[0] + 0.9)); }
  for (const who of order) {
    const a = ch[who]; if (!a || a.gone) continue;
    const f = a.face ?? HOME[who].face;
    const st = { ...a, face: f }; if (a.y2) st.y = (a.y ?? HOME[who].y) + a.y2;
    drawn[who] = actor(who, st, T);
    let svg = drawn[who].svg;
    if (who === 'G' && ch.gStack) svg = stack(L2(drawn.G.lhand, drawn.G.rhand, 0.5), ch.gStack, T) + svg;
    if (who === 'G' && ch.gParcel) svg += parcel([drawn.G.lhand[0] + 40, drawn.G.lhand[1] - 20], 0.85, -6, PCOL[1]);
    if (who === 'Z' && ch.can) svg += can(drawn.Z.rhand, ch.can);
    w += a.clip ? drawSunk(svg, a.clip, a.sink, 'clip' + who) : svg;
    if (a.clip && a.sink > 0) { const [px, py, pr] = PUD[a.clip]; w += `<ellipse cx="${px}" cy="${py}" rx="${pr * 0.5}" ry="${pr * 0.13}" fill="none" stroke="#fff" stroke-width="6" opacity=".85"/>`; }
  }
  for (const key of ['splashA', 'splashB', 'splashC', 'splashD']) { const sp = ch[key]; if (!sp) continue; w += splash(sp[1], prog(t, sp[0], sp[0] + 0.6)); }
  // water from the can
  if (ch.can && drawn.Z) { const sp = [drawn.Z.rhand[0] + 95, drawn.Z.rhand[1] - 30]; for (let k = 0; k < 7; k++) { const u = (T * 2.5 + k / 7) % 1; w += `<circle cx="${sp[0] + 20 * u + Math.sin(k) * 6}" cy="${sp[1] + 230 * u * u + 20 * u}" r="${7 - 3 * u}" fill="#bfe3ff" stroke="${K}" stroke-width="2"/>`; } }
  // parcels dropped into the puddle E... and popping out on the bakery's doorstep, far away
  if (ch.drops) ch.drops.forEach((d, k) => {
    const u = prog(t, d, d + 0.35); const dest = PUD.E;
    const top = [535, 1170 - (4 - k) * 54];
    if (u > 0 && u < 1) w += parcel([lerp(top[0], dest[0], u), lerp(top[1], dest[1], u * u) - Math.sin(u * Math.PI) * 120], 0.82 * (1 - 0.35 * u * u), u * 120, PCOL[k % 4]);
    w += rings('E', prog(t, d + 0.3, d + 1.0)) + splash('E', prog(t, d + 0.3, d + 0.8), 0.6);
    const v = prog(t, d + 0.4, d + 0.8); // out of the little puddle by the bakery door, onto the doorstep
    if (v > 0) { const p = [lerp(130, 95 + k * 22, v), lerp(1415, 1395 - k * 30, v) - Math.sin(v * Math.PI) * 150]; w += parcel(p, 0.5, (1 - v) * 270, PCOL[k % 4]);
      w += rings('F', v); }
  });
  if (ch.G && ch.G.wink && drawn.G) { const h = drawn.G.head; w += star(h[0] - 140, h[1] - 90, 2.4 * Math.sin(prog(t, 0.75, 1.3) * Math.PI), 1, '#ffe36b'); }
  const rainAmt = i < 7 ? 1 : i === 7 ? 1 - prog(t, 0.2, 1.4) : 0;
  const sh = c.sh ? `translate(${Math.sin(T * 71) * c.sh},${Math.cos(T * 53) * c.sh})` : '';
  const tint = 0.16 * (1 - sun);
  const defs = `<defs><filter id="dof"><feGaussianBlur stdDeviation="2.5"/></filter>${mbF}
    <radialGradient id="vig" cx="50%" cy="48%" r="75%"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#14233d" stop-opacity="${0.4 - 0.15 * sun}"/></radialGradient></defs>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${defs}<rect width="1080" height="1920" fill="#9fc0dd"/>
    <g ${mbF ? 'filter="url(#mb)"' : ''}>${plateSvg}<g transform="${sh} translate(540,960) scale(${c.z}) translate(${-c.c[0]},${-c.c[1]})">${bg}<g transform="translate(0,${-LIFT})">${w}</g></g></g>
    ${rain(T, rainAmt, false)}${rain(T, rainAmt, true)}<rect width="1080" height="1920" fill="#5b7fb0" opacity="${tint}"/><rect width="1080" height="1920" fill="#ffcf73" opacity="${0.1 * sun}"/><rect width="1080" height="1920" fill="url(#vig)"/>
    ${hook(T)}${caption(T)}${transition(T)}</svg>`;
}
function transition(T) { for (let k = 1; k < SH.length; k++) { const d = T - SH[k].start; if (d >= 0 && d < 0.07) return `<rect width="1080" height="1920" fill="#000" opacity="${0.25 * (1 - d / 0.07)}"/>`; } return ''; }
// the hook question, written big in the first shot
function hook(T) {
  if (T > SH[0].start + 3.1) return '';
  const words = LINES[0][1].split(' '), v = VO[0], st = SH[0].vo; let o = '';
  const rows = [words.slice(0, 3), words.slice(3)];
  let idx = 0;
  rows.forEach((row, r) => { let spans = ''; row.forEach(wd => { const at = st + idx / words.length * v; const a = clamp((T - at) / 0.12);
      spans += `<tspan opacity="${a}" fill="${/puddle|portal/i.test(wd) ? '#7fe3ff' : '#fff'}">${wd} </tspan>`; idx++; });
    o += `<text x="540" y="${330 + r * 112}" font-family="Luckiest Guy" font-size="${r ? 96 : 88}" text-anchor="middle" stroke="#0f1d3a" stroke-width="16" paint-order="stroke" stroke-linejoin="round">${spans}</text>`; });
  const fade = 1 - clamp((T - SH[0].start - 2.7) / 0.4);
  return `<g opacity="${fade}">${o}</g>`;
}
const COL = { G: '#8fb4ff', M: '#ffb04a', Z: '#ffe36b', N: '#7fe3ff' };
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
