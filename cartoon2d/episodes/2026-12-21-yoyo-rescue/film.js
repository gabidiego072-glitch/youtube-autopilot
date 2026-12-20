// "What if your yo-yo could reach ANYWHERE?" A park by the little fire station, a tall tree in the middle.
// Max's yo-yo zooms far away and back; up into the tree it fetches an apple; Zoe's goes up into the sky and comes back
// with a red balloon. The firefighter runs in with a step-ladder: a kitten is stuck high up. But then... the ladder is
// way too short (he stretches on tiptoe). "Leave it to me!" Max's yo-yo zips up, the kitten hugs it and rides it down,
// "slowly... slowly... got her!" into Zoe's arms. Sparkle eyes: "Wow! Can I try?" But the yo-yo takes HIM up instead:
// it wraps round the branch and reels him up, his helmet drops onto Max. Zoe: "Now who rescues HIM?"
const fs = require('fs');
const R = require('../../lib/rig2.js');
const O = require('../../lib/outfits.js');
const K = R.K, FF = O.JOBS.firefighter;
const LINES = JSON.parse(fs.readFileSync('lines.json', 'utf8'));
const AMP = JSON.parse(fs.readFileSync('amp.json', 'utf8'));
const VO = AMP.map(a => a.length / 30);
const DUR = [3.0, 2.6, 2.8, 3.4, 3.0, 2.4, 3.2, 2.4, 3.4, 3.6];
const OFF = [0.15, 1.3, 0.15, 0.9, 0.3, 0.15, 0.3, 0.3, 0.9, 0.35];
const SH = []; { let a = 0; DUR.forEach((d, i) => { SH.push({ start: a, vo: a + OFF[i], dur: d }); a += d; }); }
const TOTAL = SH[SH.length - 1].start + SH[SH.length - 1].dur;
const img = f => 'data:image/jpeg;base64,' + fs.readFileSync(f).toString('base64');
const WIDE = img('../../backgrounds/firehouse_tree_wide.jpg'), CLOSE = img('../../backgrounds/firehouse_tree_close.jpg');
// key moments (time inside the shot), shared with audio.py
const APPLE = [0.3, 0.75, 1.25];   // S1: throw, the yo-yo reaches the apple, back in Max's hand
const BAL = [0.35, 0.8, 1.45];     // S2: throw, gone into the sky, back with the balloon
const LAD = 1.1;                   // S3: the ladder goes up against the tree
const UP5 = [0.95, 1.4];           // S5: throw, the yo-yo reaches the kitten (she hugs it at +0.15)
const CATCH = 2.15;                // S6: the kitten lands in Zoe's arms
const PASS = 1.2;                  // S7: the yo-yo changes hands
const YANK = [0.3, 0.75, 1.05, 1.85]; // S8: throw, it wraps the branch, the yank, he reaches the branch

// ---------- maths (as in the reference episodes)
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
const POS = { ...R.POSES,
  hips: { torso: 0, head: 4, la: [-30, -110], ra: [30, 110], ll: [-6, 3], rl: [6, -3], crouch: 0 },
  tiptoe: { torso: -6, head: -16, la: [-160, -10], ra: [165, 10], ll: [-3, 8], rl: [3, 8], crouch: 0 },
  dangle: { torso: 0, head: -6, la: [-150, -10], ra: [160, 10], ll: [-14, 30], rl: [16, 34], crouch: 0 },
  hugcat: { torso: 2, head: 10, la: [-40, -115], ra: [40, 115], ll: [-4, 2], rl: [4, -2], crouch: 0 },
  climb: { torso: 4, head: -10, la: [-120, -30], ra: [150, 20], ll: [-10, 40], rl: [20, 4], crouch: 6 },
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
function jog(T, sp = 9) { const c = Math.sin(T * sp);
  return { pose: { ...POS.run, ll: [-34 * c, 30 + 14 * Math.max(0, c)], rl: [34 * c, 30 + 14 * Math.max(0, -c)] }, dy: -Math.abs(Math.cos(T * sp)) * 20 }; }

// ---------- cast and places
const STY = { Z: { shirt: '#7c5cff', hair: 'pony' }, M: { shirt: '#ff8a1f' }, F: FF.style };
const SEED = { F: 0.4, M: 1.3, Z: 2.1 };
const GROUND = 1700;
const HOME = { M: { x: 170, y: GROUND, s: 0.78, face: 1 }, Z: { x: 420, y: GROUND - 10, s: 0.78, face: 1 }, F: { x: 820, y: GROUND + 10, s: 0.88, face: -1 } };
const MX = 400, ZX = 150, FX = 640; // the line-up after the rescue (S7-S9)
const BRANCH = [[700, 640], [1010, 560]];          // the branch the kitten is stuck on (drawn over the painting)
const CAT = [905, 588];                            // where she sits on it (her feet)
const LADDER = { foot: [860, GROUND + 6], top: [776, 1300] }; // a step-ladder: way too short
const WRAP = [800, 612];                           // where the yo-yo wraps round the branch in S8
function actor(who, st, T) {
  const talk = st.talk ?? talkOf(who, T); const s0 = sacc(T, SEED[who] * 3);
  const look = st.look ? [st.look[0] + s0[0], st.look[1] + s0[1]] : undefined;
  return R.draw({ t: T, blink: blinkAt(T, SEED[who]), style: st.style || STY[who], talk, vis: 0.5 + 0.5 * Math.sin(T * 21 + SEED[who] * 5),
    browUp: Math.max(0, talk - 0.65) * 30, shadow: 0, ...HOME[who], ...st, look, pose: idle(st.pose, T, SEED[who]) });
}
const shadowAt = (x, y, rx, o = 0.22) => `<ellipse cx="${x + 10}" cy="${y + 4}" rx="${rx}" ry="${rx * 0.17}" fill="#2d4a2a" opacity="${o}"/>`;

// ---------- props
const yoyo = (x, y, s = 1, spin = 0, col = '#ff3b4f') => `<g transform="translate(${x},${y}) scale(${s})"><circle r="30" fill="${col}" stroke="${K}" stroke-width="7"/>
  <g transform="rotate(${spin})"><path d="M-21 0 H21 M0 -21 V21" stroke="#fff" stroke-width="5" opacity=".7"/></g><circle r="9" fill="#ffd23b" stroke="${K}" stroke-width="4"/>
  <path d="M-18 -16 q8 -8 18 -9" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" opacity=".8"/></g>`;
const string = (a, b, sag = 0) => { const m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + sag];
  return `<path d="M${a[0]} ${a[1]} Q${m[0]} ${m[1]} ${b[0]} ${b[1]}" stroke="#fff" stroke-width="6" fill="none"/><path d="M${a[0]} ${a[1]} Q${m[0]} ${m[1]} ${b[0]} ${b[1]}" stroke="${K}" stroke-width="2" fill="none" opacity=".5"/>`; };
