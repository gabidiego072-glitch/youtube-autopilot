// "What if your chalk drawings came to life?" A sunny town square. Max's chalk ball peels off the pavement and
// bounces; he draws a dog, it jumps up and runs round him; Zoe draws a kite and it flies. The painter is rolling
// fresh blue paint on the wall ("Nobody touch my wall")... but then the chalk dog finds the paint tray and runs
// across the wall leaving green paw prints. Max draws a bone and throws it: the dog fetches. The painter looks at
// his wall: "Wait... I love it!" (thumbs-up). Zoe (peace sign): "What would YOU draw?"
const fs = require('fs');
const R = require('../../lib/rig2.js');
const O = require('../../lib/outfits.js');
const K = R.K;
const LINES = JSON.parse(fs.readFileSync('lines.json', 'utf8'));
const AMP = JSON.parse(fs.readFileSync('amp.json', 'utf8'));
const VO = AMP.map(a => a.length / 30);
const DUR = [3.2, 2.2, 3.2, 3.0, 3.4, 3.2, 2.0, 2.8, 3.0, 2.6];
const OFF = [0.2, 0.25, 0.3, 0.3, 0.3, 0.3, 0.2, 0.25, 0.3, 0.3];
const SH = []; { let a = 0; DUR.forEach((d, i) => { SH.push({ start: a, vo: a + OFF[i], dur: d }); a += d; }); }
const TOTAL = SH[SH.length - 1].start + SH[SH.length - 1].dur;
const img = f => 'data:image/jpeg;base64,' + fs.readFileSync(f).toString('base64');
const WIDE = img('../../backgrounds/chalk_square_wide.jpg'), CLOSE = img('../../backgrounds/chalk_square_close.jpg');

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

// ---------- cast
const STY = { Z: { shirt: '#7c5cff', hair: 'pony' }, M: { shirt: '#ff8a1f' }, G: O.JOBS.painter.style };
const SEED = { G: 0.4, M: 1.3, Z: 2.1 };
const HOME = { Z: { x: 270, y: 1500, s: 0.86, face: 1 }, M: { x: 660, y: 1560, s: 0.9, face: -1 }, G: { x: 860, y: 1010, s: 0.72, face: -1 } };
function actor(who, st, T) {
  const talk = st.talk ?? talkOf(who, T); const s0 = sacc(T, SEED[who] * 3);
  const look = st.look ? [st.look[0] + s0[0], st.look[1] + s0[1]] : undefined;
  return R.draw({ t: T, blink: blinkAt(T, SEED[who]), style: STY[who], talk, vis: 0.5 + 0.5 * Math.sin(T * 21 + SEED[who] * 5),
    browUp: Math.max(0, talk - 0.65) * 30, shadow: 0, ...HOME[who], ...st, y: GY(st.y ?? HOME[who].y), look, pose: idle(st.pose, T, SEED[who]) });
}
// The pavement is drawn closer to the wall than the plate's own depth: ground y below 1080 is pulled up (kids
// stand nearer the painter, the wall stays in frame). Close-up shots (plate) are left alone.
let PL = false;
const GY = y => PL || y <= 1080 ? y : 1080 + (y - 1080) * 0.62;
const DRAW = 1.45; // chalk drawings are drawn big
const shadowAt = (x, y, rx, o = 0.2) => `<ellipse cx="${x + 10}" cy="${GY(y) + 4}" rx="${rx}" ry="${rx * 0.17}" fill="#3a3a4a" opacity="${o}"/>`;

