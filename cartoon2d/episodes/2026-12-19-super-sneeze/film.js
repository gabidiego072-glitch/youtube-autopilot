// "What if your sneezes were super strong?" A sunny street corner by a barbershop, a blossom tree. Max sneezes and
// a gust of petals flies; Zoe holds a flower under his nose: the big CHOO blows every petal off the tree. The barber
// comes out ("Need a haircut, young man?") and snips... but then the hair tickles Max's nose. "Don't you dare!"
// CHOO: the barber's slick hair (a wig!) flies off and lands on the barber pole. "Bless you!" Then the barber
// sneezes too: the kids' hair blows wild. Zoe: "What would YOU blow away?"
const fs = require('fs');
const R = require('../../lib/rig2.js');
const O = require('../../lib/outfits.js');
const K = R.K;
const LINES = JSON.parse(fs.readFileSync('lines.json', 'utf8'));
const AMP = JSON.parse(fs.readFileSync('amp.json', 'utf8'));
const VO = AMP.map(a => a.length / 30);
const DUR = [3.0, 2.4, 3.4, 3.2, 3.2, 2.2, 2.4, 2.0, 3.2, 2.8];
const OFF = [0.2, 0.25, 0.9, 0.3, 0.3, 0.25, 0.3, 0.3, 0.3, 0.3];
const SH = []; { let a = 0; DUR.forEach((d, i) => { SH.push({ start: a, vo: a + OFF[i], dur: d }); a += d; }); }
const TOTAL = SH[SH.length - 1].start + SH[SH.length - 1].dur;
const img = f => 'data:image/jpeg;base64,' + fs.readFileSync(f).toString('base64');
const WIDE = img('../../backgrounds/barber_street_wide.jpg'), CLOSE = img('../../backgrounds/barber_street_close.jpg');
// the CHOO moments (shot, time in shot): Max's voice bursts 0.6 s into his line, the barber's 0.95 s into his
const CHOO = { 0: 0.85, 2: OFF[2] + 0.6, 6: OFF[6] + 0.05, 8: OFF[8] + 0.95 };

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
// the sneeze: build-up 0..1 (head tips back, eyes squint), CHOO (above 1: snaps forward), then settles
function sneezeAt(t, choo, build = 0.8) {
  if (choo === undefined) return 0;
  if (t < choo) return 0.95 * eout(prog(t, choo - build, choo)) + 0.05 * Math.sin(t * 30) * prog(t, choo - build, choo);
  if (t < choo + 0.45) return 1.6;
  return 1.6 * (1 - prog(t, choo + 0.45, choo + 0.7));
}
function sneezePose(P, s) { // head back on the build-up, a whole-body snap forward on the CHOO
  if (s <= 0) return P;
  if (s <= 1) return { ...P, head: P.head - 16 * s, torso: P.torso - 6 * s };
  return { ...P, head: P.head + 22, torso: P.torso + 12, crouch: (P.crouch || 0) + 10 };
}

// ---------- cast
const STY = { Z: { shirt: '#7c5cff', hair: 'pony' }, M: { shirt: '#ff8a1f' }, G: O.JOBS.barber.style };
const SEED = { G: 0.4, M: 1.3, Z: 2.1 };
const HOME = { Z: { x: 300, y: 1540, s: 0.86, face: 1 }, M: { x: 650, y: 1580, s: 0.9, face: -1 }, G: { x: 860, y: 1180, s: 0.8, face: -1 } };
function actor(who, st, T) {
  const talk = st.talk ?? (st.sneeze > 0 ? 0 : talkOf(who, T)); const s0 = sacc(T, SEED[who] * 3);
  const look = st.look ? [st.look[0] + s0[0], st.look[1] + s0[1]] : undefined;
  return R.draw({ t: T, blink: blinkAt(T, SEED[who]), style: STY[who], talk, vis: 0.5 + 0.5 * Math.sin(T * 21 + SEED[who] * 5),
    browUp: Math.max(0, talk - 0.65) * 30, shadow: 0, ...HOME[who], ...st, look, pose: idle(st.pose, T, SEED[who]) });
}
const shadowAt = (x, y, rx, o = 0.2) => `<ellipse cx="${x + 10}" cy="${y + 4}" rx="${rx}" ry="${rx * 0.17}" fill="#3a3a4a" opacity="${o}"/>`;