const apple = (x, y, s = 1) => `<g transform="translate(${x},${y}) scale(${s})"><path d="M0 -20 C-30 -34 -40 6 -20 24 C-10 32 10 32 20 24 C40 6 30 -34 0 -20Z" fill="#e8393b" stroke="${K}" stroke-width="6"/>
  <path d="M0 -20 q2 -14 8 -20" stroke="#6b3e1f" stroke-width="5" fill="none"/><path d="M4 -30 q16 -12 24 0 q-14 8 -24 0z" fill="#5cd16a" stroke="${K}" stroke-width="4"/><ellipse cx="-14" cy="-6" rx="6" ry="9" fill="#fff" opacity=".5"/></g>`;
const balloon = (x, y, s = 1, sw = 0) => `<g transform="translate(${x},${y}) scale(${s}) rotate(${sw})"><path d="M0 0 q-10 40 6 80 q-14 30 0 70" stroke="${K}" stroke-width="3" fill="none"/>
  <ellipse cx="0" cy="-60" rx="52" ry="62" fill="#ff3b4f" stroke="${K}" stroke-width="6"/><path d="M-6 0 l6 -8 l6 8z" fill="#ff3b4f" stroke="${K}" stroke-width="4"/><ellipse cx="-20" cy="-82" rx="11" ry="18" fill="#fff" opacity=".55"/></g>`;
const branch = () => `<path d="M${BRANCH[0][0] - 30} ${BRANCH[0][1] + 40} Q${(BRANCH[0][0] + BRANCH[1][0]) / 2} ${BRANCH[0][1] - 40} ${BRANCH[1][0]} ${BRANCH[1][1]} L${BRANCH[1][0] + 4} ${BRANCH[1][1] + 22} Q${(BRANCH[0][0] + BRANCH[1][0]) / 2} ${BRANCH[0][1] - 12} ${BRANCH[0][0] - 20} ${BRANCH[0][1] + 76}Z" fill="#8a5a33" stroke="${K}" stroke-width="7" stroke-linejoin="round"/>
  <path d="M940 574 q20 -40 60 -44 q-10 30 -60 44z M860 600 q-6 -40 20 -60 q10 30 -20 60z" fill="#6fb24a" stroke="${K}" stroke-width="5"/>`;