// ---------- chalk: grainy strokes (a turbulence wobble + broken dashes), drawn progressively with `p`
const CH = { pink: '#ff8fbf', white: '#fbfbf2', yellow: '#ffe066', blue: '#7fd4ff', orange: '#ffad5c' };
function cl(d, col, p = 1, w = 10) {
  if (p <= 0) return '';
  return `<path d="${d}" pathLength="100" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"
    stroke-dasharray="${p >= 1 ? '9 1.2' : `${p * 100} 200`}" filter="url(#chk)" opacity=".95"/>`;
}
const fillc = (d, col, o) => o > 0 ? `<path d="${d}" fill="${col}" opacity="${0.28 * o}" filter="url(#chk)"/>` : '';
// a drawing lying on the ground (up = 0, squashed into the pavement's perspective) or standing up alive (up = 1)
function stand(x, y, up, s, inner, flip = 1, extra = '') {
  const sy = lerp(0.34, 1, up), sk = (1 - up) * -8;
  return `<g transform="translate(${x},${GY(y)}) scale(${s * DRAW * flip},${s * DRAW * sy}) skewX(${sk})${extra}">${inner}</g>`;
}
function ball(p = 1, spin = 0) {
  const d = 'M0 -92 a46 46 0 1 1 -0.1 0';
  return fillc(d, CH.pink, p) + cl(d, CH.pink, p) + `<g transform="rotate(${spin} 0 -46)">${cl('M-44 -56 Q0 -30 44 -56', CH.white, (p - 0.5) * 2, 7)}${cl('M-30 -82 Q0 -60 30 -82', CH.white, (p - 0.7) * 3, 6)}</g>`;
}
// the chalk dog, facing right, feet on y = 0. ph: run phase, wag: tail, paint: green on the paws
function dog(p = 1, ph = 0, wag = 0, paint = 0, mouth = 0) {
  const col = CH.white; let o = '';
  const leg = (x, a) => { const fx = x + Math.sin(ph + a) * 22, fy = -Math.max(0, Math.cos(ph + a)) * 16;
    return cl(`M${x} -52 L${(x + fx) / 2 + 4} -26 L${fx} ${fy}`, col, (p - 0.55) * 4, 10) + (paint > 0 && p > 0.8 ? `<ellipse cx="${fx + 4}" cy="${fy - 2}" rx="13" ry="9" fill="#46c46a" stroke="${K}" stroke-width="3" opacity="${paint}"/>` : ''); };
  o += leg(-50, Math.PI) + leg(-34, 0);
  const body = 'M-70 -84 Q-72 -46 -20 -46 L40 -46 Q74 -48 70 -84 Q66 -118 10 -118 L-30 -118 Q-70 -118 -70 -84Z';
  o += fillc(body, col, p) + cl(body, col, p * 1.6);
  o += leg(38, Math.PI / 2) + leg(54, -Math.PI / 2);
  o += cl(`M-68 -96 Q${-100 - wag * 10} ${-130 + Math.abs(wag) * 6} ${-96 + wag * 26} -158`, col, (p - 0.4) * 3, 9);
  const head = 'M62 -118 a40 36 0 1 1 0.1 0';
  o += `<g transform="translate(0,${mouth * -3})">${fillc('M50 -150 a40 36 0 1 1 0.1 0', col, p)}${cl('M50 -150 a40 36 0 1 1 0.1 0', col, (p - 0.2) * 2)}
    ${cl('M70 -176 Q44 -180 40 -128', col, (p - 0.5) * 3, 9)}
    ${p > 0.75 ? `<circle cx="104" cy="-156" r="7" fill="${K}"/><ellipse cx="128" cy="-140" rx="10" ry="8" fill="${K}"/>
      <path d="M98 -126 Q112 ${-116 + mouth * 10} 126 -126" stroke="${K}" stroke-width="5" fill="none" stroke-linecap="round"/>
      ${mouth > 0.3 ? `<path d="M108 -122 q6 ${16 * mouth} 14 0" fill="#ff7f8f" stroke="${K}" stroke-width="3"/>` : ''}` : ''}</g>`;
  void head;
  return o;
}
function kite(p = 1, flap = 0) {
  const d = 'M0 -170 L58 -92 L0 0 L-58 -92Z';
  return fillc(d, CH.yellow, p) + cl(d, CH.orange, p * 1.3) + cl('M0 -170 L0 0 M-58 -92 L58 -92', CH.orange, (p - 0.5) * 2.5, 7)
    + cl(`M0 0 Q${18 + flap * 12} 40 ${-6 - flap * 10} 80 Q${-24 + flap * 8} 120 ${6 + flap * 12} 160`, CH.blue, (p - 0.6) * 3, 7)
    + (p > 0.9 ? [50, 100, 150].map((y, k) => `<path transform="translate(${Math.sin(flap * 2 + k) * 10},${y})" d="M-14 -8 L0 0 L-14 8Z M14 -8 L0 0 L14 8Z" fill="${CH.pink}" stroke="${K}" stroke-width="2.5"/>`).join('') : '');
}
function bone(p = 1) {
  const d = 'M-46 -16 a12 12 0 1 1 10 -16 L36 -32 a12 12 0 1 1 10 16 a12 12 0 1 1 -10 16 L-36 0 a12 12 0 1 1 -10 -16Z';
  return fillc(d, CH.white, p) + cl(d, CH.white, p * 1.2, 8);
}
const chalkStick = (h, col) => `<g transform="translate(${h[0]},${h[1]}) rotate(30)"><rect x="-7" y="-4" width="14" height="40" rx="5" fill="${col}" stroke="${K}" stroke-width="4"/></g>`;
const star = (x, y, s, o = 1, c = '#fffbe0') => `<path transform="translate(${x},${y}) scale(${s})" d="M0 -12 L3 -3 L12 0 L3 3 L0 12 L-3 3 L-12 0 L-3 -3Z" fill="${c}" opacity="${o}" stroke="${K}" stroke-width="${o > 0.3 ? 1.5 : 0}"/>`;
function dust(x, y, u, n = 8, col = '#fbfbf2') { if (u <= 0 || u >= 1) return ''; let o = ''; y = GY(y);
  for (let k = 0; k < n; k++) { const a = -Math.PI * hash(k + x); const r = 40 + 120 * u * (0.5 + hash(k * 3 + y));
    o += `<circle cx="${x + Math.cos(a) * r}" cy="${y + Math.sin(a) * r * 0.6}" r="${(10 - 7 * u)}" fill="${col}" opacity="${0.9 * (1 - u)}"/>`; }
  return o; }