// ---------- petals: a gentle fall all the time, and bursts blown by each CHOO
const PINK = ['#ffb3c8', '#ff9fbd', '#ffd0dc', '#ffffff'];
function petal(x, y, r, a, c, o = 1) {
  return `<path transform="translate(${x},${y}) rotate(${a}) scale(${r / 10})" d="M0 -10 Q9 -4 0 10 Q-9 -4 0 -10Z" fill="${c}" stroke="#c0607a" stroke-width="1.2" opacity="${o}"/>`;
}
function fallPetals(T, n = 26) { let o = '';
  for (let k = 0; k < n; k++) { const sp = 60 + 50 * hash(k); const y = ((T * sp + hash(k + 3) * 2200) % 2200) - 150;
    const x = 600 + 600 * hash(k + 7) + Math.sin(T * 1.3 + k) * 40 - y * 0.15; o += petal(x, y, 10 + 6 * hash(k + 1), T * 90 + k * 40, PINK[k % 4], 0.9); }
  return o; }
// a burst of petals from `src` blown towards direction `dir` (+1 right, -1 left), u: 0..1 time since the CHOO
function burst(src, dir, u, n = 60, spread = 1) { if (u <= 0 || u >= 1) return ''; let o = '';
  for (let k = 0; k < n; k++) { const sp = (700 + 900 * hash(k * 3)) * spread, ang = (hash(k * 5) - 0.5) * 0.9;
    const d = sp * eout(u); const x = src[0] + dir * d * Math.cos(ang) + (hash(k * 7) - 0.5) * 160;
    const y = src[1] + d * Math.sin(ang) + (hash(k * 11) - 0.5) * 200 + 120 * u * u;
    o += petal(x, y, 12 + 8 * hash(k), u * 900 * (hash(k) - 0.5), PINK[k % 4], 1 - u * u); }
  return o; }
// the blast itself: curved white wind lines out of the mouth, and a big CHOO! word
function blast(m, dir, u, size = 1) { if (u <= 0 || u >= 1) return ''; let o = '';
  for (let k = 0; k < 7; k++) { const off = (k - 3) * 34 * size, len = (420 + 140 * hash(k)) * size * eout(u * 1.4), x0 = m[0] + dir * 30, y0 = m[1] + off * 0.4;
    o += `<path d="M${x0} ${y0} q${dir * len * 0.5} ${off * 0.8} ${dir * len} ${off * 1.6}" stroke="#ffffff" stroke-width="${12 - 8 * u}" fill="none" stroke-linecap="round" opacity="${0.95 * (1 - u)}"/>`; }
  const s = (1.2 + 0.5 * back(clamp(u * 4))) * size;
  o += `<text x="${m[0] + dir * 260 * size}" y="${m[1] - 120 * size}" transform="rotate(${-8 * dir} ${m[0] + dir * 260 * size} ${m[1] - 120 * size})" font-family="Luckiest Guy" font-size="${90 * s}" fill="#fff36b" stroke="${K}" stroke-width="12" paint-order="stroke" text-anchor="middle" opacity="${1 - u * u}">CHOO!</text>`;
  return o; }
// the flower Zoe holds (in her hand, upright) and a pollen puff
const flower = (h, s = 1) => `<g transform="translate(${h[0]},${h[1]}) scale(${s})"><path d="M0 10 Q6 -40 0 -90" stroke="#3f9a4a" stroke-width="8" fill="none" stroke-linecap="round"/>
  <path d="M0 -40 q24 -14 30 6 q-20 8 -30 -6z" fill="#5cc46a" stroke="${K}" stroke-width="3"/>
  ${[0, 72, 144, 216, 288].map(a => `<ellipse transform="translate(0,-104) rotate(${a}) translate(0,-20)" rx="13" ry="20" fill="#ffd34d" stroke="${K}" stroke-width="4"/>`).join('')}<circle cy="-104" r="13" fill="#ff8a1f" stroke="${K}" stroke-width="4"/></g>`;