// a step-ladder leaning on the trunk (foot, top)
function ladder(foot, top, op = 1) {
  const dx = top[0] - foot[0], dy = top[1] - foot[1], len = Math.hypot(dx, dy), nx = -dy / len * 34, ny = dx / len * 34; let o = '';
  for (const sd of [-1, 1]) o += `<path d="M${foot[0] + nx * sd} ${foot[1] + ny * sd} L${top[0] + nx * sd} ${top[1] + ny * sd}" stroke="${K}" stroke-width="16" stroke-linecap="round"/><path d="M${foot[0] + nx * sd} ${foot[1] + ny * sd} L${top[0] + nx * sd} ${top[1] + ny * sd}" stroke="#c7cfd6" stroke-width="8" stroke-linecap="round"/>`;
  for (let k = 1; k < 5; k++) { const p = L2(foot, top, k / 5); o += `<path d="M${p[0] - nx} ${p[1] - ny} L${p[0] + nx} ${p[1] + ny}" stroke="${K}" stroke-width="12" stroke-linecap="round"/><path d="M${p[0] - nx} ${p[1] - ny} L${p[0] + nx} ${p[1] + ny}" stroke="#e2392c" stroke-width="5" stroke-linecap="round"/>`; }
  return `<g opacity="${op}">${o}</g>`;
}
// the kitten: an orange tabby. pose: sit | cling (on the branch, worried) | hug (curled round the yo-yo) | proud
function kitten(x, y, s, pose, T, f = 1) {
  const tail = Math.sin(T * 4) * 18, cling = pose === 'cling', hug = pose === 'hug';
  const meow = pose === 'cling' && Math.sin(T * 3.1) > 0.75;
  let g = '';
  g += `<path d="M30 -30 Q${70 + tail} -60 ${60 + tail} -110" stroke="${K}" stroke-width="20" fill="none" stroke-linecap="round"/><path d="M30 -30 Q${70 + tail} -60 ${60 + tail} -110" stroke="#ff9f43" stroke-width="11" fill="none" stroke-linecap="round"/>`;
  g += hug ? `<ellipse cx="0" cy="-34" rx="44" ry="40" fill="#ff9f43" stroke="${K}" stroke-width="7"/>` : `<ellipse cx="0" cy="-40" rx="40" ry="${cling ? 34 : 44}" fill="#ff9f43" stroke="${K}" stroke-width="7"/>`;
  g += `<path d="M-20 -70 q6 12 0 24 M0 -76 q6 12 0 24 M20 -70 q6 12 0 24" stroke="#d9772b" stroke-width="5" fill="none"/>`;
  if (!hug) g += `<ellipse cx="-18" cy="-2" rx="14" ry="9" fill="#ffe0c2" stroke="${K}" stroke-width="5"/><ellipse cx="18" cy="-2" rx="14" ry="9" fill="#ffe0c2" stroke="${K}" stroke-width="5"/>`;
  const hy = hug ? -92 : -100;
  g += `<path d="M-40 ${hy - 10} L-34 ${hy - 56} L-8 ${hy - 30}Z M40 ${hy - 10} L34 ${hy - 56} L8 ${hy - 30}Z" fill="#ff9f43" stroke="${K}" stroke-width="6" stroke-linejoin="round"/><path d="M-32 ${hy - 20} L-30 ${hy - 42} L-18 ${hy - 28}Z M32 ${hy - 20} L30 ${hy - 42} L18 ${hy - 28}Z" fill="#ffb3c0"/>`;
  g += `<circle cx="0" cy="${hy}" r="44" fill="#ff9f43" stroke="${K}" stroke-width="7"/><path d="M-10 ${hy - 40} l4 14 M10 ${hy - 40} l-4 14" stroke="#d9772b" stroke-width="5"/>`;
  const big = pose === 'proud' ? 1.15 : 1;
  for (const sd of [-1, 1]) g += cling ? `<ellipse cx="${sd * 16}" cy="${hy - 4}" rx="10" ry="15" fill="#fff" stroke="${K}" stroke-width="4"/><circle cx="${sd * 16}" cy="${hy - 2}" r="7" fill="${K}"/><circle cx="${sd * 16 + 3}" cy="${hy - 6}" r="2.5" fill="#fff"/>`
    : `<ellipse cx="${sd * 16}" cy="${hy - 4}" rx="${9 * big}" ry="${12 * big}" fill="${K}"/><circle cx="${sd * 16 + 3}" cy="${hy - 9}" r="3.5" fill="#fff"/>`;
  g += `<path d="M-5 ${hy + 10} h10 l-5 6z" fill="#ff7f8f"/>`;
  g += meow ? `<ellipse cx="0" cy="${hy + 24}" rx="9" ry="10" fill="#6e1a1f" stroke="${K}" stroke-width="4"/>` : `<path d="M-12 ${hy + 18} q6 8 12 0 q6 8 12 0" stroke="${K}" stroke-width="4" fill="none"/>`;
  g += `<path d="M-46 ${hy + 8} h-30 M-46 ${hy + 16} l-28 8 M46 ${hy + 8} h30 M46 ${hy + 16} l28 8" stroke="${K}" stroke-width="3"/>`;
  if (hug) g += `<ellipse cx="-30" cy="-50" rx="16" ry="11" fill="#ffe0c2" stroke="${K}" stroke-width="5"/><ellipse cx="30" cy="-50" rx="16" ry="11" fill="#ffe0c2" stroke="${K}" stroke-width="5"/>`;
  if (cling) g += `<ellipse cx="-26" cy="0" rx="13" ry="8" fill="#ffe0c2" stroke="${K}" stroke-width="5"/><ellipse cx="26" cy="0" rx="13" ry="8" fill="#ffe0c2" stroke="${K}" stroke-width="5"/>`;
  return `<g transform="translate(${x},${y}) scale(${s * f},${s})">${g}</g>`;
}
const star = (x, y, s, o = 1, c = '#fffbe0') => `<path transform="translate(${x},${y}) scale(${s})" d="M0 -12 L3 -3 L12 0 L3 3 L0 12 L-3 3 L-12 0 L-3 -3Z" fill="${c}" opacity="${o}" stroke="${K}" stroke-width="${o > 0.3 ? 1.5 : 0}"/>`;
function dust(x, y, u, w = 1) { if (u <= 0 || u >= 1) return ''; let o = '';
  for (let k = 0; k < 9; k++) { const d = (k - 4) / 4, r = (24 + 16 * hash(k)) * (0.5 + u) * w;
    o += `<circle cx="${x + d * 150 * eout(u) * w}" cy="${y - 10 - Math.abs(d) * 10 - 30 * u}" r="${r}" fill="#efe9d8" stroke="${K}" stroke-width="4" opacity="${(1 - u) * 0.9}"/>`; }
  return o; }
function leaves(src, u, n = 14) { if (u <= 0 || u >= 1) return ''; let o = '';
  for (let k = 0; k < n; k++) { const a = (hash(k * 5) - 0.5) * 3, sp = 120 + 200 * hash(k * 9);
    const x = src[0] + Math.sin(a) * sp * eout(u) + Math.sin(u * 9 + k) * 26, y = src[1] - 40 * eout(u) + 520 * u * u;
    o += `<path transform="translate(${x},${y}) rotate(${u * 500 + k * 40})" d="M0 -12 q12 12 0 24 q-12 -12 0 -24z" fill="${k % 3 ? '#6fb24a' : '#9fcf5a'}" stroke="${K}" stroke-width="3" opacity="${1 - u * u}"/>`; }
  return o; }
const speed = (x, y, dir, o) => o <= 0 ? '' : [0, 1, 2].map(k => `<path d="M${x - 40 + k * 40} ${y + dir * (60 + k * 30)} v${dir * (90 + 40 * hash(k))}" stroke="#fff" stroke-width="9" stroke-linecap="round" opacity="${o * 0.85}"/>`).join('');
const hearts = (x, y, u) => u <= 0 || u >= 1 ? '' : [0, 1, 2].map(k => `<path transform="translate(${x - 50 + k * 50},${y - 80 * eout(u) - k * 20}) scale(${1.4 * back(clamp(u * 3)) * (1 - ein(u))})" d="M0 10 C-22 -4 -12 -22 0 -10 C12 -22 22 -4 0 10Z" fill="#ff6fa8" stroke="${K}" stroke-width="3"/>`).join('');