// ---------- the wall: fresh blue paint (rolled on in strips) and the dog's green paw prints
const PATCH = [360, 700, 520, 140]; // x, y, width, height of the freshly painted strip (world coords)
function paintPatch(cover) { // cover 0..1: how much of the strip is painted, from the right
  if (cover <= 0) return ''; const [x, y, w, h] = PATCH; const ww = w * cover;
  let o = `<rect x="${x + w - ww}" y="${y}" width="${ww}" height="${h}" fill="#5aa9e6"/>`;
  for (let k = 0; k < Math.ceil(cover * 9); k++) o += `<rect x="${x + w - (k + 1) * w / 9}" y="${y}" width="${w / 9 * 0.92}" height="${h}" fill="#6fb6ee" opacity=".5"/>`;
  return o + `<rect x="${x + w - ww}" y="${y}" width="${ww}" height="${h}" fill="none" stroke="#3f86c4" stroke-width="3" opacity=".6"/>`;
}
// the dog's run over the wall: from the paint tray, up onto the strip, along it to the left, then a hop down
const TRAY = [930, 1040];
const RUN = [[560, 1640], [900, 1120], [TRAY[0], TRAY[1]], [870, 830], [760, 770], [640, 800], [520, 760], [410, 810], [300, 920]];
const PAWS = [];
for (let k = 0; k < 15; k++) { const u = 0.32 + k / 14 * 0.6; PAWS.push({ u, p: runPos(u), side: k % 2 }); }
function runPos(u) { const n = RUN.length - 1; const f = clamp(u) * n; const i = Math.min(n - 1, Math.floor(f)); const x = f - i;
  return [lerp(RUN[i][0], RUN[i + 1][0], x), lerp(RUN[i][1], RUN[i + 1][1], x) - Math.sin(x * Math.PI) * 50]; }
function paws(upto) { let o = '';
  for (const q of PAWS) { if (q.u > upto) break; const [x, y] = q.p; const yy = y + (q.side ? 12 : -4);
    o += `<g transform="translate(${x},${yy + 6})"><ellipse rx="13" ry="11" fill="#46c46a"/>${[-12, 0, 12].map(dx => `<circle cx="${dx}" cy="-16" r="5.5" fill="#46c46a"/>`).join('')}</g>`; }
  return o; }
function tray(p, splash = 0) {
  const [x, y] = p; let o = `<path d="M${x - 70} ${y - 10} L${x + 70} ${y - 10} L${x + 54} ${y + 16} L${x - 54} ${y + 16}Z" fill="#9aa6b2" stroke="${K}" stroke-width="5"/>
    <ellipse cx="${x - 4}" cy="${y - 8}" rx="58" ry="8" fill="#46c46a"/>`;
  if (splash > 0 && splash < 1) for (let k = 0; k < 9; k++) { const a = -Math.PI * (0.15 + 0.7 * hash(k * 5)); const r = 160 * splash * (0.6 + 0.6 * hash(k));
    o += `<circle cx="${x + Math.cos(a) * r}" cy="${y - 10 + Math.sin(a) * r + 300 * splash * splash}" r="${11 - 6 * splash}" fill="#46c46a" stroke="${K}" stroke-width="2.5"/>`; }
  return o;
}

