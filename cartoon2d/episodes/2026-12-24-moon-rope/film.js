// "What if you could pull the MOON down with a rope?" Christmas Eve in the snowy park. Max and Zoe have already lassoed
// the moon and pull it down: WHUMP, it lands in the snow, soft like a marshmallow. "Excuse me! I was STANDING on that!":
// an astronaut climbs over the top. But then... all the stars come down looking for their moon: they can't sleep without
// it. So everybody pushes it back, the little stars pull it up by the rope... and they leave the rope: a swing that hangs
// from the moon. Max tries a second rope, and a giant Christmas present comes down.
const fs = require('fs');
const R = require('../../lib/rig2.js');
const A = require('../../lib/interact.js');
const O = require('../../lib/outfits.js');
const K = R.K;
const LINES = JSON.parse(fs.readFileSync('lines.json', 'utf8'));
const AMP = JSON.parse(fs.readFileSync('amp.json', 'utf8'));
const VO = AMP.map(a => a.length / 30);
const DUR = [2.9, 2.4, 2.7, 2.8, 3.1, 2.4, 2.6, 2.9, 3.0, 3.4];
const OFF = [0.15, 0.1, 0.5, 0.65, 0.2, 0.4, 0.3, 0.2, 0.3, 0.3];
const SH = []; { let a = 0; DUR.forEach((d, i) => { SH.push({ start: a, vo: a + OFF[i], dur: d }); a += d; }); }
const TOTAL = SH[SH.length - 1].start + SH[SH.length - 1].dur;
const img = f => 'data:image/jpeg;base64,' + fs.readFileSync(f).toString('base64');
const WIDE = img('../../backgrounds/snow_night_wide.jpg'), CLOSE = img('../../backgrounds/snow_night_close.jpg');
// key moments (time inside the shot), shared with audio.py
const TUG = 0.62;                 // S0, S1: one tug every TUG seconds
const FALL1 = 1.15, LAND1 = 1.5;  // S1: the moon comes loose / WHUMP
const BOUNCE = 0.62;              // S2: Max bounces on it
const UP3 = 0.12, HOP3 = 0.5;     // S3: the astronaut's helmet comes up / she is on top
const RISE7 = 1.15;               // S7: the moon leaves the ground
const TUG9 = 2.05, BOX9 = 2.4;    // S9: Max tugs the second rope / the present lands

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
function track(keys, t, fn = ease) {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) { const [ta, a] = keys[i - 1], [tb, b] = keys[i]; const x = fn((t - ta) / (tb - ta)); return Array.isArray(a) ? L2(a, b, x) : lerp(a, b, x); }
  return keys[keys.length - 1][1];
}
const POS = { ...R.POSES,
  sitfall: { torso: -16, head: -8, la: [-90, -40], ra: [90, 40], ll: [60, 30], rl: [74, 40], crouch: 70 },
  poke: { torso: 10, head: 4, la: [-10, 10], ra: [78, 4], ll: [-8, 3], rl: [12, -3], crouch: 8 },
  cradle: { torso: 4, head: 12, la: [20, 70], ra: [30, 70], ll: [-6, 3], rl: [8, -3], crouch: 4 },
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

// ---------- cast and places
const STY = { Z: { shirt: '#7c5cff', hair: 'pony', scarf: '#ff4f8b' }, M: { shirt: '#ff8a1f', scarf: '#2fa8e0' }, G: { ...O.JOBS.astronaut.style, hair: 'bob', hairc: '#b5562a' } };
const SEED = { G: 0.4, M: 1.3, Z: 2.1 };
const GROUND = 1740;
const HOME = { M: { x: 330, y: GROUND, s: 0.95, face: 1 }, Z: { x: 160, y: GROUND - 14, s: 0.95, face: 1 }, G: { x: 860, y: GROUND, s: 0.9, face: -1 } };
function actor(who, st, T) {
  const talk = st.talk ?? talkOf(who, T); const s0 = sacc(T, SEED[who] * 3);
  const look = st.look ? [st.look[0] + s0[0], st.look[1] + s0[1]] : undefined;
  return R.draw({ t: T, blink: blinkAt(T, SEED[who]), style: STY[who], talk, vis: 0.5 + 0.5 * Math.sin(T * 21 + SEED[who] * 5),
    browUp: Math.max(0, talk - 0.65) * 30, shadow: 0, soft: 1, ...HOME[who], ...st, look, pose: idle(st.pose || POS.stand, T, SEED[who]) });
}
const shadowAt = (x, y, rx, o = 0.3) => `<ellipse cx="${x}" cy="${y + 4}" rx="${rx}" ry="${rx * 0.16}" fill="#1a2270" opacity="${o}"/>`;

// ---------- props
const SPK = 'M0 -16 L4 -4 L16 0 L4 4 L0 16 L-4 4 L-16 0 L-4 -4Z';
// the moon: x,y = its middle; fc: sleep | wake | giggle | happy | sad; rot in degrees; sq squashes it (-1..1); dent: a poke from the left, 0..1; rope: tied round it
function moon({ x, y, r, fc = 'sleep', rot = 0, sq = 0, dent = 0, dy = -0.1, rope = 1, spin = 0 }, T) {
  const k = r / 100, a0 = Math.PI + Math.asin(-dy), pts = [...Array(72)].map((_, q) => { const a = (q / 72) * Math.PI * 2, g = Math.atan2(Math.sin(a - a0), Math.cos(a - a0)), d = 100 - dent * 24 * Math.exp(-((g / 0.3) ** 2)); return `${(Math.cos(a) * d).toFixed(1)} ${(Math.sin(a) * d).toFixed(1)}`; });
  const shape = `M${pts.join(' L')}Z`;
  const eye = sd => { const ex = sd * 30;
    if (fc === 'sleep') return `<path d="M${ex - 13} -8 q13 12 26 0" stroke="${K}" stroke-width="5" fill="none" stroke-linecap="round"/>`;
    if (fc === 'giggle') return `<path d="M${ex - 13} -2 q13 -16 26 0" stroke="${K}" stroke-width="5.5" fill="none" stroke-linecap="round"/>`;
    const h = fc === 'wake' ? 17 : 13; return `<ellipse cx="${ex}" cy="-6" rx="10" ry="${h}" fill="${K}"/><circle cx="${ex + 3}" cy="${-6 - h * 0.4}" r="4" fill="#fff"/>${fc === 'sad' ? `<path d="M${ex - 14 * sd} -32 l${22 * sd} 7" stroke="${K}" stroke-width="5" stroke-linecap="round"/>` : ''}`; };
  const mouth = { sleep: `<path d="M-9 22 q9 8 18 0" stroke="${K}" stroke-width="5" fill="none" stroke-linecap="round"/>`, wake: `<ellipse cx="0" cy="28" rx="10" ry="13" fill="#7a2438" stroke="${K}" stroke-width="4.5"/>`,
    giggle: `<path d="M-20 16 Q0 22 20 16 Q16 44 0 44 Q-16 44 -20 16Z" fill="#7a2438" stroke="${K}" stroke-width="5" stroke-linejoin="round"/><path d="M-10 36 q10 -8 20 0 q-8 9 -20 0z" fill="#ff7f8f"/>`,
    happy: `<path d="M-16 18 q16 18 32 0" stroke="${K}" stroke-width="5.5" fill="none" stroke-linecap="round"/>`, sad: `<path d="M-13 32 q13 -14 26 0" stroke="${K}" stroke-width="5" fill="none" stroke-linecap="round"/>` }[fc];
  const cr = [[-58, -48, 15], [52, -58, 19], [68, 24, 11], [-62, 44, 13], [18, 70, 16], [-14, -76, 9], [-84, -4, 7]].map(([a, b, c]) => `<ellipse cx="${a}" cy="${b}" rx="${c}" ry="${c * 0.86}" fill="#e9cf86"/><path d="M${a - c * 0.8} ${b - c * 0.2} A${c} ${c * 0.86} 0 0 1 ${a + c * 0.8} ${b - c * 0.2}" stroke="#cfae62" stroke-width="3" fill="none"/>`).join('');
  const band = rope ? `<path d="M-99 50 Q0 82 99 46" stroke="${K}" stroke-width="13" fill="none"/><path d="M-99 50 Q0 82 99 46" stroke="#e8c98a" stroke-width="7" fill="none" stroke-dasharray="11 3"/>` : '';
  const z = fc === 'sleep' ? [0, 1, 2].map(q => { const u = ((T * 0.45 + q / 3) % 1); return `<text x="${70 + u * 50}" y="${-70 - u * 80}" font-family="Luckiest Guy" font-size="${18 + u * 20}" fill="#fff" opacity="${Math.sin(u * Math.PI)}">z</text>`; }).join('') : '';
  return `<circle cx="${x}" cy="${y}" r="${r * 1.9}" fill="url(#halo)"/><g transform="translate(${x},${y + r * sq * 0.18}) scale(${k * (1 + sq * 0.16)},${k * (1 - sq * 0.18)})">
    <g transform="rotate(${rot})"><path d="${shape}" fill="#fff0b8" stroke="${K}" stroke-width="${Math.max(3.4, 7 / k)}"/><clipPath id="mc"><path d="${shape}"/></clipPath><g clip-path="url(#mc)"><ellipse cx="34" cy="34" rx="104" ry="100" fill="none" stroke="#f3d98f" stroke-width="40" opacity=".55"/>${cr}${band}</g>
    <g transform="translate(${spin},${-6})">${eye(-1)}${eye(1)}<ellipse cx="-50" cy="16" rx="13" ry="8" fill="#ffb08a" opacity=".8"/><ellipse cx="50" cy="16" rx="13" ry="8" fill="#ffb08a" opacity=".8"/>${mouth}</g></g>${z}</g>`;
}
// a rope through a list of points (a soft curve), light twist on a dark outline
function rope(P, w = 1) {
  let d = `M${P[0]}`; for (let k = 1; k < P.length - 1; k++) { const m = [(P[k][0] + P[k + 1][0]) / 2, (P[k][1] + P[k + 1][1]) / 2]; d += ` Q${P[k]} ${k === P.length - 2 ? P[k + 1] : m}`; }
  if (P.length === 2) d += ` L${P[1]}`;
  return `<path d="${d}" stroke="${K}" stroke-width="${19 * w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="${d}" stroke="#e8c98a" stroke-width="${10 * w}" fill="none" stroke-linecap="round" stroke-dasharray="${17 * w} ${6 * w}"/>`;
}
// a little star with a face: wake | sad | yawn | sleep | pull
function star(x, y, r, fc, rot, T, q = 0) {
  const pts = [...Array(10)].map((_, k) => { const a = -Math.PI / 2 + k * Math.PI / 5, d = k % 2 ? 0.56 : 1; return [Math.cos(a) * 50 * d, Math.sin(a) * 50 * d]; });
  const eyes = fc === 'sleep' || fc === 'yawn' ? '<path d="M-17 -3 q6 6 12 0 M5 -3 q6 6 12 0" stroke="#222" stroke-width="4" fill="none" stroke-linecap="round"/>'
    : fc === 'pull' ? '<path d="M-17 -8 l10 5 l-10 5 M17 -8 l-10 5 l10 5" stroke="#222" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
      : '<circle cx="-11" cy="-3" r="5.4" fill="#222"/><circle cx="11" cy="-3" r="5.4" fill="#222"/><circle cx="-9" cy="-5" r="2" fill="#fff"/><circle cx="13" cy="-5" r="2" fill="#fff"/>';
  const m = { wake: '<ellipse cx="0" cy="12" rx="4" ry="5" fill="#222"/>', sad: '<path d="M-7 15 q7 -8 14 0" stroke="#222" stroke-width="4" fill="none" stroke-linecap="round"/>', yawn: `<ellipse cx="0" cy="12" rx="7" ry="${6 + 5 * Math.abs(Math.sin(T * 1.6 + q))}" fill="#7a2438" stroke="#222" stroke-width="3"/>`,
    sleep: '<path d="M-5 10 q5 5 10 0" stroke="#222" stroke-width="3.6" fill="none" stroke-linecap="round"/>', pull: '<path d="M-8 12 h16" stroke="#222" stroke-width="4" stroke-linecap="round"/>' }[fc];
  const tear = fc === 'sad' ? `<path d="M-13 6 q-5 9 0 12 q5 -3 0 -12z" fill="#7fd0ff" stroke="#222" stroke-width="2" transform="translate(0,${(T * 40 + q * 17) % 22})"/>` : '';
  return `<circle cx="${x}" cy="${y}" r="${r * 1.9}" fill="url(#shalo)"/><g transform="translate(${x},${y}) rotate(${rot}) scale(${r / 50})"><path d="M${pts.map(p => p.map(v => v.toFixed(1)).join(' ')).join(' L')}Z" fill="#ffe36b" stroke="${K}" stroke-width="19" stroke-linejoin="round"/><path d="M${pts.map(p => p.map(v => v.toFixed(1)).join(' ')).join(' L')}Z" fill="#ffe36b" stroke="#ffe36b" stroke-width="8" stroke-linejoin="round"/>${eyes}<ellipse cx="-20" cy="7" rx="5" ry="3" fill="#ff9a6a" opacity=".8"/><ellipse cx="20" cy="7" rx="5" ry="3" fill="#ff9a6a" opacity=".8"/>${m}${tear}</g>`;
}
const snowPuff = (x, y, u, w, n = 14) => u <= 0 || u >= 1 ? '' : Array.from({ length: n }, (_, k) => { const a = Math.PI * (k + 0.5) / n, d = w * (0.75 + 0.6 * eout(u) * (0.7 + 0.5 * hash(k)));
  return `<circle cx="${x - Math.cos(a) * d}" cy="${y - Math.sin(a) * d * 0.75 * eout(u) * (0.4 + hash(k + 11)) + 120 * u * u}" r="${(20 + 44 * hash(k + 3)) * (1 - u * 0.7)}" fill="#eef2ff" stroke="${K}" stroke-width="4" opacity="${1 - u * u}"/>`; }).join('');
const sparkles = (x, y, u, n = 6, r = 120) => u <= 0 || u >= 1 ? '' : Array.from({ length: n }, (_, k) => { const a = k / n * 6.283, d = r * eout(u), sz = 1.6 * (1 - u) + 0.3;
  return `<path transform="translate(${x + Math.cos(a) * d},${y + Math.sin(a) * d * 0.8}) scale(${sz}) rotate(${u * 200})" d="${SPK}" fill="${['#ffe36b', '#fff', '#9fe0ff'][k % 3]}" stroke="${K}" stroke-width="2.5"/>`; }).join('');
function present(x, y, s, sq = 0) { // y = the ground under it
  return `<g transform="translate(${x},${y}) scale(${s * (1 + sq * 0.2)},${s * (1 - sq * 0.25)})"><rect x="-150" y="-230" width="300" height="230" rx="10" fill="#e23b4e" stroke="${K}" stroke-width="9"/><path d="M60 -230 h90 v230 h-90z" fill="#000" opacity=".12"/><rect x="-28" y="-230" width="56" height="230" fill="#ffd23b" stroke="${K}" stroke-width="6"/>
    <rect x="-168" y="-282" width="336" height="66" rx="12" fill="#f0485b" stroke="${K}" stroke-width="9"/><rect x="-32" y="-282" width="64" height="66" fill="#ffd23b" stroke="${K}" stroke-width="6"/>
    <path d="M0 -284 C-40 -370 -130 -370 -116 -312 C-108 -282 -40 -282 0 -284 C40 -370 130 -370 116 -312 C108 -282 40 -282 0 -284Z" fill="#ffd23b" stroke="${K}" stroke-width="8" stroke-linejoin="round"/><circle cx="0" cy="-292" r="22" fill="#ffe78a" stroke="${K}" stroke-width="7"/></g>`;
}
function sleigh(x, y, s, T) { // a far silhouette
  const deer = k => { const g = Math.sin(T * 14 + k * 2) * 8; return `<g transform="translate(${70 + k * 46},${-6 + Math.sin(T * 5 + k) * 3})"><ellipse cx="0" cy="0" rx="17" ry="8"/><path d="M14 -4 L24 -18 L34 -16 L26 -8Z"/><path d="M24 -18 l-2 -14 m1 8 l-7 -5 M27 -18 l4 -13 m-1 7 l7 -4" stroke="#141a4a" stroke-width="2.4" fill="none"/><path d="M-12 4 l${-6 - g} 17 M12 4 l${6 + g} 17" stroke="#141a4a" stroke-width="4" stroke-linecap="round"/></g>`; };
  return `<g transform="translate(${x},${y}) rotate(-8) scale(${s})" fill="#141a4a"><path d="M-46 -8 Q-52 -34 -40 -36 Q-36 -14 -10 -14 L22 -14 Q34 -14 34 -26 L40 -26 Q42 6 18 8 L-30 8 Q-44 6 -46 -8Z"/><path d="M-50 18 H34 Q46 18 46 8" stroke="#141a4a" stroke-width="4" fill="none"/><circle cx="6" cy="-34" r="9"/><path d="M-6 -14 Q-4 -28 6 -28 Q18 -28 18 -14Z"/><circle cx="-24" cy="-24" r="15"/><path d="M34 -10 L170 -14" stroke="#141a4a" stroke-width="2"/>${deer(0)}${deer(1)}${deer(2)}</g>`;
}
const breathPuff = (m, f, T, seed) => { const u = ((T + seed) % 2.1) / 0.9; return u > 1 ? '' : `<g opacity="${0.5 * Math.sin(Math.PI * u)}" fill="#fff"><circle cx="${m[0] + f * (40 + 70 * u)}" cy="${m[1] - 30 * u}" r="${12 + 16 * u}"/><circle cx="${m[0] + f * (62 + 90 * u)}" cy="${m[1] - 14 - 40 * u}" r="${8 + 12 * u}"/></g>`; };

// ---------- shots
const tugAt = t => { const p = (t % TUG) / TUG; return { n: Math.floor(t / TUG) + eout(clamp(p / 0.45)), e: 1 - 0.65 * ease(clamp((p - 0.5) / 0.5)) }; };
const SKY = [[150, 120], [330, 60], [480, 190], [640, 90], [800, 210], [930, 70], [240, 260], [700, 300], [400, 330], [560, 30], [90, 330], [1010, 280]];
function pullers(ch, t, dx, top) { // Max in front, Zoe behind him, one rope through their four hands
  const { e } = tugAt(t), k = -26 * e;
  const mh = [[506 + dx + k * 0.6, GROUND - 330], [568 + dx + k * 0.6, GROUND - 380]], zh = [[262 + dx + k * 0.6, GROUND - 232], [330 + dx + k * 0.6, GROUND - 262]];
  ch.M = { ...A.pull({ t, x: 440 + dx + k * 0.6, y: GROUND, s: 0.95, face: 1, hands: mh, effort: e }) };
  ch.Z = { ...A.pull({ t: t + 0.3, x: 190 + dx + k * 0.6, y: GROUND - 14, s: 0.95, face: 1, hands: zh, effort: e }) };
  ch.back.push(rope([[40 + dx, GROUND + 6], [150 + dx, GROUND - 60], zh[0], zh[1], [430 + dx + k, GROUND - 290], mh[0], mh[1]]), rope([mh[1], top]));
}
function shot(i, t, T) {
  const ch = { fx: [], over: [], back: [], stars: [], sky: 1 }; let cam, mo;
  switch (i) {
    case 0: { // hook: the lassoed moon is already coming down over the roofs, one tug at a time
      const { n, e } = tugAt(t), y = 640 + 42 * n, r = 176 + 8 * n;
      mo = { x: 800 - 10 * n + Math.sin(T * 26) * 3 * e, y, r, fc: t < 0.75 ? 'sleep' : 'wake', rot: 6 * Math.sin(T * 5) };
      pullers(ch, t, 60, [mo.x - r * 0.75, y + r * 0.6]);
      Object.assign(ch.M, { fx: R.FACES.grin, look: [0.8, -0.8], sweat: 1 }); Object.assign(ch.Z, { fx: faceAt([[0, 'grin'], [0.8, 'shock'], [1.9, 'laugh']], t), look: [0.8, -0.8] });
      cam = { z: track([[0, 0.93], [2.9, 1.0]], t), c: track([[0, [540, 1010]], [2.9, [560, 1040]]], t) }; break;
    }
    case 1: { // one more tug... and it comes loose: WHUMP
      const f = ein(prog(t, FALL1, LAND1)), s = t - LAND1, sq = s > 0 ? Math.exp(-s * 5) * Math.cos(s * 17) : -0.3 * f;
      const r = lerp(215, 285, f); mo = { x: lerp(770, 800, f), y: lerp(790 + 30 * tugAt(Math.min(t, FALL1)).n, GROUND - 285, f), r, sq, fc: s > 0.5 ? 'happy' : 'wake', rot: 0 };
      const hop = s > 0 ? Math.sin(clamp(s / 0.42) * Math.PI) * 130 : 0;
      if (s < 0) { pullers(ch, t, -40, [mo.x - r * 0.75, mo.y + r * 0.6]); Object.assign(ch.M, { fx: t < FALL1 ? R.FACES.angry : R.FACES.shock, look: [0.8, -0.6], sweat: 1 }); Object.assign(ch.Z, { fx: t < FALL1 ? R.FACES.grin : R.FACES.shock, look: [0.8, -0.6] }); }
      else { const p = s < 0.42 ? 'shock' : 'sitfall';
        ch.M = { x: 380 - 40 * clamp(s / 0.42), y: GROUND - hop, pose: poseAt([[0, 'shock'], [0.34, 'sitfall']], s, 0.16), fx: s < 0.5 ? R.FACES.shock : R.FACES.laugh, look: [0.8, -0.1], hands: { l: 'open', r: 'open' }, p };
        ch.Z = { x: 150 - 20 * clamp(s / 0.42), y: GROUND - 14 - hop * 0.8, pose: poseAt([[0, 'shock'], [0.36, 'sitfall']], s, 0.16), fx: s < 0.55 ? R.FACES.shock : R.FACES.laugh, look: [0.8, -0.1], hands: { l: 'open', r: 'open' } };
        ch.back.push(rope([[260, GROUND + 14], [400, GROUND + 26], [500, GROUND + 4], [mo.x - r * 0.8, mo.y + r * 0.62]])); }
      ch.fx.push(snowPuff(mo.x, GROUND, prog(t, LAND1, LAND1 + 0.9), 300));
      const sk = s > 0 ? Math.exp(-s * 7) * 22 : 0;
      cam = { z: track([[0, 1.12], [FALL1, 1.16], [LAND1, 1.0], [2.4, 1.05]], t), c: track([[0, [470, 1210]], [FALL1, [470, 1200]], [LAND1, [540, 1200]], [2.4, [540, 1230]]], t).map((v, k) => v + sk * Math.sin(T * (60 + 13 * k))) }; break;
    }
    case 2: { // Zoe pokes it, Max bounces on top: soft like a marshmallow
      const p = Math.sin(((t / BOUNCE) % 1) * Math.PI), sq = 0.85 * (1 - p) * (1 - p), poke = 0.5 + 0.5 * Math.sin(t * 7.5);
      mo = { x: 720, y: GROUND - 285, r: 285, sq, dent: 0.35 + 0.65 * poke, dy: 0.12, fc: 'giggle', rot: Math.sin(t * 9) * 2 };
      const top = GROUND - 570 + 100 * sq, seat = [735, top + 26 - 210 * p];
      ch.M = { ...A.sit({ t, seat, s: 0.9, face: -1, kick: 20 }), pose: A.base({ la: [-120, -20], ra: [120, 20] }), fx: R.FACES.laugh, look: [-0.5, 0.4], hands: { l: 'open', r: 'open' }, front: 0 };
      const hx = 720 - 285 * (1 + sq * 0.13) + 22 + 34 * poke;
      ch.Z = { x: 318 + 14 * poke, pose: gest(POS.poke, talkOf('Z', T) * 0.3, T, null), fx: faceAt([[0, 'curious'], [0.9, 'laugh']], t), look: [0.8, -0.1], sparkle: 1, ik: { r: [hx, GROUND - 300], l: [hx - 4, GROUND - 236] }, hands: { l: 'open', r: 'open' } };
      cam = { z: track([[0, 1.12], [2.7, 1.2]], t), c: track([[0, [585, 1190]], [2.7, [590, 1200]]], t) }; break;
    }
    case 3: { // an astronaut climbs up from behind it, and she is cross
      const u = back(prog(t, UP3, HOP3)), st = prog(t, HOP3, HOP3 + 0.25), land = Math.exp(-Math.max(0, t - 0.75) * 7) * (t > 0.75 ? 1 : 0);
      mo = { x: 740, y: GROUND - 285, r: 285, sq: land * 0.4, fc: 'wake', rot: 0, spin: 0 };
      ch.G = { x: 760, y: lerp(GROUND - 110, GROUND - 548, u) - Math.sin(st * Math.PI) * 60 + land * 20, s: 0.86, front: t > HOP3 ? 1 : 0, pose: gest(poseLag([[0, 'cheer'], [HOP3, 'stand'], [0.75, 'fists'], [1.55, 'point_down']], t), talkOf('G', T) * 0.5, T, 'la'), fx: faceAt([[0, 'shock'], [0.6, 'stern']], t), look: [-0.7, 0.5], hands: { r: t > 1.55 ? 'point' : 'fist' } };
      ch.M = { x: 330, pose: poseLag([[0, 'stand'], [0.25, 'shock'], [1.7, 'sheepish']], t), fx: faceAt([[0, 'laugh'], [0.25, 'shock'], [1.7, 'sheepish']], t), look: [0.7, -0.8] };
      ch.Z = { x: 140, pose: poseLag([[0, 'cheer'], [0.32, 'shock'], [1.8, 'sheepish']], t), fx: faceAt([[0, 'laugh'], [0.32, 'shock'], [1.8, 'sheepish']], t), look: [0.7, -0.8] };
      cam = { z: track([[0, 0.98], [0.5, 1.0], [0.75, 1.1], [2.8, 1.16]], t), c: track([[0, [540, 1160]], [0.75, [580, 1120]], [2.8, [590, 1090]]], t) }; break;
    }
    case 4: { // the stars leave the sky one after another and come down, bigger and bigger
      mo = { x: 740, y: GROUND - 260, r: 260, fc: t < 1.2 ? 'wake' : 'sad', rot: 0 }; ch.sky = 0;
      SKY.forEach((p, k) => { const u = ease(prog(t, 0.15 + k * 0.1, 1.5 + k * 0.1)), a = k * 0.55 + T * 0.5, to = [540 + Math.cos(a) * (330 + 60 * (k % 3)), 960 + Math.sin(a) * 210 - (k % 3) * 60];
        const q = [lerp(p[0], to[0], u) + Math.sin(u * 9 + k) * 70 * (1 - u) * u * 2, lerp(p[1], to[1], u)]; if (u > 0.02 && u < 0.95) ch.over.push(`<path d="M${q[0]} ${q[1]} l${(p[0] - to[0]) * 0.12} ${(p[1] - to[1]) * 0.2}" stroke="#ffe9a0" stroke-width="${16 * u}" stroke-linecap="round" opacity=".45"/>`);
        ch.over.push(star(q[0], q[1], lerp(9, 44 + 8 * (k % 3), u), u < 0.9 ? 'wake' : 'sad', Math.sin(T * 3 + k) * 14, T, k)); });
      ch.M = { x: 330, pose: poseLag([[0, 'sheepish'], [0.5, 'shock'], [1.9, 'hands_head']], t), fx: faceAt([[0, 'sheepish'], [0.5, 'shock'], [1.9, 'worry']], t), look: [0.3, -0.9] };
      ch.Z = { x: 140, pose: poseLag([[0, 'sheepish'], [0.6, 'point_up'], [2.0, 'shock']], t), fx: faceAt([[0, 'sheepish'], [0.6, 'shock']], t), look: [0.4, -0.9], hands: { r: 'point' } };
      ch.G = { x: 960, y: GROUND + 12, s: 0.86, pose: poseLag([[0, 'stand'], [0.7, 'shock']], t), fx: faceAt([[0, 'stern'], [0.7, 'shock']], t), look: [-0.3, -0.9], front: 1 };
      cam = { z: track([[0, 1.0], [0.8, 0.94], [3.1, 0.94]], t), c: track([[0, [540, 820]], [0.7, [540, 860]], [2.0, [540, 1060]], [3.1, [540, 1090]]], t) }; break;
    }
    case 5: { // she rocks a tired little star in her arms; the others yawn
      mo = { x: 250, y: GROUND - 330, r: 250, fc: 'sad', rot: Math.sin(T * 1.5) * 4 }; ch.sky = 0;
      const sw = Math.sin(T * 2.4) * 8, c = [650 + sw, GROUND - 212];
      ch.G = { x: 660, s: 1.02, face: -1, front: 1, pose: { ...POS.cradle, torso: 4 + sw * 0.3 }, fx: faceAt([[0, 'worry'], [1.5, 'dreamy']], t), look: [-0.2, 0.8], ik: { l: [c[0] - 26, c[1] + 40], r: [c[0] + 40, c[1] + 26] }, mid: star(c[0], c[1], 62, 'yawn', -14 + sw, T, 2) };
      [[470, 1010, 46], [880, 1000, 52], [920, 1300, 44], [560, 860, 40], [760, 880, 44], [440, 1560, 44], [950, 1580, 48]].forEach((p, k) => ch.over.push(star(p[0] + Math.sin(T * 1.7 + k) * 12, p[1] + Math.sin(T * 2.1 + k * 2) * 16, p[2], k % 2 ? 'yawn' : 'sad', Math.sin(T * 2 + k) * 12, T, k)));
      cam = { z: track([[0, 1.18], [2.4, 1.28]], t), c: track([[0, [620, 1260]], [2.4, [640, 1290]]], t) }; break;
    }
    case 6: { // Max and Zoe push it, and the astronaut runs on top of it like a circus ball
      const v = 95, r = 262, x = 690 + v * t, y = GROUND - r, near = x - r * 0.985; ch.sky = 0;
      mo = { x, y, r, fc: 'happy', rot: Math.sin(t * 3) * 3, spin: 0, dent: 0.35, dy: 0.1 }; ch.roll = (v * t) / r;
      ch.M = { ...A.push({ t, x: near - 118 * 0.95 + 14 - v * t, y: GROUND, s: 0.95, v, front: 118, h: 262 }), fx: faceAt([[0, 'angry'], [1.4, 'grin']], t), look: [0.8, 0], sweat: 1, front: 1 };
      ch.Z = { ...A.push({ t: t + 0.35, x: near - 118 * 0.95 - 176 - v * (t + 0.35), y: GROUND - 12, s: 0.95, v, front: 104, h: 250 }), fx: faceAt([[0, 'grin'], [1.2, 'laugh']], t), look: [0.8, 0], front: 0 };
      const w = A.walk({ t, x: 0, y: GROUND - 2 * r + 16, s: 0.82, v: -230 }), off = x + 6 - w.x; ch.shift = { G: off };
      ch.G = { ...w, face: 1, pose: { ...w.pose, torso: Math.sin(t * 7) * 9, la: [-96, 20 * Math.sin(t * 8)], ra: [96, 20 * Math.sin(t * 8 + 2)] }, fx: R.FACES.panic, look: [0.2, 0.7], front: 1, hands: { l: 'open', r: 'open' } };
      [[150, 900], [330, 800], [520, 700], [760, 640], [1000, 700], [60, 1130]].forEach((p, k) => ch.over.push(star(p[0] + v * t * 0.7, p[1] + Math.sin(T * 5 + k) * 16, 40 + 6 * (k % 3), 'wake', Math.sin(T * 5 + k) * 14, T, k)));
      ch.fx.push(...[0, 1, 2].map(k => { const u = ((t * 1.4 + k / 3) % 1); return `<circle cx="${x + r * 0.35 + 90 * u + 20 * k}" cy="${GROUND - 46 * Math.sin(u * Math.PI)}" r="${22 * (1 - u * 0.6)}" fill="#eef2ff" stroke="${K}" stroke-width="4"/>`; }));
      cam = { z: track([[0, 0.98], [2.6, 1.02]], t), c: [530 + v * t * 0.6, 1170] }; break;
    }
    case 7: { // the little stars take the rope in a long line and pull the moon home
      const u = ease(prog(t, RISE7, 2.9)), pre = Math.sin(clamp((t - 0.75) / 0.4) * Math.PI) * 16; ch.sky = 0;
      const r = lerp(262, 200, u), x = lerp(700, 640, u), y = lerp(GROUND - 262, 640, u) - pre; mo = { x, y, r, fc: 'happy', rot: Math.sin(T * 2.4) * 5 * u, sq: -0.25 * pre / 16 };
      const tug = Math.sin(t * 9) * 8, tops = [...Array(8)].map((_, k) => [x + (k % 2 ? 46 : -46) + (k - 3) * 6, y - r - 400 - k * 84 - tug]);
      ch.back.push(rope([[x, y - r * 0.9], [x, y - r - 60], [x + 4, y - r - 1100]], 0.9));
      tops.forEach((p, k) => ch.over.push(star(p[0], p[1], 46, 'pull', (k % 2 ? -1 : 1) * 16 + Math.sin(t * 9 + k) * 6, T, k)));
      ch.Z = { x: 210, pose: gest(poseLag([[0, 'shout'], [1.0, 'point_up'], [1.7, 'cheer']], t), talkOf('Z', T) * 0.4, T, null), fx: faceAt([[0, 'grin'], [1.0, 'shock'], [1.6, 'laugh']], t), look: [0.6, -0.9], hands: { r: t > 1.0 && t < 1.7 ? 'point' : 'open' }, front: 1 };
      ch.M = { x: 400, pose: poseLag([[0, 'poke'], [RISE7, 'shock'], [1.8, 'cheer']], t), fx: faceAt([[0, 'grin'], [RISE7, 'shock'], [1.7, 'laugh']], t), look: [0.5, -0.9], hands: { l: 'open', r: 'open' }, front: 1 };
      const seat = [x + 20, y - r + 26]; ch.G = { ...A.sit({ t, seat, s: 0.7, face: -1, kick: 14 }), front: 1, ik: { l: [seat[0] - 88 - 14 * Math.sin(t * 9), seat[1] - 205], r: [seat[0] + 76, seat[1] - 4] }, hands: { l: 'open' }, fx: R.FACES.laugh, look: [-0.5, 0.7] };
      cam = { z: track([[0, 1.0], [RISE7, 0.96], [2.9, 0.9]], t), c: track([[0, [540, 1120]], [RISE7, [540, 1110]], [2.9, [540, 960]]], t) }; break;
    }
    case 8: case 9: { // a swing that hangs from the moon; then Max tries a second rope
      const top = [690, 420], tt = i === 8 ? t : t + 3.0, q = A.swing({ t: tt + 0.65, top, len: 1010, s: 0.9, amp: i === 8 ? 10 : 8, period: 2.6 });
      mo = { x: 690, y: 270, r: 170, fc: 'sleep', rot: Math.sin(tt * 2.4) * 2, rope: 0 }; ch.back.push(q.back);
      const seat = [780, 122]; ch.G = { ...A.sit({ t, seat, s: 0.5, face: -1, kick: 16 }), front: 1, ik: { l: [seat[0] - 66 - 10 * Math.sin(T * 8), seat[1] - 142] }, hands: { l: 'open' }, fx: R.FACES.laugh, look: [-0.4, 0.7] };
      SKY.forEach((p, k) => { if (Math.hypot(p[0] - 690, p[1] - 240) > 230) ch.over.push(star(p[0], p[1] + Math.sin(T * 1.4 + k) * 6, 26 + 5 * (k % 3), 'sleep', Math.sin(T + k) * 8, T, k)); });
      ch.Z = { ...q.st, fx: R.FACES.laugh, look: [0.5, -0.3], front: 1, sparkle: 1 };
      if (i === 8) { // Max pushes the swing whenever it comes back to him
        const near = clamp((680 - q.seat[0]) / 150), hx = q.seat[0] - 62; ch.M = { x: 200 + 60 * near, face: 1, front: 1, pose: { ...R.lerpPose(POS.stand, POS.poke, near) }, fx: R.FACES.laugh, look: [0.8, -0.2], hands: { l: 'open', r: 'open' },
          ik: { r: [lerp(300, hx, near), lerp(GROUND - 250, q.seat[1] - 80, near)], l: [lerp(286, hx - 14, near), lerp(GROUND - 200, q.seat[1] - 30, near)] } };
        cam = { z: track([[0, 1.16], [0.9, 1.0], [3.0, 0.9]], t), c: track([[0, [520, 1200]], [0.9, [540, 1060]], [3.0, [540, 950]]], t) };
      } else {
        const s = t - BOX9, sl = prog(t, 1.2, 3.2), pull9 = Math.sin(prog(t, TUG9 - 0.35, TUG9 + 0.25) * Math.PI), g = [[284, GROUND - 420 + 70 * pull9], [288, GROUND - 330 + 70 * pull9]];
        ch.back.push(t < TUG9 ? rope([[286, GROUND - 60], [292, GROUND - 240], g[1], g[0], [300, -400]]) : '');
        ch.over.push(sleigh(lerp(400, 1000, sl), lerp(330, 200, sl), 1.0, T));
        const bx = 600, by = s < 0 ? lerp(-500, GROUND + 40, ein(prog(t, TUG9 + 0.05, BOX9))) : GROUND + 40, sq = s > 0 ? Math.exp(-s * 6) * Math.cos(s * 18) : -0.3;
        if (t > TUG9) ch.fx.push(present(bx + 150, by, 0.86, sq), snowPuff(bx + 150, GROUND + 40, prog(t, BOX9, BOX9 + 0.8), 170, 10), sparkles(bx + 150, GROUND - 190, prog(t, BOX9 + 0.1, BOX9 + 0.9), 9, 230));
        const hop = s > 0 ? Math.sin(clamp(s / 0.35) * Math.PI) * 60 : 0;
        ch.M = { x: 190, y: GROUND - hop, face: 1, front: 1, s: 1.0, pose: t < TUG9 ? gest(A.base({ torso: 2, crouch: 24 * pull9 }), talkOf('M', T) * 0.6, T, 'la') : poseAt([[0, 'shock'], [0.65, 'cheer']], t - TUG9), fx: faceAt([[0, 'grin'], [TUG9, 'shock'], [BOX9 + 0.4, 'laugh']], t), look: t < TUG9 ? [0.05, 0.1] : [0.7, t < BOX9 ? -0.8 : 0.2],
          ...(t < TUG9 ? { ik: { r: g[0] }, grip: { r: { ang: 0 } }, hands: { l: 'open' } } : { hands: { l: 'open', r: 'open' } }) };
        cam = { z: track([[0, 1.0], [TUG9, 1.06], [3.4, 1.0]], t), c: track([[0, [470, 1010]], [TUG9, [460, 1100]], [3.4, [500, 1090]]], t) };
      }
      break;
    }
  }
  return { cam, ch, mo };
}

function frame(T) {
  let i = SH.length - 1; for (let k = 0; k < SH.length; k++) if (T < SH[k].start + SH[k].dur) { i = k; break; }
  const t = T - SH[i].start; const s = shot(i, t, T), ch = s.ch, mo = s.mo;
  const fit = cm => { const o = { ...cm, z: Math.max(cm.z, 0.89) }; const hw = 540 / o.z, hh = 960 / o.z;
    o.c = [Math.min(1150 - hw, Math.max(-70 + hw, o.c[0])), Math.min(2044 - hh, Math.max(-124 + hh, o.c[1]))]; return o; };
  s.cam = fit(s.cam); const c = { ...s.cam };
  c.c = [c.c[0] + Math.sin(T * 0.7) * 3, c.c[1] + Math.sin(T * 0.9) * 2.5];
  const n = fit(shot(i, Math.min(t + 1 / 30, SH[i].dur - 0.001), T + 1 / 30).cam);
  const vx = (n.c[0] - s.cam.c[0]) * c.z, vy = (n.c[1] - s.cam.c[1]) * c.z, vz = (n.z - s.cam.z) * 260;
  const mb = Math.min(7, Math.hypot(vx, vy, vz) * 0.22);
  const mbF = mb > 2 ? `<filter id="mb" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="${Math.abs(vx) > Math.abs(vy) ? mb : mb * 0.15} ${Math.abs(vy) >= Math.abs(vx) ? mb : mb * 0.15}"/></filter>` : '';
  const closeO = clamp((c.z - 1.12) / 0.15);
  const bg = `<image href="${WIDE}" x="-70" y="-124" width="1220" height="2168" preserveAspectRatio="none"/>${closeO > 0 ? `<image href="${CLOSE}" x="-70" y="-124" width="1220" height="2168" preserveAspectRatio="none" opacity="${closeO * 0.5}"/>` : ''}`;
  let w = '', front = ''; const heads = [];
  for (const who of ['G', 'Z', 'M']) {
    const a = ch[who]; if (!a) continue; const y = a.y ?? HOME[who].y, x = a.x ?? HOME[who].x, dx = (ch.shift && ch.shift[who]) || 0;
    if (a.y === undefined || Math.abs(y - GROUND) < 150) w += shadowAt(x + dx, HOME[who].y, 88);
    const d = actor(who, a, T); let svg = d.svg; if (dx) svg = `<g transform="translate(${dx},0)">${svg}</g>`;
    if (who !== 'G') svg += breathPuff([d.mouth[0] + dx, d.mouth[1]], a.face ?? HOME[who].face, T, SEED[who]);
    if (a.front === 0) w += svg; else front += svg;
  }
  const groundMoon = clamp((mo.y + mo.r - (GROUND - 260)) / 260); if (groundMoon > 0) w = shadowAt(mo.x, GROUND, mo.r * 0.95, 0.42 * groundMoon) + w;
  const roll = ch.roll ? { rot: (ch.roll * 180) / Math.PI } : {};
  w += (i >= 8 ? '' : ch.back.join('')) + moon({ ...mo, ...roll }, T) + (i >= 8 ? ch.back.join('') : '') + front + ch.fx.join('');
  // moonlight (new): away from the moon everything is dim and blue, next to it warm and bright
  const R1 = mo.r * 2 + (i >= 8 ? 1700 : 700), light = `<rect x="-200" y="-300" width="1500" height="2500" fill="url(#night)" style="mix-blend-mode:multiply"/><circle cx="${mo.x}" cy="${mo.y}" r="${mo.r * 3.2}" fill="url(#warm)" style="mix-blend-mode:soft-light"/>`;
  const snow = Array.from({ length: 70 }, (_, k) => { const z = 0.4 + hash(k) * 0.9, y = (hash(k + 50) * 2000 + T * 120 * z) % 2000 - 40, x = (hash(k + 90) * 1160 + Math.sin(T * 0.8 + k) * 30 * z + T * 14) % 1160 - 40; return `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${(4.6 * z).toFixed(1)}" fill="#fff" opacity="${0.35 + 0.4 * hash(k + 7)}"/>`; }).join('');
  const defs = `<defs>${mbF}<radialGradient id="vig" cx="50%" cy="48%" r="75%"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#0a0c2c" stop-opacity=".45"/></radialGradient>
    <radialGradient id="halo"><stop offset=".45" stop-color="#fff3c0" stop-opacity=".75"/><stop offset=".7" stop-color="#ffe9a0" stop-opacity=".25"/><stop offset="1" stop-color="#ffe9a0" stop-opacity="0"/></radialGradient>
    <radialGradient id="shalo"><stop offset=".3" stop-color="#ffe36b" stop-opacity=".6"/><stop offset="1" stop-color="#ffe36b" stop-opacity="0"/></radialGradient>
    <radialGradient id="warm"><stop offset="0" stop-color="#ffe7a0" stop-opacity=".75"/><stop offset="1" stop-color="#ffe7a0" stop-opacity="0"/></radialGradient>
    <radialGradient id="night" gradientUnits="userSpaceOnUse" cx="${mo.x}" cy="${mo.y}" r="${R1}"><stop offset="${(mo.r / R1).toFixed(3)}" stop-color="#fff"/><stop offset=".55" stop-color="#dde0f9"/><stop offset="1" stop-color="#aeb5ee"/></radialGradient></defs>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${defs}<rect width="1080" height="1920" fill="#141a4a"/>
    <g ${mbF ? 'filter="url(#mb)"' : ''}><g transform="translate(540,960) scale(${c.z}) translate(${-c.c[0]},${-c.c[1]})">${bg}${w}${light}${ch.over.join('')}</g></g>${snow}
    <rect width="1080" height="1920" fill="url(#vig)"/>
    ${hook(T)}${caption(T)}${transition(T)}</svg>`;
}
function transition(T) { for (let k = 1; k < SH.length; k++) { const d = T - SH[k].start; if (d >= 0 && d < 0.07) return `<rect width="1080" height="1920" fill="#000" opacity="${0.25 * (1 - d / 0.07)}"/>`; } return ''; }
function hook(T) {
  if (T > SH[0].start + 2.95) return '';
  const words = LINES[0][1].split(' '), v = VO[0], st = SH[0].vo; let o = '';
  const rows = [words.slice(0, 3), words.slice(3, 7), words.slice(7)];
  let idx = 0;
  rows.forEach((row, r) => { let spans = ''; row.forEach(wd => { const at = st + idx / words.length * v; const a = clamp((T - at) / 0.12);
      spans += `<tspan opacity="${a}" fill="${/MOON|rope/.test(wd) ? '#ffd23b' : '#fff'}">${wd} </tspan>`; idx++; });
    const size = r === 1 ? 100 : 88;
    o += `<text x="540" y="${250 + r * 108}" font-family="Luckiest Guy" font-size="${size}" text-anchor="middle" stroke="#1d2b3a" stroke-width="16" paint-order="stroke" stroke-linejoin="round">${spans}</text>`; });
  const fade = 1 - clamp((T - SH[0].start - 2.55) / 0.4);
  return `<g opacity="${fade}">${o}</g>`;
}
const COL = { G: '#9fe0ff', M: '#ffb04a', Z: '#c9b3ff', N: '#9df07a' };
function caption(T) {
  for (let i = 1; i < SH.length; i++) { const sc = SH[i], v = VO[i]; if (T < sc.vo || T > sc.vo + v + 0.35) continue;
    const words = LINES[i][1].split(' '); const tot = words.reduce((a, w) => a + w.length + 2, 0); const p = (T - sc.vo) / v * tot;
    let c = 0, k = 0; const startOf = []; for (let j = 0; j < words.length; j++) { startOf.push(c); c += words[j].length + 2; }
    for (k = 0; k < words.length - 1; k++) if (startOf[k + 1] > p) break;
    const g = Math.floor(k / 3) * 3, grp = words.slice(g, g + 3);
    const spans = grp.map((w, j) => { const idx = g + j; if (startOf[idx] > p + 0.01) return `<tspan fill="#fff" opacity="0">${w}</tspan>`; return `<tspan fill="${idx === k ? COL[LINES[i][0]] : '#fff'}">${w}</tspan>`; }).join(' ');
    const fit = Math.min(1, 940 / (grp.join(' ').length * 50)), age = (p - startOf[k]) / tot * v, sc2 = fit * (1 + 0.18 * Math.max(0, 1 - age / 0.12)), rot = (hash(i * 10 + g) - 0.5) * 4;
    return `<g transform="translate(540,1560) rotate(${rot}) scale(${sc2})"><text x="0" y="9" font-family="Luckiest Guy" font-size="88" text-anchor="middle" fill="#000" stroke="#000" stroke-width="16" stroke-linejoin="round" opacity=".3">${spans.replace(/fill="[^"]*"/g, '')}</text>
      <text x="0" y="0" font-family="Luckiest Guy" font-size="88" text-anchor="middle" stroke="#000" stroke-width="16" paint-order="stroke" stroke-linejoin="round">${spans}</text></g>`;
  }
  return '';
}
module.exports = { frame, TOTAL, SH, VO };