// ---------- shots: each returns a camera and what to draw
const P = n => POS[n];
function shot(i, t, T) {
  const ch = { fx: [], yo: [], items: [] }; let cam;
  ch.M = { pose: P('stand'), fx: R.FACES.happy, look: [0.6, -0.2] };
  ch.Z = { pose: P('stand'), fx: R.FACES.happy, look: [0.6, -0.2] };
  ch.F = null; ch.cat = { x: CAT[0], y: CAT[1], pose: 'cling' }; ch.lad = null;
  switch (i) {
    case 0: { // hook: Max's yo-yo is already shooting off far across the park... and zooms back into his hand
      const out = prog(t, -0.2, 1.1), ret = prog(t, 1.1, 1.9);
      ch.M = { pose: poseLag([[0, 'throw'], [1.9, 'stand'], [2.1, 'cheer']], t), fx: faceAt([[0, 'grin'], [0.9, 'shock'], [2.0, 'laugh']], t), look: [0.8, -0.4], hands: { r: 'open' }, sparkle: t > 2.0 ? 1 : 0 };
      ch.Z = { pose: poseLag([[0, 'shock'], [2.0, 'cheer']], t), fx: faceAt([[0, 'shock'], [2.0, 'laugh']], t), look: [0.9, -0.5] };
      const far = [1030, 760], u = out < 1 ? eout(out) : 1 - ease(ret);
      ch.yo.push({ from: 'M', to: L2([HOME.M.x + 120, HOME.M.y - 330], far, u), s: lerp(0.9, 0.45, u), spin: T * 900 });
      if (out > 0.2 && out < 1) ch.fx.push(star(far[0] - 10, far[1] - 30, 1.6 * Math.sin(Math.PI * out)));
      cam = { z: track([[0, 1.0], [3.0, 1.06]], t), c: track([[0, [560, 1080]], [3.0, [520, 1160]]], t) };
      break;
    }
    case 1: { // up into the tree: it comes back with an apple, Max catches it. "Whoa! It grabs stuff!"
      const [th, top, back2] = APPLE, up = prog(t, th, top), dn = prog(t, top, back2);
      const hand = [HOME.M.x + 60, HOME.M.y - 490], treeP = [560, 760];
      ch.M = { pose: gest(poseLag([[0, 'windup'], [th, 'throw_up'], [back2, 'offer'], [back2 + 0.4, 'cheer']], t), talkOf('M', T), T, 'la'), fx: faceAt([[0, 'grin'], [top, 'curious'], [back2, 'shock'], [back2 + 0.3, 'laugh']], t),
        look: t < back2 ? [0.5, -1] : [0.6, -0.1], sparkle: t > back2 + 0.3 ? 1 : 0, hands: { r: t > back2 - 0.05 && t < back2 + 0.4 ? 'open' : 'mitt' } };
      if (t > th) { const p = dn > 0 ? L2(treeP, hand, ease(dn)) : L2(hand, treeP, eout(up)); ch.yo.push({ from: 'M', to: p, s: 0.9, spin: T * 900 }); if (dn > 0 && dn < 1) ch.items.push(apple(p[0] + 20, p[1] + 30)); }
      if (up > 0.9 && dn < 0.5) ch.fx.push(leaves(treeP, prog(t, top - 0.05, top + 0.9)));
      ch.appleM = t >= back2;
      ch.Z = { pose: poseLag([[0, 'stand'], [top, 'look_up'], [back2 + 0.1, 'shock']], t), fx: faceAt([[0, 'curious'], [back2 + 0.1, 'shock']], t), look: t < back2 ? [0.4, -1] : [-0.8, 0] };
      cam = { z: track([[0, 1.02], [top, 0.98], [back2, 1.14], [2.6, 1.2]], t, eout), c: track([[0, [480, 1150]], [top, [520, 980]], [back2, [360, 1240]], [2.6, [350, 1250]]], t) };
      break;
    }
    case 2: { // "My turn! Ooh, a balloon!" Zoe throws straight up into the sky... back comes a red balloon
      const [th, gone, back2] = BAL, up = prog(t, th, gone), dn = prog(t, gone + 0.15, back2);
      const hand = [HOME.Z.x + 40, HOME.Z.y - 510], sky = [HOME.Z.x + 140, -200];
      ch.Z = { pose: gest(poseLag([[0, 'windup'], [th, 'throw_up'], [back2, 'point_up'], [back2 + 0.5, 'cheer']], t), talkOf('Z', T) * 0.6, T, 'la'), fx: faceAt([[0, 'grin'], [gone, 'curious'], [back2, 'laugh']], t),
        look: [0.2, -1], sparkle: t > back2 ? 1 : 0, hands: { r: 'mitt' } };
      ch.M = { pose: poseLag([[0, 'stand'], [gone, 'look_up']], t), fx: faceAt([[0, 'happy'], [back2, 'shock']], t), look: [0.3, -1], hold: 1 };
      ch.appleM = true;
      if (t > th) { const p = dn > 0 ? L2(sky, hand, eout(dn)) : L2(hand, sky, ein(up)); ch.yo.push({ from: 'Z', to: p, s: 0.9, spin: T * 900 }); if (dn > 0) ch.balloon = { at: [p[0] + 10, p[1] - 10], sw: Math.sin(T * 3) * 8 }; }
      if (t > back2) ch.balloon = { at: [hand[0] + 10 + Math.sin(T * 2) * 8, hand[1] - 20], sw: Math.sin(T * 3) * 8 };
      cam = { z: track([[0, 1.15], [gone, 1.0], [back2, 1.0], [2.8, 1.08]], t), c: track([[0, [400, 1250]], [gone, [480, 900]], [back2, [460, 1000]], [2.8, [420, 1120]]], t) };
      break;
    }
    case 3: { // the firefighter runs in with a step-ladder and props it on the tree: "A kitten is stuck up there!"
      const run = ease(prog(t, 0, LAD)), j = jog(T), stop = t > LAD;
      const x = lerp(1300, HOME.F.x, run);
      ch.F = { x, y: HOME.F.y + (stop ? 0 : j.dy), pose: stop ? gest(poseLag([[LAD, 'stand'], [LAD + 0.3, 'point_up']], t), talkOf('F', T) * 0.6, T, 'la') : j.pose,
        fx: faceAt([[0, 'stern'], [LAD + 0.3, 'worry']], t), look: [-0.3, -1], hands: { r: 'point' } };
      ch.lad = stop ? { foot: LADDER.foot, top: L2([LADDER.foot[0] + 200, LADDER.foot[1] - 300], LADDER.top, back(prog(t, LAD, LAD + 0.35))) } : { foot: [x - 140, HOME.F.y - 330], top: [x + 220, HOME.F.y - 360] };
      ch.M = { pose: poseLag([[0, 'stand'], [LAD + 0.5, 'look_up']], t), fx: faceAt([[0, 'happy'], [LAD + 0.5, 'worry']], t), look: [0.8, -0.8], hold: 1 }; ch.appleM = true;
      ch.Z = { pose: poseLag([[0, 'stand'], [LAD + 0.5, 'look_up']], t), fx: faceAt([[0, 'happy'], [LAD + 0.5, 'worry']], t), look: [0.8, -0.8] };
      ch.balloon = { at: [HOME.Z.x + 50 + Math.sin(T * 2) * 8, HOME.Z.y - 530], sw: Math.sin(T * 3) * 8 };
      cam = { z: track([[0, 1.0], [LAD, 1.0], [LAD + 0.7, 1.0], [3.4, 1.04]], t), c: track([[0, [600, 1250]], [LAD, [640, 1250]], [LAD + 0.7, [700, 820]], [3.4, [720, 800]]], t) };
      break;
    }
    case 4: { // "But then... the ladder was way too short." up the ladder, tiptoe, stretching... the kitten is way above
      const climb = ease(prog(t, 0.1, 1.0));
      const feet = L2([LADDER.foot[0] - 50, HOME.F.y], [LADDER.top[0] + 34, LADDER.top[1] + 14], climb);
      ch.lad = LADDER;
      ch.F = { x: feet[0], y: feet[1] - (t > 1.3 ? 18 * Math.abs(Math.sin(t * 7)) : 0), pose: poseLag([[0, 'climb'], [1.1, 'tiptoe']], t), fx: faceAt([[0, 'stern'], [1.2, 'panic']], t), look: [-0.3, -1], hands: { l: 'open', r: 'open' }, sweat: t > 1.4 ? 1 : 0 };
      ch.M = { pose: P('look_up'), fx: R.FACES.worry, look: [0.6, -1], hold: 1 }; ch.appleM = true;
      ch.Z = { pose: P('look_up'), fx: R.FACES.worry, look: [0.6, -1] };
      ch.balloon = { at: [HOME.Z.x + 50 + Math.sin(T * 2) * 8, HOME.Z.y - 530], sw: Math.sin(T * 3) * 8 };
      // the gap, measured: a dotted line between his fingertips and the kitten
      ch.gap = t > 1.5;
      cam = { z: track([[0, 1.0], [3.0, 1.12]], t), c: track([[0, [700, 1350]], [1.2, [790, 900]], [3.0, [810, 860]]], t) };
      break;
    }
    case 5: { // "Leave it to me!" Max throws; the yo-yo zips up to the kitten; she hugs it
      const [th, top] = UP5, up = prog(t, th, top);
      ch.F = { x: HOME.F.x + 40, pose: P('look_up'), fx: R.FACES.curious, look: [-0.5, -1] }; ch.lad = LADDER;
      ch.M = { pose: gest(poseLag([[0, 'cool'], [0.6, 'windup'], [th, 'throw_up']], t), talkOf('M', T), T, 'la'), fx: faceAt([[0, 'grin'], [th, 'stern'], [top + 0.2, 'grin']], t), look: [0.7, -1], hands: { r: 'mitt' } };
      ch.Z = { pose: poseLag([[0, 'stand'], [th, 'look_up']], t), fx: faceAt([[0, 'curious'], [top + 0.2, 'shock']], t), look: [0.7, -1] };
      ch.balloon = { at: [HOME.Z.x + 50 + Math.sin(T * 2) * 8, HOME.Z.y - 530], sw: Math.sin(T * 3) * 8 };
      if (t > th) { const p = L2([HOME.M.x + 60, HOME.M.y - 490], [CAT[0] - 70, CAT[1] - 40], eout(up)); ch.yo.push({ from: 'M', to: p, s: 0.9, spin: T * 900 }); if (up < 1) ch.fx.push(speed(p[0], p[1], 1, Math.sin(Math.PI * up))); }
      ch.cat = { x: CAT[0], y: CAT[1], pose: t > top + 0.15 ? 'hug' : 'cling' };
      if (t > top + 0.15) { ch.cat.x = CAT[0] - 40; ch.yoCat = true; }
      cam = { z: track([[0, 1.15], [th, 1.0], [top, 1.0], [2.4, 1.1]], t), c: track([[0, [330, 1250]], [th, [520, 1000]], [top, [760, 720]], [2.4, [800, 700]]], t, eout) };
      break;
    }
    case 6: { // "Slowly... slowly... got her!" the kitten rides the yo-yo down, Zoe catches her
      const d = ease(prog(t, 0.25, CATCH)), zArms = [HOME.Z.x + 20, HOME.Z.y - 260];
      const p = L2([CAT[0] - 70, CAT[1] - 40], [zArms[0] + 30, zArms[1] - 80], d);
      const swing = Math.sin(t * 4) * 30 * (1 - d);
      ch.lad = LADDER;
      ch.F = { x: HOME.F.x + 40, pose: poseLag([[0, 'look_up'], [CATCH, 'cheer']], t), fx: faceAt([[0, 'worry'], [CATCH, 'laugh']], t), look: [-0.6, -0.6], sparkle: t > CATCH + 0.1 ? 1 : 0 };
      ch.M = { pose: poseLag([[0, 'throw_up'], [0.2, 'point_up'], [CATCH, 'cheer']], t), fx: faceAt([[0, 'stern'], [CATCH, 'laugh']], t), look: [0.7, -0.6], hands: { r: 'mitt' } };
      ch.Z = { pose: gest(poseLag([[0, 'explain'], [CATCH - 0.3, 'hugcat']], t), talkOf('Z', T) * 0.5, T, t < CATCH - 0.3 ? 'la' : null), fx: faceAt([[0, 'curious'], [CATCH, 'laugh']], t), look: [0.6, -0.8 * (1 - d)], sparkle: t > CATCH ? 1 : 0 };
      const home = [HOME.M.x + 60, HOME.M.y - 420], r = ease(prog(t, CATCH + 0.1, CATCH + 0.5));
      ch.yo.push({ from: 'M', to: t < CATCH ? [p[0] + swing, p[1] - 10] : L2([zArms[0] + 30, zArms[1] - 90], home, r), s: 0.9, spin: T * 300 });
      if (t < CATCH) { ch.cat = { x: p[0] + swing + 40, y: p[1] + 40, pose: 'hug' }; } else { ch.cat = { x: zArms[0] + 10, y: zArms[1] + 90, pose: 'proud', s: 1.15 }; ch.fx.push(hearts(zArms[0] + 20, zArms[1] - 90, prog(t, CATCH, CATCH + 0.9))); }
      ch.noBalloon = true; ch.balloonFly = prog(t, 0.0, 3.2);
      cam = { z: track([[0, 1.05], [CATCH, 1.0], [3.2, 1.06]], t), c: track([[0, [700, 820]], [CATCH, [520, 1150]], [3.2, [500, 1180]]], t) };
      break;
    }
    case 7: { // sparkle eyes: "Wow! Can I try?" Max hands him the yo-yo
      const pass = ease(prog(t, PASS - 0.3, PASS));
      ch.lad = LADDER;
      ch.F = { x: FX, pose: gest(poseLag([[0, 'cheer'], [0.5, 'offer']], t), talkOf('F', T) * 0.5, T, 'la'), fx: faceAt([[0, 'grin'], [PASS + 0.1, 'laugh']], t), look: [-0.8, 0.1], sparkle: 1.2, hands: { r: 'open' } };
      ch.M = { x: MX, pose: poseLag([[0, 'stand'], [PASS - 0.4, 'offer'], [PASS + 0.3, 'stand']], t), fx: faceAt([[0, 'curious'], [PASS, 'grin']], t), look: [0.8, -0.3], hands: { r: 'open' } };
      ch.Z = { x: ZX, pose: P('hugcat'), fx: R.FACES.happy, look: [0.8, -0.3] };
      ch.cat = { x: ZX + 30, y: HOME.Z.y - 200, pose: 'proud', s: 1.15 };
      ch.yoHeld = t < PASS ? 'M' : 'F'; ch.passU = pass;
      cam = { z: track([[0, 1.06], [2.4, 1.14]], t), c: track([[0, [420, 1200]], [2.4, [430, 1180]]], t) };
      break;
    }
    case 8: { // "But the yo-yo took HIM up instead!" it wraps round the branch and reels him up; his helmet drops
      const [th, wrap, yank, top] = YANK, up = prog(t, th, wrap), lift = eout(prog(t, yank, top));
      const fx0 = FX, x = lerp(fx0, WRAP[0] + 30, lift), y = lerp(HOME.F.y, WRAP[1] + 520, lift);
      ch.lad = LADDER;
      ch.F = { x, y, pose: poseLag([[0, 'windup'], [th, 'throw_up'], [yank, 'dangle']], t), fx: faceAt([[0, 'grin'], [wrap + 0.1, 'curious'], [yank, 'panic']], t), look: [0.2, -1], nocap: t > yank + 0.1, hands: { r: 'mitt' } };
      const hand = [x + 40, y - 530];
      if (t > th) { const p = t < wrap ? L2(hand, WRAP, eout(up)) : WRAP; ch.yo.push({ from: 'F', to: p, s: 0.9, spin: T * 900, wrap: t > wrap }); }
      if (t > yank) ch.fx.push(speed(x, y - 300, 1, 1 - lift));
      if (t > yank && t < yank + 0.8) ch.fx.push(leaves([WRAP[0], WRAP[1] + 40], prog(t, top - 0.1, top + 0.9)));
      ch.hat = t > yank + 0.1 ? { p: arc([x, y - 560], [MX, HOME.M.y - 480], prog(t, yank + 0.1, yank + 1.0), 120), r: prog(t, yank + 0.1, yank + 1.0) * 360, on: t > yank + 1.0 } : null;
      ch.M = { x: MX, pose: poseLag([[0, 'stand'], [yank + 0.1, 'shock']], t), fx: faceAt([[0, 'happy'], [yank + 0.1, 'shock']], t), look: [0.5, -1], hatOn: t > yank + 1.0 };
      ch.Z = { x: ZX, pose: poseLag([[0, 'hugcat'], [yank + 0.1, 'shock']], t), fx: faceAt([[0, 'happy'], [yank + 0.1, 'shock']], t), look: [0.6, -1], hands: { l: 'open', r: 'open' } };
      ch.cat = t < yank + 0.1 ? { x: ZX + 30, y: HOME.Z.y - 200, pose: 'proud', s: 1.15 } : { x: lerp(ZX + 30, ZX + 150, eout(prog(t, yank + 0.1, yank + 0.6))), y: HOME.Z.y - 200 * (1 - eout(prog(t, yank + 0.1, yank + 0.6))) - Math.sin(Math.PI * prog(t, yank + 0.1, yank + 0.6)) * 120, pose: 'sit', s: 1.0 };
      cam = { z: track([[0, 1.05], [yank, 1.0], [top, 0.98], [3.4, 1.02]], t, eout), c: track([[0, [560, 1150]], [yank, [600, 1000]], [top, [680, 860]], [3.4, [640, 900]]], t, eout) };
      break;
    }
    case 9: { // up in the tree, hugging the branch, tears; the kitten licks a paw; Max wears the helmet. Zoe to us
      ch.lad = LADDER;
      ch.F = { x: WRAP[0] + 30, y: WRAP[1] + 520 + Math.sin(T * 3) * 6, pose: P('dangle'), fx: faceAt([[0, 'sheepish'], [1.6, 'worry']], t), look: [-0.4, 0.6], nocap: true, tears: 0.6 + 0.4 * Math.sin(T * 4), hands: { r: 'mitt' } };
      ch.yo.push({ from: 'F', to: WRAP, s: 0.9, spin: 0, wrap: true });
      ch.M = { x: MX, pose: poseLag([[0, 'belly']], t), fx: R.FACES.laugh, look: [0.5, -0.6], hatOn: true };
      ch.Z = { x: ZX, pose: gest(poseLag([[0, 'hips'], [1.1, 'explain']], t), talkOf('Z', T) * 0.5, T, 'la'), fx: faceAt([[0, 'grin'], [1.2, 'laugh']], t), look: t < 1.1 ? [0.6, -0.8] : [0.05, 0.15], hands: { l: t > 1.1 ? 'open' : 'mitt', r: t > 1.1 ? 'open' : 'mitt' } };
      ch.cat = { x: ZX + 150, y: HOME.Z.y, pose: 'sit', s: 1.0 };
      cam = { z: track([[0, 1.0], [3.6, 1.06]], t), c: track([[0, [560, 1080]], [3.6, [520, 1160]]], t) };
      break;
    }
  }
  return { cam, ch };
}