// ---------- shots
const P = n => R.POSES[n];
function shot(i, t, T) {
  const ch = {}; let cam, plate = false;
  ch.Z = { pose: P('stand'), fx: R.FACES.happy, look: [0.6, 0] };
  ch.M = { pose: P('stand'), fx: R.FACES.happy, look: [-0.6, 0] };
  ch.G = { pose: P('stand'), fx: R.FACES.happy, look: [-0.5, 0.3] };
  ch.cover = 0.55; ch.paws = 0; ch.tray = true;
  switch (i) {
    case 0: { // hook: the pink chalk ball Max just drew peels off the pavement and bounces
      const up = back(prog(t, 0.25, 0.75));
      const bt = Math.max(0, t - 0.6), hop = Math.abs(Math.sin(bt * 4.2)) * 260 * Math.exp(-bt * 0.15) * (t > 0.6 ? 1 : 0);
      ch.ball = { x: 470 + bt * 60, y: 1700 - hop, up, p: 1, s: 1.1, sq: t > 0.6 && hop < 25 ? 0.25 : 0, spin: bt * 200 };
      ch.M = { x: 680, y: 1600, pose: poseLag([[0, 'scoop'], [0.55, 'shock'], [1.4, 'cheer']], t), fx: faceAt([[0, 'curious'], [0.5, 'shock'], [1.4, 'laugh']], t), look: [-0.7, 0.5], face: -1, hands: { r: 'fist' } };
      if (t < 0.5) ch.M.ik = { r: [560, 1690 - 30 * Math.sin(t * 20)] };
      ch.chalk = { M: CH.pink };
      ch.Z = { x: 230, y: 1470, s: 0.84, pose: poseLag([[0, 'stand'], [0.8, 'shock'], [1.8, 'point']], t), fx: faceAt([[0, 'happy'], [0.8, 'shock']], t), look: [0.8, 0.4], face: 1, hands: { r: 'point' } };
      ch.G = null; ch.cover = 0.35;
      cam = { z: track([[0, 1.25], [3.2, 1.1]], t), c: track([[0, [520, 1450]], [3.2, [520, 1420]]], t) };
      break;
    }
    case 1: { // close on Zoe; the ball bounces right through the shot
      ch.Z = { pose: gest(poseLag([[0, 'shock'], [0.3, 'point']], t), talkOf('Z', T), T, 'la'), fx: faceAt([[0, 'shock'], [0.9, 'laugh']], t), look: [0.8, 0.1], hands: { r: 'point' } };
      const bx = lerp(1300, -200, prog(t, 0.6, 2.2)); const hop = Math.abs(Math.sin(t * 5)) * 380;
      ch.ballFront = { x: bx, y: 1620 - hop, s: 1.3, spin: -t * 300 };
      ch.M = null; ch.G = null; plate = true;
      cam = { z: track([[0, 1.85], [2.2, 1.95]], t), c: [300, 1100] };
      break;
    }
    case 2: { // "Watch this one!" Max draws a dog; it shakes itself up off the ground and runs round him
      const p = ease(prog(t, 0.55, 1.5)), up = back(prog(t, 1.6, 2.0));
      const run = prog(t, 2.0, 3.2), a = run * Math.PI * 1.6;
      ch.dog = { x: 480 + (run > 0 ? Math.sin(a) * 140 : 0), y: 1720 - (run > 0 ? Math.cos(a) * 40 - 40 : 0), up, p, ph: run * 30, wag: Math.sin(T * 18) * (up > 0.5 ? 1 : 0), flip: run > 0 && Math.cos(a) < 0 ? -1 : 1, mouth: t > 1.9 ? 0.6 : 0, bark: 1.95 };
      ch.M = { x: 700, y: 1600, pose: gest(poseLag([[0, 'cool'], [0.45, 'scoop'], [1.55, 'cheer']], t), talkOf('M', T) * 0.5, T, ''), fx: faceAt([[0, 'grin'], [1.6, 'laugh']], t), look: [-0.7, 0.4], face: -1, hands: { r: 'fist' } };
      if (t > 0.45 && t < 1.55) ch.M.ik = { r: [ch.dog.x + 60 + Math.sin(t * 13) * 70, 1700 + Math.cos(t * 9) * 20] };
      ch.chalk = { M: CH.white };
      ch.Z = { x: 230, y: 1470, s: 0.84, pose: poseLag([[0, 'stand'], [2.0, 'cheer']], t), fx: faceAt([[0, 'curious'], [2.0, 'laugh']], t), look: [0.8, 0.4], face: 1 };
      ch.ball = { x: 900, y: 1640 - Math.abs(Math.sin(T * 4.2)) * 200, up: 1, p: 1, s: 1.0, spin: T * 200 };
      ch.G = null; ch.cover = 0.4;
      cam = { z: track([[0, 1.3], [1.6, 1.4], [3.2, 1.2]], t), c: track([[0, [560, 1520]], [1.6, [540, 1560]], [3.2, [540, 1480]]], t) };
      break;
    }
    case 3: { // "My turn!" Zoe draws a kite: it peels up and flies off on its string, the dog jumps after it
      const p = ease(prog(t, 0.45, 1.3)), up = back(prog(t, 1.35, 1.7));
      const fly = ease(prog(t, 1.7, 3.0));
      ch.kite = { x: lerp(330, 260, fly), y: lerp(1760, 760, fly), up, p, s: lerp(1, 1.15, fly), rot: Math.sin(T * 3) * 8 * fly };
      ch.Z = { x: 230, y: 1500, pose: gest(poseLag([[0, 'cheer'], [0.4, 'scoop'], [1.4, 'point_up']], t), talkOf('Z', T) * 0.5, T, ''), fx: faceAt([[0, 'grin'], [1.5, 'laugh']], t), look: [0.4, t < 1.4 ? 0.6 : -0.6], face: 1, hands: { r: 'fist' } };
      if (t > 0.4 && t < 1.4) ch.Z.ik = { r: [330 + Math.sin(t * 12) * 60, 1720 + Math.cos(t * 8) * 30] };
      ch.chalk = { Z: CH.yellow };
      ch.string = t > 1.4;
      const j = prog(t, 2.0, 2.6);
      ch.dog = { x: lerp(520, 420, j), y: 1700 - Math.sin(j * Math.PI) * 240, up: 1, p: 1, ph: T * 14, wag: Math.sin(T * 18), flip: -1, mouth: 0.6 };
      ch.M = { x: 700, y: 1600, pose: poseLag([[0, 'cheer'], [1.8, 'point_up']], t), fx: R.FACES.laugh, look: [-0.5, -0.6], face: -1 };
      ch.G = null; ch.cover = 0.45;
      cam = { z: track([[0, 1.2], [1.5, 1.2], [3.0, 1.0]], t), c: track([[0, [450, 1550]], [1.5, [450, 1550]], [3.0, [480, 1250]]], t) };
      break;
    }
    case 4: { // the painter rolls fresh blue paint on the wall: "Fresh paint! Nobody touch my wall."
      const roll = Math.sin(t * 5.5);
      ch.cover = lerp(0.5, 0.82, prog(t, 0, 2.6));
      ch.G = { x: 880, pose: gest(poseLag([[0, 'stand']], t), talkOf('G', T) * 0.6, T, 'la'), fx: faceAt([[0, 'happy'], [1.4, 'stern']], t), look: [-0.4, 0.3], face: -1, hands: { r: 'fist', l: 'point' } };
      ch.G.ik = { r: [770, 920 + roll * 40] };
      if (t > 1.4) ch.G.ik.l = [690, 930];
      ch.roller = { rot: -8 };
      ch.Z = { x: 230, y: 1500, pose: P('point_up'), fx: R.FACES.happy, look: [0.6, -0.3], face: 1, hands: { r: 'fist' } }; ch.string = true;
      ch.kite = { x: 260, y: 760 + Math.sin(T * 2) * 20, up: 1, p: 1, s: 1.15, rot: Math.sin(T * 3) * 8 };
      ch.dog = { x: 560, y: 1640, up: 1, p: 1, ph: 0, wag: Math.sin(T * 14), flip: 1, mouth: 0.4 };
      ch.M = { x: 700, y: 1600, pose: P('stand'), fx: R.FACES.curious, look: [0.6, -0.6], face: 1 };
      cam = { z: track([[0, 1.05], [3.4, 1.15]], t), c: track([[0, [580, 1250]], [3.4, [640, 1150]]], t) };
      break;
    }
    case 5: { // "But then... the dog found the paint." Into the tray, splash, and across the wall
      const u = prog(t, 0.7, 3.0); ch.run = u;
      const pos = runPos(u); const onWall = u > 0.3;
      ch.dog = { x: pos[0], y: pos[1], up: 1, p: 1, ph: T * 22, wag: Math.sin(T * 20), flip: u > 0.38 ? -1 : 1, mouth: 0.7, paint: u > 0.26 ? 1 : 0, s: onWall ? 0.45 : lerp(1, 0.5, prog(u, 0, 0.3)) };
      if (t < 0.7) ch.dog = { ...ch.dog, x: 560, y: 1640, s: 1, ph: 0, flip: 1, sniff: 1 };
      ch.splash = prog(u, 0.24, 0.34); ch.paws = u; ch.cover = 0.82;
      ch.G = { x: 880, pose: poseLag([[0, 'stand'], [2.2, 'shock']], t), fx: faceAt([[0, 'happy'], [2.2, 'shock']], t), look: [-0.6, -0.3], face: -1, hands: { r: 'fist' } };
      ch.G.ik = { r: [770, 940] }; ch.roller = { rot: -8 };
      ch.M = { x: 700, y: 1600, pose: poseLag([[0, 'stand'], [1.2, 'shock']], t), fx: faceAt([[0, 'curious'], [1.2, 'shock']], t), look: [0.5, -0.6], face: 1 };
      ch.Z = null;
      cam = { z: track([[0, 1.15], [3.2, 1.25]], t), c: track([[0, [620, 1350]], [1.4, [720, 1180]], [3.2, [560, 1020]]], t) };
      break;
    }
    case 6: { // close on the painter: "My wall!"
      ch.G = { pose: gest(poseLag([[0, 'shock'], [0.25, 'hands_head']], t), talkOf('G', T) * 0.4, T, ''), fx: faceAt([[0, 'shock'], [0.4, 'panic']], t), look: [-0.8, -0.2], face: -1, sweat: 1, x: 760, y: 1500, s: 1.0 };
      ch.M = null; ch.Z = null; ch.tray = false; plate = true;
      cam = { z: track([[0, 1.7], [2.0, 1.95]], t, eout), c: [760, 1120] };
      break;
    }
    case 7: { // "Here, boy! Fetch!" Max draws a bone, it pops up, he throws it; the dog jumps off the wall and catches it
      const p = ease(prog(t, 0.2, 0.75)), pop = back(prog(t, 0.75, 1.0));
      const thr = prog(t, 1.35, 2.1), catchT = 2.05;
      ch.M = { x: 700, y: 1600, pose: gest(poseLag([[0, 'scoop'], [0.85, 'stand'], [1.1, 'windup'], [1.35, 'throw']], t), talkOf('M', T) * 0.4, T, 'la'), fx: faceAt([[0, 'grin'], [1.35, 'laugh']], t), look: [-0.5, -0.2], face: -1, hands: { r: 'fist' } };
      if (t < 0.8) ch.M.ik = { r: [610 + Math.sin(t * 14) * 40, 1690] };
      ch.chalk = t < 0.8 ? { M: CH.white } : null;
      if (t < 0.85) ch.boneG = { x: 610, y: 1700, p, up: pop };
      ch.boneHeld = t >= 0.85 && t < 1.35;
      if (thr > 0) ch.boneFly = { pt: L2([620, 1200], [330, 1260], thr), y2: -Math.sin(thr * Math.PI) * 260, rot: thr * 540, done: t > catchT };
      const d = prog(t, 1.3, catchT);
      ch.dog = { x: lerp(300, 330, d), y: lerp(920, 1500, d) - Math.sin(d * Math.PI) * 300, up: 1, p: 1, ph: T * 18, wag: Math.sin(T * 20), flip: 1, mouth: t > catchT ? 0 : 0.8, paint: 1, s: lerp(0.45, 1.0, d), bone: t > catchT };
      if (t > catchT + 0.15) { ch.dog.y = 1500; ch.dog.sit = 1; }
      ch.paws = 1; ch.cover = 0.82;
      ch.G = { x: 880, pose: poseLag([[0, 'hands_head'], [2.2, 'stand']], t), fx: faceAt([[0, 'worry'], [2.1, 'curious']], t), look: [-0.7, 0], face: -1 };
      ch.Z = { x: 160, y: 1500, pose: poseLag([[0, 'stand'], [catchT, 'cheer']], t), fx: faceAt([[0, 'curious'], [catchT, 'laugh']], t), look: [0.7, -0.2], face: 1 };
      cam = { z: track([[0, 1.0], [2.8, 1.05]], t), c: track([[0, [560, 1300]], [2.8, [520, 1280]]], t) };
      break;
    }
    case 8: { // the painter looks at his wall again — the paw prints are a pattern — "Wait... I love it!" thumbs-up
      ch.paws = 1; ch.cover = 0.82;
      const look = prog(t, 0.2, 1.0);
      ch.G = { x: 880, pose: gest(poseLag([[0, 'stand'], [0.3, 'think'], [1.35, 'fistbump']], t), talkOf('G', T) * 0.5, T, 'la'),
        fx: faceAt([[0, 'curious'], [0.9, 'dreamy'], [1.35, 'grin']], t), look: [-0.8, look > 0.5 ? -0.5 : 0], face: -1, hands: { r: t > 1.35 ? 'thumb' : 'mitt' } };
      ch.M = { x: 420, y: 1600, pose: poseLag([[0, 'stand'], [1.5, 'cheer']], t), fx: faceAt([[0, 'sheepish'], [1.5, 'laugh']], t), look: [0.6, -0.6], face: 1 };
      ch.dog = { x: 230, y: 1650, up: 1, p: 1, ph: 0, wag: Math.sin(T * 22), flip: 1, mouth: 0, paint: 1, bone: true, sit: 1 };
      ch.Z = null; ch.thumbStar = 1.4;
      cam = { z: track([[0, 1.1], [1.1, 1.1], [1.6, 1.9], [3.0, 2.0]], t), c: track([[0, [620, 900]], [1.1, [620, 900]], [1.6, [830, 830]], [3.0, [830, 830]]], t) };
      break;
    }
    case 9: { // Zoe, peace sign: "What would YOU draw?" — the dog barks, the ball bounces into the camera
      ch.paws = 1; ch.cover = 0.82;
      ch.Z = { x: 360, y: 1520, pose: gest(poseLag([[0, 'stand'], [0.2, 'wave']], t), talkOf('Z', T) * 0.4, T, 'la'), fx: faceAt([[0, 'grin'], [1.2, 'laugh']], t), wink: t > 1.1 && t < 1.7 ? 1 : 0, look: [0, 0.1], face: 1, hands: { r: 'peace' } };
      ch.M = { x: 760, y: 1580, pose: poseLag([[0, 'cheer']], t), fx: R.FACES.laugh, look: [-0.4, 0], face: -1 };
      ch.G = { x: 880, pose: poseLag([[0, 'fistbump']], t), fx: R.FACES.grin, look: [-0.5, 0.4], face: -1, hands: { r: 'thumb' } };
      ch.dog = { x: 560, y: 1720, up: 1, p: 1, ph: 0, wag: Math.sin(T * 22), flip: 1, mouth: t > 1.4 && t < 1.9 ? 1 : 0, paint: 1, sit: 1 };
      const u = prog(t, 1.7, 2.6);
      if (u > 0) ch.ballFront = { x: lerp(1100, 620, u), y: lerp(1500, 1200, u) - Math.sin(u * Math.PI) * 300, s: lerp(1.2, 4.5, u * u), spin: u * 400 };
      cam = { z: track([[0, 1.15], [1.6, 1.25], [2.6, 1.3]], t), c: track([[0, [560, 1350]], [2.6, [520, 1360]]], t) };
      break;
    }
  }
  return { cam, ch, plate };
}