// the barber's slick hair, flying on its own (head coords like the rig's hat)
const wig = (x, y, s, rot) => `<g transform="translate(${x},${y}) rotate(${rot}) scale(${s})">${O.JOBS.barber.style.hat(1, 0)}</g>`;
// a white hairdresser's cape over Max
const cape = (n, s) => `<path transform="translate(${n[0]},${n[1]}) scale(${s})" d="M-90 0 Q0 -30 90 0 L150 260 Q0 290 -150 260Z" fill="#f6f6fb" stroke="${K}" stroke-width="7" stroke-linejoin="round"/>`;
// snips of hair falling
function snips(x, y, u, n = 10) { let o = '';
  for (let k = 0; k < n; k++) { const p = (u * 1.6 + hash(k)) % 1; o += `<path transform="translate(${x + (hash(k * 3) - 0.5) * 140},${y + p * 160}) rotate(${p * 300 + k * 50})" d="M-9 0 h18" stroke="#3a2418" stroke-width="5" stroke-linecap="round" opacity="${1 - p}"/>`; }
  return o; }
// wild, windswept hair after the barber's sneeze (drawn behind a head, streaming to `dir`)
function windHair(h, dir, s, col, k0 = 0) { let o = '';
  for (let k = 0; k < 7; k++) { const a = -70 + k * 22, r = 120 * s; const x = h[0] + Math.cos(a * Math.PI / 180) * r * 0.6 * -dir, y = h[1] + Math.sin(a * Math.PI / 180) * r;
    o += `<path d="M${x} ${y} q${dir * 90 * s} ${-30 * s} ${dir * (170 + 30 * hash(k + k0)) * s} ${(10 - 20 * hash(k)) * s}" stroke="${col}" stroke-width="${26 * s}" fill="none" stroke-linecap="round"/>`; }
  return `<g stroke="${K}">${o.replace(/stroke="(#[0-9a-f]+)" stroke-width="([\d.]+)"/g, (m, c, w) => `stroke="${K}" stroke-width="${+w + 10}"`)}</g>${o}`; }
const star = (x, y, s, o = 1, c = '#fffbe0') => `<path transform="translate(${x},${y}) scale(${s})" d="M0 -12 L3 -3 L12 0 L3 3 L0 12 L-3 3 L-12 0 L-3 -3Z" fill="${c}" opacity="${o}" stroke="${K}" stroke-width="${o > 0.3 ? 1.5 : 0}"/>`;
const POLE = [395, 330]; // the barber pole (world): where the wig lands