function frame(T) {
  let i = SH.length - 1; for (let k = 0; k < SH.length; k++) if (T < SH[k].start + SH[k].dur) { i = k; break; }
  const t = T - SH[i].start; const s = shot(i, t, T); const ch = s.ch;
  const fit = cm => { const o = { ...cm }; const hw = 540 / o.z, hh = 960 / o.z;
    o.c = [Math.min(1150 - hw, Math.max(-70 + hw, o.c[0])), Math.min(2044 - hh, Math.max(-124 + hh, o.c[1]))]; return o; };
  s.cam = fit(s.cam); const c = { ...s.cam };
  c.c = [c.c[0] + Math.sin(T * 0.7) * 3, c.c[1] + Math.sin(T * 0.9) * 2.5];
  const n = fit(shot(i, Math.min(t + 1 / 30, SH[i].dur - 0.001), T + 1 / 30).cam);
  const vx = (n.c[0] - s.cam.c[0]) * c.z, vy = (n.c[1] - s.cam.c[1]) * c.z, vz = (n.z - s.cam.z) * 260;
  const mb = Math.min(9, Math.hypot(vx, vy, vz) * 0.3);
  const mbF = mb > 2 ? `<filter id="mb" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="${Math.abs(vx) > Math.abs(vy) ? mb : mb * 0.15} ${Math.abs(vy) >= Math.abs(vx) ? mb : mb * 0.15}"/></filter>` : '';
  const closeO = clamp((c.z - 1.12) / 0.15);
  const bg = `<image href="${WIDE}" x="-70" y="-124" width="1220" height="2168" preserveAspectRatio="none"/>${closeO > 0 ? `<image href="${CLOSE}" x="-70" y="-124" width="1220" height="2168" preserveAspectRatio="none" opacity="${closeO * 0.6}"/>` : ''}`;
  let w = branch();
  // the kitten up on the branch (behind the people)
  const cat = ch.cat;
  const catSvg = kitten(cat.x, cat.y, cat.s || 0.9, cat.pose, T, cat.pose === 'sit' ? -1 : 1);
  const catHigh = cat.y < 1000;
  if (catHigh) w += catSvg;
  if (ch.gap) { const a = [LADDER.top[0] + 40, LADDER.top[1] - 500], b = [CAT[0] - 10, CAT[1] + 10];
    w += `<path d="M${a[0]} ${a[1]} L${b[0]} ${b[1]}" stroke="#fff" stroke-width="8" stroke-dasharray="4 22" stroke-linecap="round"/>`; }
  if (ch.lad) w += ladder(ch.lad.foot, ch.lad.top);
  for (const who of ['F', 'Z', 'M']) { const a = ch[who]; if (!a) continue; const x = a.x ?? HOME[who].x, y = Math.max(a.y ?? HOME[who].y, HOME[who].y), sc = a.s ?? HOME[who].s;
    w += shadowAt(x, HOME[who].y, 80 * sc * clamp(1 - (HOME[who].y - (a.y ?? HOME[who].y)) / 900) + 10); void y; }
  if (!catHigh) w += shadowAt(cat.x - 10, HOME.Z.y, 40, 0.2);
  const drawn = {}, pieces = {};
  for (const who of ['F', 'Z', 'M']) {
    const a = ch[who]; if (!a) continue;
    const st = { ...a, face: a.face ?? HOME[who].face };
    if (who === 'M' && a.hatOn) st.style = { ...STY.M, hat: FF.style.hat };
    if (who === 'M' && (a.hold || ch.appleM) && i <= 5) st.ik = { ...(st.ik || {}), l: [(a.x ?? HOME.M.x) - 70, (a.y ?? HOME.M.y) - 225] };
    if (who === 'Z' && ch.balloon) st.ik = { ...(st.ik || {}), r: [HOME.Z.x + 40, HOME.Z.y - 310] };
    if (who === 'F' && i === 9) st.ik = { l: [WRAP[0] - 90, WRAP[1] + 20], r: [WRAP[0] + 110, WRAP[1] - 10] };
    if (who === 'F' && i === 8 && t > YANK[2]) st.ik = { r: [WRAP[0] + 10, WRAP[1] + 40 + 300 * (1 - eout(prog(t, YANK[2], YANK[3])))] };
    if (who === 'F' && i === 4 && t > 1.1) st.ik = { l: [st.x - 40, st.y - 570], r: [st.x + 50, st.y - 590] };
    if (who === 'Z' && (i === 7 || i === 8) && (a.pose === POS.hugcat)) st.ik = { l: [(a.x ?? HOME.Z.x) - 30, HOME.Z.y - 210], r: [(a.x ?? HOME.Z.x) + 70, HOME.Z.y - 210] };
    drawn[who] = actor(who, st, T);
    let svg = drawn[who].svg;
    if (who === 'M' && (a.hold || ch.appleM) && i <= 5) svg += apple(drawn.M.lhand[0] - 4, drawn.M.lhand[1] + 10, 0.9);
    pieces[who] = svg;
  }
  // the balloon on Zoe's string, and away into the sky once she needs both hands (S6)
  let bal = '';
  if (ch.balloon && drawn.Z) { const h = drawn.Z.rhand; bal = `<path d="M${h[0]} ${h[1]} L${ch.balloon.at[0]} ${ch.balloon.at[1]}" stroke="${K}" stroke-width="3"/>` + balloon(ch.balloon.at[0], ch.balloon.at[1], 0.9, ch.balloon.sw); }
  if (ch.balloonFly > 0 && ch.balloonFly < 1) { const u = ch.balloonFly; bal = balloon(HOME.Z.x + 60 + 120 * u + Math.sin(T * 3) * 20, HOME.Z.y - 540 - 1500 * ein(u * 0.9), 0.9, Math.sin(T * 3) * 10); }
  // yo-yos and their strings (string from the thrower's right hand)
  let yy = '';
  for (const y of ch.yo) { const d = drawn[y.from]; if (!d) continue; const h = d.rhand;
    yy += string(h, y.to, 0) + (y.wrap ? `<ellipse cx="${y.to[0]}" cy="${y.to[1] - 4}" rx="34" ry="12" fill="none" stroke="#fff" stroke-width="6"/>` : '') + yoyo(y.to[0], y.to[1], y.s, y.spin); }
  if (ch.yoHeld) { const d = drawn[ch.yoHeld]; if (d) { const h = d.rhand; yy += string(h, [h[0] + 6, h[1] + 70], 0) + yoyo(h[0] + 6, h[1] + 80, 0.8, Math.sin(T * 6) * 20); } }
  let hat = '';
  if (ch.hat && !ch.hat.on) hat = `<g transform="translate(${ch.hat.p[0]},${ch.hat.p[1]}) rotate(${ch.hat.r}) scale(0.8)">${FF.style.hat(1, T)}</g>`;
  // draw order: Zoe (and her kitten), Max, the firefighter in front, then strings and yo-yos, a low kitten, effects
  const catFront = !catHigh ? catSvg : (ch.yoCat || cat.pose === 'hug' ? '' : '');
  w += (pieces.Z || '') + (pieces.M || '') + (pieces.F || '') + bal + yy + (catHigh && cat.pose === 'hug' ? catSvg : '') + catFront + hat;
  for (const e of ch.fx) w += e;
  const sh = c.sh ? `translate(${Math.sin(T * 71) * c.sh},${Math.cos(T * 53) * c.sh})` : '';
  const defs = `<defs>${mbF}<radialGradient id="vig" cx="50%" cy="48%" r="75%"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#1d2b10" stop-opacity=".3"/></radialGradient></defs>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${defs}<rect width="1080" height="1920" fill="#bfe3f5"/>
    <g ${mbF ? 'filter="url(#mb)"' : ''}><g transform="${sh} translate(540,960) scale(${c.z}) translate(${-c.c[0]},${-c.c[1]})">${bg}${w}</g></g>
    <rect width="1080" height="1920" fill="#ffd98a" opacity=".07"/><rect width="1080" height="1920" fill="url(#vig)"/>
    ${hook(T)}${caption(T)}${transition(T)}</svg>`;
}
function transition(T) { for (let k = 1; k < SH.length; k++) { const d = T - SH[k].start; if (d >= 0 && d < 0.07) return `<rect width="1080" height="1920" fill="#000" opacity="${0.25 * (1 - d / 0.07)}"/>`; } return ''; }
function hook(T) {
  if (T > SH[0].start + 2.95) return '';
  const words = LINES[0][1].split(' '), v = VO[0], st = SH[0].vo; let o = '';
  const rows = [words.slice(0, 3), words.slice(3, 6), words.slice(6)];
  let idx = 0;
  rows.forEach((row, r) => { let spans = ''; row.forEach(wd => { const at = st + idx / words.length * v; const a = clamp((T - at) / 0.12);
      spans += `<tspan opacity="${a}" fill="${/yo-yo|ANYWHERE/.test(wd) ? '#ff6f7f' : '#fff'}">${wd} </tspan>`; idx++; });
    const size = r === 2 ? 100 : 84;
    o += `<text x="540" y="${250 + r * 108}" font-family="Luckiest Guy" font-size="${size}" text-anchor="middle" stroke="#1d2b3a" stroke-width="16" paint-order="stroke" stroke-linejoin="round">${spans}</text>`; });
  const fade = 1 - clamp((T - SH[0].start - 2.55) / 0.4);
  return `<g opacity="${fade}">${o}</g>`;
}
const COL = { F: '#ff8a7a', M: '#ffb04a', Z: '#c9b3ff', N: '#9df07a' };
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