function frame(T) {
  let i = SH.length - 1; for (let k = 0; k < SH.length; k++) if (T < SH[k].start + SH[k].dur) { i = k; break; }
  const t = T - SH[i].start; const s = shot(i, t, T); const ch = s.ch; PL = s.plate;
  const LIFT = 170;
  const fit = cm => { const o = { ...cm, c: [cm.c[0], GY(cm.c[1]) - LIFT - (s.plate ? 0 : 150)] }; if (!s.plate) { const hw = 540 / o.z, hh = 960 / o.z;
    o.c = [Math.min(1150 - hw, Math.max(-70 + hw, o.c[0])), Math.min(2044 - hh, Math.max(-124 + hh, o.c[1]))]; } return o; };
  s.cam = fit(s.cam); const c = { ...s.cam };
  c.c = [c.c[0] + Math.sin(T * 0.7) * 3, c.c[1] + Math.sin(T * 0.9) * 2.5];
  const n = fit(shot(i, Math.min(t + 1 / 30, SH[i].dur - 0.001), T + 1 / 30).cam);
  const vx = (n.c[0] - s.cam.c[0]) * c.z, vy = (n.c[1] - s.cam.c[1]) * c.z, vz = (n.z - s.cam.z) * 260;
  const mb = Math.min(9, Math.hypot(vx, vy, vz) * 0.3);
  const mbF = mb > 2 ? `<filter id="mb" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="${Math.abs(vx) > Math.abs(vy) ? mb : mb * 0.15} ${Math.abs(vy) >= Math.abs(vx) ? mb : mb * 0.15}"/></filter>` : '';
  let plateSvg = '';
  if (s.plate) { const k = 1.2, w = 941 * 1.1477 * k, h = 1672 * 1.1477 * k; plateSvg = `<image href="${CLOSE}" x="${540 - w / 2 - (c.c[0] - 540) * 0.2}" y="${960 - h / 2 + 60}" width="${w}" height="${h}" preserveAspectRatio="none" filter="url(#dof)"/>`; }
  const bg = s.plate ? '' : `<image href="${WIDE}" x="-70" y="-124" width="1220" height="2168" preserveAspectRatio="none"/>`;
  let w = '';
  if (!s.plate) {
    w += paintPatch(ch.cover) + paws(ch.paws || 0);
    if (ch.tray) w += tray(TRAY, ch.splash || 0);
  }
  // drawings on the ground (behind the people)
  const drawBall = b => stand(b.x, b.y, b.up, b.s * (1 + (b.sq || 0) * 0.3), ball(b.p, b.spin), 1, b.sq ? ` scale(1,${1 - b.sq})` : '');
  if (ch.ball && !s.plate) w += shadowAt(ch.ball.x - 10, 1700, 64 * ch.ball.s, 0.18) + drawBall(ch.ball);
  if (ch.kite && !s.plate && ch.kite.up < 1) w += stand(ch.kite.x, ch.kite.y, ch.kite.up, ch.kite.s, kite(ch.kite.p, Math.sin(T * 6)));
  if (ch.boneG) w += stand(ch.boneG.x, ch.boneG.y, ch.boneG.up, 1.0, `<g transform="translate(0,-40)">${bone(ch.boneG.p)}</g>`);
  const order = ['G', 'Z', 'M'];
  const drawn = {};
  for (const who of order) { const a = ch[who]; if (!a || s.plate && who !== (i === 1 ? 'Z' : 'G')) continue; const x = a.x ?? HOME[who].x, y = a.y ?? HOME[who].y, sc = a.s ?? HOME[who].s; w += shadowAt(x, y, 80 * sc); }
  // the dog: drawn behind the kids, in front of the painter
  let dogSvg = '';
  if (ch.dog && !s.plate) { const d = ch.dog, sc = d.s ?? 1; const sit = d.sit ? ` translate(0,10) rotate(-8)` : '';
    dogSvg = (d.y > 1100 ? shadowAt(d.x - 10, d.y, 100 * sc, 0.16) : '') + stand(d.x, d.y, d.up, sc, `<g transform="${d.sniff ? 'rotate(10)' : ''}">${dog(d.p, d.sit ? 0 : d.ph, d.wag, d.paint || 0, d.mouth)}${d.bone ? `<g transform="translate(118,-120) scale(.55)">${bone(1)}</g>` : ''}</g>`, d.flip, sit);
    if (d.bark !== undefined) { const b = prog(t, d.bark, d.bark + 0.5); if (b > 0 && b < 1) dogSvg += `<text x="${d.x + 90 * d.flip}" y="${GY(d.y) - 330 - b * 40}" font-family="Luckiest Guy" font-size="${60 + 30 * b}" fill="#fff" stroke="${K}" stroke-width="8" paint-order="stroke" text-anchor="middle" opacity="${1 - b * b}">WOOF!</text>`; }
  }
  for (const who of order) {
    const a = ch[who]; if (!a) continue;
    if (s.plate && who !== (i === 1 ? 'Z' : 'G')) continue;
    if (who === 'Z' && !s.plate) w += dogSvg;
    drawn[who] = actor(who, { ...a, face: a.face ?? HOME[who].face }, T);
    let svg = drawn[who].svg;
    if (who === 'G' && ch.roller && drawn.G) svg += `<g transform="translate(${drawn.G.rhand[0]},${drawn.G.rhand[1]}) scale(${(a.s ?? HOME.G.s)})">${O.JOBS.painter.prop([0, 0], -1, T, ch.roller.rot)}</g>`;
    if (ch.chalk && ch.chalk[who]) svg += chalkStick(drawn[who].rhand, ch.chalk[who]);
    if (who === 'M' && ch.boneHeld) svg += `<g transform="translate(${drawn.M.rhand[0]},${drawn.M.rhand[1] - 10}) rotate(-20) scale(.8)">${bone(1)}</g>`;
    w += svg;
  }
  if (!ch.Z && !s.plate) w += dogSvg;
  // flying kite and its string to Zoe's hand
  if (ch.kite && !s.plate && ch.kite.up >= 1) { const k = ch.kite;
    if (ch.string && drawn.Z) w += `<path d="M${drawn.Z.rhand[0]} ${drawn.Z.rhand[1]} Q${(drawn.Z.rhand[0] + k.x) / 2 + 60} ${(drawn.Z.rhand[1] + k.y) / 2 + 80} ${k.x} ${k.y}" stroke="#fff" stroke-width="4" fill="none" opacity=".9"/>`;
    w += `<g transform="translate(${k.x},${k.y}) rotate(${k.rot}) scale(${k.s})"><g transform="translate(0,80)">${kite(1, Math.sin(T * 6))}</g></g>`; }
  if (ch.boneFly) { const b = ch.boneFly; if (!b.done) w += `<g transform="translate(${b.pt[0]},${GY(b.pt[1]) + b.y2}) rotate(${b.rot}) scale(1.3)">${bone(1)}</g>`; }
  if (ch.kite && ch.kite.up > 0 && ch.kite.up < 1) w += dust(ch.kite.x, ch.kite.y, prog(t, 1.35, 1.9));
  if (ch.ball && ch.ball.up > 0 && ch.ball.up < 1.2) w += dust(ch.ball.x, ch.ball.y, prog(t, 0.25, 0.9), 8, CH.pink);
  if (ch.dog && ch.dog.up > 0 && ch.dog.up < 1.2 && i === 2) w += dust(ch.dog.x, ch.dog.y, prog(t, 1.6, 2.2));
  if (ch.boneG && ch.boneG.up > 0) w += dust(ch.boneG.x, ch.boneG.y, prog(t, 0.75, 1.2), 6);
  if (ch.thumbStar && drawn.G && t > ch.thumbStar) { const h = drawn.G.rhand; w += star(h[0] - 10, h[1] - 70, 2.6 * Math.sin(prog(t, ch.thumbStar, ch.thumbStar + 0.6) * Math.PI), 1, '#ffe36b'); }
  if (ch.Z && ch.Z.wink && drawn.Z) { const h = drawn.Z.head; w += star(h[0] + 130, h[1] - 80, 2.2 * Math.sin(prog(t, 1.1, 1.7) * Math.PI), 1, '#ffe36b'); }
  // things right in front of the camera (screen space after the world)
  let front = '';
  if (ch.ballFront) { const b = ch.ballFront; front = `<g transform="translate(540,960) scale(${c.z}) translate(${-c.c[0]},${-c.c[1] - LIFT})">${stand(b.x, b.y, 1, b.s, ball(1, b.spin))}</g>`; }
  const sh = c.sh ? `translate(${Math.sin(T * 71) * c.sh},${Math.cos(T * 53) * c.sh})` : '';
  const defs = `<defs><filter id="dof"><feGaussianBlur stdDeviation="2.5"/></filter>${mbF}
    <filter id="chk" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="1" seed="4"/><feDisplacementMap in="SourceGraphic" scale="4"/></filter>
    <radialGradient id="vig" cx="50%" cy="48%" r="75%"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#2b1d10" stop-opacity=".32"/></radialGradient></defs>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${defs}<rect width="1080" height="1920" fill="#c9d6e3"/>
    <g ${mbF ? 'filter="url(#mb)"' : ''}>${plateSvg}<g transform="${sh} translate(540,960) scale(${c.z}) translate(${-c.c[0]},${-c.c[1]})">${bg}<g transform="translate(0,${-LIFT})">${w}</g></g>${front}</g>
    <rect width="1080" height="1920" fill="#ffcf73" opacity=".07"/><rect width="1080" height="1920" fill="url(#vig)"/>
    ${hook(T)}${caption(T)}${transition(T)}</svg>`;
}
function transition(T) { for (let k = 1; k < SH.length; k++) { const d = T - SH[k].start; if (d >= 0 && d < 0.07) return `<rect width="1080" height="1920" fill="#000" opacity="${0.25 * (1 - d / 0.07)}"/>`; } return ''; }
function hook(T) {
  if (T > SH[0].start + 3.1) return '';
  const words = LINES[0][1].split(' '), v = VO[0], st = SH[0].vo; let o = '';
  const rows = [words.slice(0, 4), words.slice(4)];
  let idx = 0;
  rows.forEach((row, r) => { let spans = ''; row.forEach(wd => { const at = st + idx / words.length * v; const a = clamp((T - at) / 0.12);
      spans += `<tspan opacity="${a}" fill="${/chalk|life/i.test(wd) ? '#ff8fbf' : '#fff'}">${wd} </tspan>`; idx++; });
    o += `<text x="540" y="${300 + r * 112}" font-family="Luckiest Guy" font-size="${r ? 96 : 84}" text-anchor="middle" stroke="#2b1d3a" stroke-width="16" paint-order="stroke" stroke-linejoin="round">${spans}</text>`; });
  const fade = 1 - clamp((T - SH[0].start - 2.7) / 0.4);
  return `<g opacity="${fade}">${o}</g>`;
}
const COL = { G: '#8fd4ff', M: '#ffb04a', Z: '#c9b3ff', N: '#ff8fbf' };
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