// ---------- shots
const P = n => R.POSES[n];
function shot(i, t, T) {
  const ch = {}; let cam, plate = false;
  ch.Z = { pose: P('stand'), fx: R.FACES.happy, look: [0.6, 0] };
  ch.M = { pose: P('stand'), fx: R.FACES.happy, look: [-0.6, 0] };
  ch.G = null;
  const ch0 = CHOO[i];
  switch (i) {
    case 0: { // hook: Max's little sneeze, a gust of petals hits Zoe
      const s = sneezeAt(t, ch0, 0.6);
      ch.M = { x: 680, y: 1580, pose: sneezePose(poseLag([[0, 'stand'], [ch0, 'duck'], [ch0 + 0.6, 'sheepish']], t), s), fx: faceAt([[0, 'curious'], [ch0 + 0.7, 'sheepish']], t), sneeze: s, look: [-0.6, 0.1], face: -1 };
      ch.Z = { x: 300, y: 1540, pose: poseLag([[0, 'stand'], [ch0 + 0.1, 'guard'], [ch0 + 0.9, 'shock']], t), fx: faceAt([[0, 'happy'], [ch0 + 0.1, 'shock']], t), look: [0.8, 0], face: 1, lean: t > ch0 ? 1 : 0 };
      ch.blast = { who: 'M', dir: -1, u: prog(t, ch0, ch0 + 0.7), size: 0.8 };
      ch.burst = { src: [600, 1000], dir: -1, u: prog(t, ch0, ch0 + 1.6), n: 40 };
      cam = { z: track([[0, 1.3], [ch0, 1.35], [3.0, 1.2]], t), c: track([[0, [520, 1250]], [3.0, [500, 1230]]], t), sh: t > ch0 && t < ch0 + 0.3 ? 9 : 0 };
      break;
    }
    case 1: { // "Max, smell this flower!" Zoe holds it under his nose; his nose starts to twitch
      ch.Z = { x: 380, y: 1540, pose: gest(poseLag([[0, 'stand'], [0.2, 'offer']], t), talkOf('Z', T), T, 'la'), fx: faceAt([[0, 'grin']], t), look: [0.8, -0.1], face: 1, hands: { r: 'fist' } };
      ch.Z.ik = { r: L2([480, 1200], [560, 980], ease(prog(t, 0.2, 0.9))) };
      ch.flowerZ = 1;
      ch.M = { x: 650, y: 1580, pose: sneezePose(poseLag([[0, 'stand']], t), 0.35 * prog(t, 1.4, 2.4)), fx: faceAt([[0, 'curious'], [1.2, 'dreamy']], t), sneeze: 0.35 * prog(t, 1.4, 2.4), look: [-0.7, 0.3], face: -1 };
      cam = { z: track([[0, 1.6], [2.4, 1.85]], t), c: track([[0, [520, 1120]], [2.4, [560, 1080]]], t) };
      break;
    }
    case 2: { // "Aaah... aaaah... CHOOO!" the big one: every petal blows off the tree
      const s = sneezeAt(t, ch0, 1.3);
      ch.M = { x: 650, y: 1580, pose: sneezePose(poseLag([[0, 'stand'], [ch0, 'duck'], [ch0 + 0.7, 'shrug']], t), s), fx: faceAt([[0, 'curious'], [ch0 + 0.7, 'sheepish']], t), sneeze: s, look: [0.6, -0.3], face: 1 };
      ch.Z = { x: 330, y: 1540, pose: poseLag([[0, 'offer'], [ch0, 'guard'], [ch0 + 0.8, 'hands_head']], t), fx: faceAt([[0, 'curious'], [ch0, 'shock'], [ch0 + 0.8, 'laugh']], t), look: [0.6, -0.6], face: 1 };
      ch.blast = { who: 'M', dir: 1, u: prog(t, ch0, ch0 + 0.8), size: 1.3 };
      ch.burst = { src: [960, 300], dir: 1, u: prog(t, ch0 + 0.05, ch0 + 1.8), n: 120, spread: 1.4 };
      ch.bare = prog(t, ch0, ch0 + 0.5); // the tree loses its blossom
      cam = { z: track([[0, 1.35], [ch0, 1.45], [ch0 + 0.15, 1.0], [3.4, 0.95]], t, eout), c: track([[0, [560, 1250]], [ch0, [600, 1230]], [ch0 + 0.15, [640, 1000]], [3.4, [640, 980]]], t), sh: t > ch0 && t < ch0 + 0.5 ? 14 : 0 };
      break;
    }
    case 3: { // the barber comes out, scissors snipping: "Need a haircut, young man?" Max, petals in his hair, nods; a cape on
      const walk = ease(prog(t, 0, 1.0));
      ch.G = { x: lerp(980, 860, walk), y: 1180, pose: gest(poseLag([[0, 'stand'], [1.0, 'explain']], t), talkOf('G', T) * 0.6, T, 'la'), fx: faceAt([[0, 'happy'], [1.2, 'grin']], t), look: [-0.6, 0.3], face: -1, hands: { r: 'fist' } };
      ch.scissors = { snip: t > 0.4 };
      ch.M = { x: 640, y: 1580, pose: poseLag([[0, 'stand'], [2.2, 'cool']], t), fx: faceAt([[0, 'curious'], [2.2, 'grin']], t), look: [0.6, -0.4], face: 1 };
      ch.Z = { x: 300, y: 1540, pose: P('stand'), fx: R.FACES.happy, look: [0.8, -0.2], face: 1 };
      ch.cape = prog(t, 2.4, 2.8); ch.bare = 1;
      cam = { z: track([[0, 1.05], [3.2, 1.15]], t), c: track([[0, [700, 1250]], [3.2, [720, 1200]]], t) };
      break;
    }
    case 4: { // "But then... the hair tickled his nose." close: snip snip, hair falls on his nose, it twitches
      ch.G = { x: 840, y: 1400, s: 0.95, pose: poseLag([[0, 'stand']], t), fx: faceAt([[0, 'happy'], [2.2, 'curious']], t), look: [-0.7, 0.5], face: -1, hands: { r: 'fist' } };
      ch.G.ik = { r: [700 + Math.sin(t * 6) * 30, 1010 + Math.cos(t * 4) * 20] };
      ch.scissors = { snip: true };
      const s = 0.85 * prog(t, 1.4, 3.1);
      ch.M = { x: 560, y: 1640, s: 1.0, pose: sneezePose(poseLag([[0, 'stand']], t), s), fx: faceAt([[0, 'happy'], [1.4, 'curious']], t), sneeze: s, look: [0.3, -0.5], face: 1 };
      ch.cape = 1; ch.snips = { x: 600, y: 760, u: t };
      ch.Z = null; ch.bare = 1;
      cam = { z: track([[0, 1.7], [3.2, 2.1]], t), c: track([[0, [640, 1060]], [3.2, [600, 1000]]], t) };
      break;
    }
    case 5: { // "Don't you dare!" the barber points the scissors; Max: aaah...
      ch.G = { x: 860, y: 1300, s: 0.9, pose: gest(poseLag([[0, 'stand'], [0.2, 'point']], t), talkOf('G', T) * 0.6, T, 'la'), fx: faceAt([[0, 'shock'], [0.3, 'stern']], t), look: [-0.8, 0.4], face: -1, hands: { r: 'fist' }, sweat: 1 };
      ch.scissors = { snip: false };
      const s = lerp(0.85, 1.0, prog(t, 0, 2.2));
      ch.M = { x: 560, y: 1640, s: 1.0, pose: sneezePose(poseLag([[0, 'stand']], t), s), fx: R.FACES.curious, sneeze: s, look: [0.3, -0.5], face: 1 };
      ch.cape = 1; ch.Z = null; ch.bare = 1;
      cam = { z: track([[0, 1.45], [2.2, 1.6]], t), c: track([[0, [700, 1080]], [2.2, [700, 1060]]], t) };
      break;
    }
    case 6: { // "CHOO!" the barber's hair flies off... it was a wig! It lands on the barber pole
      const s = sneezeAt(t, ch0, 0.05);
      ch.M = { x: 560, y: 1640, s: 1.0, pose: sneezePose(poseLag([[0, 'stand'], [ch0 + 0.5, 'sheepish']], t), s), fx: faceAt([[0, 'curious'], [ch0 + 0.6, 'sheepish']], t), sneeze: s, look: [0.4, -0.4], face: 1 };
      ch.cape = 1; ch.bare = 1;
      const fly = prog(t, ch0 + 0.05, ch0 + 1.2);
      ch.G = { x: 860, y: 1300, s: 0.9, pose: poseLag([[0, 'point'], [ch0 + 0.1, 'shock'], [ch0 + 0.9, 'hands_head']], t), fx: faceAt([[0, 'stern'], [ch0 + 0.1, 'shock'], [ch0 + 0.9, 'panic']], t), look: [-0.6, -0.3], face: -1, nocap: fly > 0 ? 1 : 0, hands: { r: 'fist' } };
      ch.blast = { who: 'M', dir: 1, u: prog(t, ch0, ch0 + 0.8), size: 1.1 };
      ch.wigFly = fly;
      ch.Z = { x: 250, y: 1560, pose: poseLag([[0, 'stand'], [ch0 + 0.2, 'shock']], t), fx: faceAt([[0, 'curious'], [ch0 + 0.2, 'shock']], t), look: [0.8, -0.3], face: 1 };
      cam = { z: track([[0, 1.4], [ch0, 1.4], [ch0 + 0.2, 0.9], [2.4, 0.88]], t, eout), c: track([[0, [700, 1060]], [ch0, [700, 1060]], [ch0 + 0.2, [600, 960]], [2.4, [590, 950]]], t), sh: t > ch0 && t < ch0 + 0.35 ? 12 : 0 };
      break;
    }
    case 7: { // "Bless you!" Zoe offers a tissue; the bald barber stares at his wig on the pole
      ch.Z = { x: 360, y: 1560, pose: gest(poseLag([[0, 'stand'], [0.2, 'offer']], t), talkOf('Z', T) * 0.6, T, 'la'), fx: faceAt([[0, 'grin']], t), look: [0.8, -0.2], face: 1, hands: { r: 'fist' } };
      ch.tissue = 1;
      ch.M = { x: 600, y: 1640, pose: P('sheepish'), fx: R.FACES.sheepish, look: [0.5, -0.4], face: 1, blush: 1 };
      ch.cape = 1; ch.bare = 1; ch.wigFly = 1;
      ch.G = { x: 860, y: 1300, s: 0.9, pose: poseLag([[0, 'hands_head'], [0.8, 'point_up']], t), fx: faceAt([[0, 'panic'], [0.8, 'worry']], t), look: [-0.9, -0.8], face: -1, nocap: 1 };
      cam = { z: track([[0, 1.0], [2.0, 1.05]], t), c: track([[0, [620, 1000]], [2.0, [600, 980]]], t) };
      break;
    }
    case 8: { // the barber sneezes too: "Aaah... aaah... CHOOO!" the kids' hair blows wild, they slide back
      const s = sneezeAt(t, ch0, 0.9);
      ch.G = { x: 880, y: 1300, s: 0.9, pose: sneezePose(poseLag([[0, 'stand'], [ch0 + 0.5, 'sheepish']], t), s), fx: faceAt([[0, 'curious'], [ch0 + 0.6, 'sheepish']], t), sneeze: s, look: [-0.6, 0.2], face: -1, nocap: 1, blush: t > ch0 + 0.6 ? 1 : 0 };
      const slide = eout(prog(t, ch0, ch0 + 0.5));
      ch.M = { x: lerp(600, 520, slide), y: 1640, pose: poseLag([[0, 'stand'], [ch0, 'guard'], [ch0 + 0.7, 'laugh' in R.POSES ? 'laugh' : 'cheer']], t), fx: faceAt([[0, 'curious'], [ch0, 'shock'], [ch0 + 0.7, 'laugh']], t), look: [0.6, -0.3], face: 1, wild: t > ch0 ? 1 : 0 };
      ch.Z = { x: lerp(360, 250, slide), y: 1560, pose: poseLag([[0, 'stand'], [ch0, 'guard'], [ch0 + 0.7, 'cheer']], t), fx: faceAt([[0, 'curious'], [ch0, 'shock'], [ch0 + 0.7, 'laugh']], t), look: [0.7, -0.3], face: 1, wild: t > ch0 ? 1 : 0 };
      ch.cape = 1; ch.bare = 1; ch.wigFly = 1;
      ch.blast = { who: 'G', dir: -1, u: prog(t, ch0, ch0 + 0.8), size: 1.0 };
      ch.burst = { src: [800, 900], dir: -1, u: prog(t, ch0, ch0 + 1.5), n: 50 };
      cam = { z: track([[0, 1.2], [ch0, 1.3], [ch0 + 0.15, 1.0], [3.2, 0.98]], t, eout), c: track([[0, [720, 1060]], [ch0, [760, 1060]], [ch0 + 0.15, [600, 1060]], [3.2, [600, 1060]]], t), sh: t > ch0 && t < ch0 + 0.35 ? 11 : 0 };
      break;
    }
    case 9: { // Zoe, wild hair, peace sign: "What would YOU blow away?"; the barber puts his wig back on, crooked
      ch.Z = { x: 380, y: 1560, pose: gest(poseLag([[0, 'stand'], [0.2, 'wave']], t), talkOf('Z', T) * 0.4, T, 'la'), fx: faceAt([[0, 'grin'], [1.2, 'laugh']], t), wink: t > 1.2 && t < 1.8 ? 1 : 0, look: [0, 0.1], face: 1, hands: { r: 'peace' }, wild: 1 };
      ch.M = { x: 720, y: 1620, pose: poseLag([[0, 'cheer']], t), fx: R.FACES.laugh, look: [-0.4, 0], face: -1, wild: 1 };
      const on = prog(t, 0.6, 1.3);
      ch.G = { x: 900, y: 1250, s: 0.85, pose: poseLag([[0, 'point_up'], [1.3, 'fistbump']], t), fx: faceAt([[0, 'worry'], [1.3, 'grin']], t), look: [-0.5, 0.4], face: -1, nocap: 1, hands: { r: t > 1.3 ? 'thumb' : 'fist' } };
      ch.wigBack = on; ch.cape = 1; ch.bare = 1;
      const u = prog(t, 1.9, 2.8);
      if (u > 0) ch.burst = { src: [1100, 700], dir: -1, u, n: 80, spread: 0.8 };
      cam = { z: track([[0, 1.15], [1.6, 1.25], [2.8, 1.3]], t), c: track([[0, [620, 1150]], [2.8, [600, 1160]]], t) };
      break;
    }
  }
  return { cam, ch, plate };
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
  const bg = `<image href="${WIDE}" x="-70" y="-124" width="1220" height="2168" preserveAspectRatio="none"/>`;
  let w = '';
  if (ch.wigFly > 0) { const u = ch.wigFly, start = [860, 1300 - 640 * 0.9 + LIFT * 0];
    const p = L2(start, [POLE[0] + 10, POLE[1] - 40 + LIFT], ease(u)); const y = p[1] - Math.sin(u * Math.PI) * 300;
    if (!ch.wigBack) w += wig(p[0], y, lerp(0.9, 0.75, u), u * 720); }
  const order = ['G', 'Z', 'M'];
  const drawn = {};
  for (const who of order) { const a = ch[who]; if (!a) continue; const x = a.x ?? HOME[who].x, y = a.y ?? HOME[who].y, sc = a.s ?? HOME[who].s; w += shadowAt(x, y, 80 * sc); }
  for (const who of order) {
    const a = ch[who]; if (!a) continue;
    const st = { ...a, face: a.face ?? HOME[who].face };
    if (who === 'G' && ch.wigBack !== undefined) st.nocap = ch.wigBack < 1 ? 1 : 0;
    drawn[who] = actor(who, st, T);
    let svg = drawn[who].svg;
    const sc = a.s ?? HOME[who].s, f = st.face;
    if (a.wild) svg = windHair(drawn[who].head, -1, sc * 0.9, who === 'Z' ? '#3a2418' : '#5a3a22', who === 'Z' ? 3 : 0) + svg;
    if (who === 'M' && ch.cape > 0) svg += `<g opacity="${ch.cape}">${cape([drawn.M.head[0], drawn.M.head[1] + 170 * sc], sc * 0.72)}</g>`;
    if (who === 'G' && ch.scissors && drawn.G) svg += O.JOBS.barber.prop(drawn.G.rhand, f, T, ch.scissors.snip ? 1 : 0);
    if (who === 'Z' && ch.flowerZ && drawn.Z) svg += flower(drawn.Z.rhand, 0.9);
    if (who === 'Z' && ch.tissue && drawn.Z) svg += `<path transform="translate(${drawn.Z.rhand[0]},${drawn.Z.rhand[1] - 30})" d="M-30 -30 Q0 -50 30 -30 Q40 10 30 30 Q0 42 -30 30 Q-40 0 -30 -30Z" fill="#fff" stroke="${K}" stroke-width="5"/>`;
    w += svg;
  }
  if (ch.wigBack !== undefined && drawn.G) { const u = ch.wigBack, h = drawn.G.head, gs = ch.G.s ?? HOME.G.s;
    const from = [POLE[0] + 10, POLE[1] - 40 + LIFT];
    if (u < 1) { const p = L2(from, h, ease(u)); w += wig(p[0], p[1] - Math.sin(u * Math.PI) * 200, lerp(0.75, gs, u), -u * 360); }
    else w += wig(h[0] + 8, h[1] - 6, gs, 14); }
  if (ch.snips && drawn.M) w += snips(drawn.M.head[0] + 20, drawn.M.head[1] - 60, ch.snips.u);
  if (ch.blast && drawn[ch.blast.who]) { const h = drawn[ch.blast.who].head, sc = ch[ch.blast.who].s ?? HOME[ch.blast.who].s; w += blast([h[0] + ch.blast.dir * 60 * sc, h[1] + 50 * sc], ch.blast.dir, ch.blast.u, ch.blast.size * sc); }
  if (ch.burst) w += burst(ch.burst.src, ch.burst.dir, ch.burst.u, ch.burst.n, ch.burst.spread || 1);
  if (ch.Z && ch.Z.wink && drawn.Z) { const h = drawn.Z.head; w += star(h[0] + 130, h[1] - 80, 2.2 * Math.sin(prog(t, 1.2, 1.8) * Math.PI), 1, '#ffe36b'); }
  if (ch.G && drawn.G && i === 9 && t > 1.3) { const h = drawn.G.rhand; w += star(h[0] - 10, h[1] - 70, 2.6 * Math.sin(prog(t, 1.3, 1.9) * Math.PI), 1, '#ffe36b'); }
  w += fallPetals(T, ch.bare >= 1 ? 8 : 26);
  const sh = c.sh ? `translate(${Math.sin(T * 71) * c.sh},${Math.cos(T * 53) * c.sh})` : '';
  const defs = `<defs><filter id="dof"><feGaussianBlur stdDeviation="2.5"/></filter>${mbF}
    <radialGradient id="vig" cx="50%" cy="48%" r="75%"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#2b1d10" stop-opacity=".32"/></radialGradient></defs>`;
  void CLOSE;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${defs}<rect width="1080" height="1920" fill="#c9d6e3"/>
    <g ${mbF ? 'filter="url(#mb)"' : ''}><g transform="${sh} translate(540,960) scale(${c.z}) translate(${-c.c[0]},${-c.c[1]})">${bg}<g transform="translate(0,${-LIFT})">${w}</g></g></g>
    <rect width="1080" height="1920" fill="#ffcf73" opacity=".07"/><rect width="1080" height="1920" fill="url(#vig)"/>
    ${hook(T)}${caption(T)}${transition(T)}</svg>`;
}
function transition(T) { for (let k = 1; k < SH.length; k++) { const d = T - SH[k].start; if (d >= 0 && d < 0.07) return `<rect width="1080" height="1920" fill="#000" opacity="${0.25 * (1 - d / 0.07)}"/>`; } return ''; }
function hook(T) {
  if (T > SH[0].start + 2.9) return '';
  const words = LINES[0][1].split(' '), v = VO[0], st = SH[0].vo; let o = '';
  const rows = [words.slice(0, 4), words.slice(4)];
  let idx = 0;
  rows.forEach((row, r) => { let spans = ''; row.forEach(wd => { const at = st + idx / words.length * v; const a = clamp((T - at) / 0.12);
      spans += `<tspan opacity="${a}" fill="${/sneeze|strong/i.test(wd) ? '#ffb3c8' : '#fff'}">${wd} </tspan>`; idx++; });
    o += `<text x="540" y="${300 + r * 112}" font-family="Luckiest Guy" font-size="${r ? 96 : 84}" text-anchor="middle" stroke="#2b1d3a" stroke-width="16" paint-order="stroke" stroke-linejoin="round">${spans}</text>`; });
  const fade = 1 - clamp((T - SH[0].start - 2.5) / 0.4);
  return `<g opacity="${fade}">${o}</g>`;
}
const COL = { G: '#ff8f8f', M: '#ffb04a', Z: '#c9b3ff', N: '#ffb3c8' };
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
