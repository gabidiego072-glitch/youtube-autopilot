// "What if a magic hat could pull out ANYTHING?" A garden party with a little puppet stage. On a table sits a magician's
// top hat, upside down. Max pulls an endless string of hankies out of it, then a puppy, a kite and a whole bike; Zoe pulls
// out a rainbow. The magician arrives: "that is MY hat!" But then... the hat pulls HIM in, head first: only his legs kick
// out of it. Max and Zoe pull, and POP! he flies out, lands dizzy (spiral eyes, stars) with a bunny sitting on his top
// hat. The bunny takes his wand and does the magic: a fountain of carrots. Zoe asks us what we would pull out.
const fs = require('fs');
const R = require('../../lib/rig2.js');
const O = require('../../lib/outfits.js');
const K = R.K, MG = O.JOBS.magician;
const LINES = JSON.parse(fs.readFileSync('lines.json', 'utf8'));
const AMP = JSON.parse(fs.readFileSync('amp.json', 'utf8'));
const VO = AMP.map(a => a.length / 30);
const DUR = [3.0, 2.6, 2.6, 3.0, 3.0, 2.6, 2.4, 3.0, 3.0, 3.2];
const OFF = [0.15, 0.25, 0.3, 0.6, 0.3, 0.35, 0.3, 0.9, 0.35, 0.5];
const SH = []; { let a = 0; DUR.forEach((d, i) => { SH.push({ start: a, vo: a + OFF[i], dur: d }); a += d; }); }
const TOTAL = SH[SH.length - 1].start + SH[SH.length - 1].dur;
const img = f => 'data:image/jpeg;base64,' + fs.readFileSync(f).toString('base64');
const WIDE = img('../../backgrounds/party_stage_wide.jpg'), CLOSE = img('../../backgrounds/party_stage_close.jpg');
// key moments (time inside the shot), shared with audio.py
const POP1 = [0.3, 0.75, 1.15];      // S1: puppy, kite, bike pop out
const RAIN2 = 0.85;                  // S2: the rainbow shoots out
const SUCK4 = 0.6, SUCKB = 1.2, SUCKE = 1.7; // S4: the hat starts pulling him / he dives in head first / gone (legs out)
const TUG6 = [0.45, 1.05, 1.65];     // S6: three tugs
const POP7 = 0.15, LAND7 = 0.9;      // S7: he pops out, lands
const WAND8 = 0.35, BURST8 = 0.75;   // S8: the bunny waves the wand; carrots burst out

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
  pull: { torso: -14, head: -6, la: [70, 10], ra: [80, 0], ll: [-26, 10], rl: [30, 14], crouch: 18 },
  reach: { torso: 14, head: 10, la: [-8, 4], ra: [70, 10], ll: [-6, 3], rl: [8, -3], crouch: 4 },
  kick1: { torso: 0, head: 0, la: [-20, 10], ra: [20, -10], ll: [-30, 20], rl: [20, -10], crouch: 0 },
  kick2: { torso: 0, head: 0, la: [-20, 10], ra: [20, -10], ll: [-10, -8], rl: [36, 30], crouch: 0 },
  sitfall: { torso: -16, head: -8, la: [-90, -40], ra: [90, 40], ll: [60, 30], rl: [74, 40], crouch: 70 },
  bow: { torso: 30, head: 14, la: [-60, -60], ra: [60, 60], ll: [-6, 3], rl: [8, -3], crouch: 6 },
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
const STY = { Z: { shirt: '#7c5cff', hair: 'pony' }, M: { shirt: '#ff8a1f' }, G: MG.style };
const SEED = { G: 0.4, M: 1.3, Z: 2.1 };
const GROUND = 1790;
const HX = 640, TY = GROUND - 140, HY = TY - 130; // the table top and the hat's mouth (the hat sits upside down)
const HOME = { M: { x: 250, y: GROUND, s: 0.95, face: 1 }, Z: { x: 420, y: GROUND - 10, s: 0.95, face: 1 }, G: { x: 880, y: GROUND + 10, s: 1.05, face: -1 } };
function actor(who, st, T) {
  const talk = st.talk ?? talkOf(who, T); const s0 = sacc(T, SEED[who] * 3);
  const look = st.look ? [st.look[0] + s0[0], st.look[1] + s0[1]] : undefined;
  return R.draw({ t: T, blink: blinkAt(T, SEED[who]), style: st.style || STY[who], talk, vis: 0.5 + 0.5 * Math.sin(T * 21 + SEED[who] * 5),
    browUp: Math.max(0, talk - 0.65) * 30, shadow: 0, ...HOME[who], ...st, look, pose: idle(st.pose, T, SEED[who]) });
}
const shadowAt = (x, y, rx, o = 0.2) => `<ellipse cx="${x + 10}" cy="${y + 4}" rx="${rx}" ry="${rx * 0.17}" fill="#3d5a1e" opacity="${o}"/>`;

// ---------- props
const STAR = 'M0 -16 L4 -4 L16 0 L4 4 L0 16 L-4 4 L-16 0 L-4 -4Z';
function table() {
  return `<ellipse cx="${HX + 8}" cy="${GROUND + 4}" rx="120" ry="18" fill="#3d5a1e" opacity=".25"/>
    <path d="M${HX - 14} ${TY + 10} L${HX - 30} ${GROUND} M${HX + 14} ${TY + 10} L${HX + 30} ${GROUND}" stroke="${K}" stroke-width="22" stroke-linecap="round"/><path d="M${HX - 14} ${TY + 10} L${HX - 30} ${GROUND} M${HX + 14} ${TY + 10} L${HX + 30} ${GROUND}" stroke="#8a5a32" stroke-width="12" stroke-linecap="round"/>
    <path d="M${HX - 140} ${TY} Q${HX} ${TY - 26} ${HX + 140} ${TY} L${HX + 150} ${TY + 70} Q${HX + 75} ${TY + 90} ${HX} ${TY + 74} Q${HX - 75} ${TY + 90} ${HX - 150} ${TY + 70}Z" fill="#7c3fb0" stroke="${K}" stroke-width="7" stroke-linejoin="round"/>
    ${[-100, -30, 40, 110].map(x => `<path transform="translate(${HX + x},${TY + 40}) scale(.7)" d="${STAR}" fill="#ffe36b"/>`).join('')}`;
}
// the hat, upside down: crown on the table, open brim on top. wob = wobble (deg), hop = lift (px)
function hatBack(wob = 0, hop = 0, glow = 0) {
  return `<g transform="translate(0,${-hop}) rotate(${wob} ${HX} ${TY})">
    <path d="M${HX - 66} ${HY} L${HX - 58} ${TY} Q${HX} ${TY + 12} ${HX + 58} ${TY} L${HX + 66} ${HY}Z" fill="#222" stroke="${K}" stroke-width="7" stroke-linejoin="round"/>
    <path d="M${HX - 64} ${HY + 40} L${HX + 64} ${HY + 40} L${HX + 63} ${HY + 62} L${HX - 63} ${HY + 62}Z" fill="#d9442f"/>
    <ellipse cx="${HX}" cy="${HY}" rx="118" ry="26" fill="#2c2c2c" stroke="${K}" stroke-width="7"/>
    <ellipse cx="${HX}" cy="${HY}" rx="70" ry="15" fill="#0c0612"/>${glow > 0 ? `<ellipse cx="${HX}" cy="${HY}" rx="70" ry="15" fill="#c9a0ff" opacity="${0.6 * glow}"/>` : ''}</g>`;
}
function hatFront(wob = 0, hop = 0) {
  return `<g transform="translate(0,${-hop}) rotate(${wob} ${HX} ${TY})"><path d="M${HX - 70} ${HY} Q${HX} ${HY + 32} ${HX + 70} ${HY}" stroke="#2c2c2c" stroke-width="10" fill="none"/>
    <path d="M${HX - 118} ${HY} Q${HX - 118} ${HY + 26} ${HX} ${HY + 26} Q${HX + 118} ${HY + 26} ${HX + 118} ${HY}" stroke="${K}" stroke-width="7" fill="none"/></g>`;
}
const mouthClip = (wob, hop) => `<clipPath id="hm"><path transform="translate(0,${-hop}) rotate(${wob} ${HX} ${TY})" d="M-400 -400 H1600 V${HY} H${HX + 70} Q${HX} ${HY + 18} ${HX - 70} ${HY} H-400Z"/></clipPath>`;
const sparkles = (x, y, u, n = 6, r = 120, seed = 0) => u <= 0 || u >= 1 ? '' : Array.from({ length: n }, (_, k) => { const a = k / n * 6.283 + seed, d = r * eout(u), sz = 1.4 * (1 - u) + 0.3;
  return `<path transform="translate(${x + Math.cos(a) * d},${y + Math.sin(a) * d * 0.8}) scale(${sz}) rotate(${u * 200})" d="${STAR}" fill="${['#ffe36b', '#fff', '#c9a0ff'][k % 3]}" stroke="${K}" stroke-width="2.5"/>`; }).join('');
const puff = (x, y, u, s = 1) => u <= 0 || u >= 1 ? '' : [0, 1, 2, 3, 4].map(k => { const a = k / 5 * 6.283, d = 60 * s * eout(u);
  return `<circle cx="${x + Math.cos(a) * d}" cy="${y + Math.sin(a) * d * 0.6}" r="${(34 + 10 * hash(k)) * s * (0.6 + u * 0.6)}" fill="#fff" stroke="${K}" stroke-width="4" opacity="${(1 - u) * 0.95}"/>`; }).join('');
// hankies on a string, from the hat to p (n flags along a sagging curve)
function hankies(p, n, T) {
  const a = [HX, HY - 4], m = [(a[0] + p[0]) / 2, Math.max(a[1], p[1]) + 70];
  let o = `<path d="M${a[0]} ${a[1]} Q${m[0]} ${m[1]} ${p[0]} ${p[1]}" stroke="${K}" stroke-width="4" fill="none"/>`;
  for (let k = 1; k < n; k++) { const u = k / n, q = [(1 - u) * (1 - u) * a[0] + 2 * u * (1 - u) * m[0] + u * u * p[0], (1 - u) * (1 - u) * a[1] + 2 * u * (1 - u) * m[1] + u * u * p[1]];
    o += `<path transform="translate(${q[0]},${q[1]}) rotate(${Math.sin(T * 9 + k) * 12}) scale(1.35)" d="M-26 0 L26 0 L0 44Z" fill="${['#ff4f6b', '#ffd23b', '#46c86a', '#4fa3ff', '#c27cff'][k % 5]}" stroke="${K}" stroke-width="4" stroke-linejoin="round"/>`; }
  return o;
}
function puppy(x, y, s, T, f = 1, wag = 1) {
  const tl = Math.sin(T * 20) * 25 * wag;
  return `<g transform="translate(${x},${y}) scale(${s * f},${s})"><path transform="rotate(${tl} -50 -60)" d="M-50 -60 q-30 -20 -36 -54" stroke="${K}" stroke-width="16" fill="none" stroke-linecap="round"/><path transform="rotate(${tl} -50 -60)" d="M-50 -60 q-30 -20 -36 -54" stroke="#e7b77a" stroke-width="8" fill="none" stroke-linecap="round"/>
    ${[-36, -14, 20, 40].map(dx => `<path d="M${dx} -30 v30" stroke="${K}" stroke-width="16" stroke-linecap="round"/><path d="M${dx} -30 v30" stroke="#e7b77a" stroke-width="8" stroke-linecap="round"/>`).join('')}
    <ellipse cx="0" cy="-54" rx="62" ry="36" fill="#e7b77a" stroke="${K}" stroke-width="7"/><circle cx="54" cy="-100" r="40" fill="#e7b77a" stroke="${K}" stroke-width="7"/>
    <path d="M30 -130 q-26 10 -22 52 q18 -8 26 -40z" fill="#8a5a32" stroke="${K}" stroke-width="5"/><ellipse cx="88" cy="-92" rx="12" ry="9" fill="${K}"/>
    <circle cx="62" cy="-110" r="7" fill="${K}"/><circle cx="64" cy="-112" r="2.4" fill="#fff"/><path d="M70 -76 q6 14 14 0" fill="#ff6f86" stroke="${K}" stroke-width="4"/></g>`;
}
function kite(x, y, s, T) {
  return `<g transform="translate(${x},${y}) rotate(${Math.sin(T * 3) * 8}) scale(${s})"><path d="M0 -80 L56 0 L0 90 L-56 0Z" fill="#ff4f6b" stroke="${K}" stroke-width="7" stroke-linejoin="round"/><path d="M0 -80 L0 90 M-56 0 L56 0" stroke="${K}" stroke-width="4"/><path d="M0 -80 L56 0 L0 0Z" fill="#ffd23b"/><path d="M0 0 L-56 0 L0 90Z" fill="#4fa3ff"/>
    <path d="M0 90 q20 30 -6 60 q-20 30 8 60" stroke="${K}" stroke-width="4" fill="none"/>${[0, 1, 2].map(k => `<path transform="translate(${k % 2 ? 6 : -6},${120 + k * 36}) rotate(${Math.sin(T * 8 + k) * 20})" d="M-12 0 L0 -8 L12 0 L0 8Z" fill="#46c86a" stroke="${K}" stroke-width="3"/>`).join('')}</g>`;
}
function bike(x, y, s, rot = 0, T = 0) {
  const wheel = cx => `<g transform="translate(${cx},0) rotate(${T * 400})"><circle r="56" fill="none" stroke="${K}" stroke-width="12"/><circle r="56" fill="none" stroke="#555" stroke-width="5"/><path d="M-50 0 H50 M0 -50 V50" stroke="#888" stroke-width="3"/></g>`;
  return `<g transform="translate(${x},${y}) rotate(${rot}) scale(${s})"><g transform="translate(0,-56)">${wheel(-80)}${wheel(80)}
    <path d="M-80 0 L-20 -70 L50 -70 L80 0 M-20 -70 L0 0 L50 -70 M0 0 L-80 0" stroke="${K}" stroke-width="13" fill="none" stroke-linejoin="round"/><path d="M-80 0 L-20 -70 L50 -70 L80 0 M-20 -70 L0 0 L50 -70 M0 0 L-80 0" stroke="#2fbf9b" stroke-width="7" fill="none" stroke-linejoin="round"/>
    <path d="M-34 -84 h34" stroke="${K}" stroke-width="12" stroke-linecap="round"/><path d="M50 -70 L60 -100 h22" stroke="${K}" stroke-width="9" fill="none" stroke-linecap="round"/></g></g>`;
}
function rainbow(u, T) { // an arc from the hat to the upper left; u = 0..1 grows
  if (u <= 0) return ''; const cols = ['#ff4f4f', '#ff9a3a', '#ffe14d', '#5cd16a', '#4fa3ff', '#9b6bff'];
  const cx = HX - 330, cy = HY + 10, len = 1100;
  return cols.map((c, k) => { const r = 330 - k * 22 + 66; return `<path d="M${HX + 66 - k * 22} ${cy} A${r} ${r * 1.15} 0 0 0 ${cx * 2 - (HX + 66 - k * 22) + 0} ${cy}" stroke="${c}" stroke-width="24" fill="none" stroke-dasharray="${len * u} ${len}" opacity=".95"/>`; }).join('')
    + `<path d="M${HX + 66} ${cy} A396 455 0 0 0 ${cx * 2 - HX - 66} ${cy}" stroke="#fff" stroke-width="5" fill="none" stroke-dasharray="${len * u} ${len}" opacity=".5"/>`;
}
function bunny(x, y, s, T, opt = {}) { // sitting bunny; opt.wand: wave angle; opt.chew: munching
  const ear = (sd) => `<g transform="rotate(${sd * 10 + Math.sin(T * 3 + sd) * 6} ${sd * 18} -150)"><ellipse cx="${sd * 22}" cy="-214" rx="20" ry="62" fill="#fff" stroke="${K}" stroke-width="7"/><ellipse cx="${sd * 22}" cy="-210" rx="9" ry="44" fill="#ffb3c4"/></g>`;
  const ch = opt.chew ? Math.abs(Math.sin(T * 14)) * 4 : 0;
  const wand = opt.wand !== undefined ? `<g transform="translate(52,-86) rotate(${opt.wand})"><path d="M0 0 L0 -90" stroke="#222" stroke-width="10" stroke-linecap="round"/><path d="M0 -76 L0 -90" stroke="#fff" stroke-width="10" stroke-linecap="round"/><path transform="translate(0,-104) rotate(${T * 200}) scale(1.6)" d="${STAR}" fill="#ffe36b" stroke="${K}" stroke-width="2"/></g>` : '';
  const carrot = opt.chew ? `<g transform="translate(${-8},-96) rotate(-30)"><path d="M0 0 L-10 -60 L10 -60Z" fill="#ff8a1f" stroke="${K}" stroke-width="4" stroke-linejoin="round"/><path d="M-6 -60 l-8 -18 M0 -60 v-20 M6 -60 l8 -18" stroke="#46c86a" stroke-width="6" stroke-linecap="round"/></g>` : '';
  return `<g transform="translate(${x},${y}) scale(${s})">${ear(-1)}${ear(1)}<ellipse cx="0" cy="-50" rx="58" ry="52" fill="#fff" stroke="${K}" stroke-width="7"/>
    <circle cx="0" cy="-124" r="50" fill="#fff" stroke="${K}" stroke-width="7"/><circle cx="-18" cy="-132" r="7" fill="${K}"/><circle cx="18" cy="-132" r="7" fill="${K}"/><circle cx="-16" cy="-134" r="2.4" fill="#fff"/><circle cx="20" cy="-134" r="2.4" fill="#fff"/>
    <path d="M-8 -114 L8 -114 L0 -${106 - ch}Z" fill="#ff8aa3"/><path d="M0 -${106 - ch} q-8 10 -16 4 M0 -${106 - ch} q8 10 16 4" stroke="${K}" stroke-width="4" fill="none"/>
    <ellipse cx="-30" cy="-6" rx="22" ry="12" fill="#fff" stroke="${K}" stroke-width="6"/><ellipse cx="30" cy="-6" rx="22" ry="12" fill="#fff" stroke="${K}" stroke-width="6"/>${carrot}${wand}</g>`;
}
function carrots(u, T) { // a fountain of carrots out of the hat
  if (u <= 0) return ''; return Array.from({ length: 9 }, (_, k) => { const a = -Math.PI / 2 + (k - 4) * 0.28, sp = 900 + 300 * hash(k), tt = u * 1.4 - k * 0.04; if (tt <= 0) return '';
    const x = HX + Math.cos(a) * sp * tt, y = HY + Math.sin(a) * sp * tt + 1300 * tt * tt; if (y > GROUND + 40) return '';
    return `<g transform="translate(${x},${y}) rotate(${tt * 600 * (k % 2 ? 1 : -1)}) scale(1.4)"><path d="M0 30 L-12 -30 L12 -30Z" fill="#ff8a1f" stroke="${K}" stroke-width="5" stroke-linejoin="round"/><path d="M-7 -30 l-8 -18 M0 -30 v-20 M7 -30 l8 -18" stroke="#46c86a" stroke-width="7" stroke-linecap="round"/></g>`; }).join('');
}
const swirl = (u, T) => u <= 0 || u >= 1 ? '' : [0, 1, 2].map(k => `<ellipse cx="${HX}" cy="${HY - 30 - k * 60}" rx="${(90 + k * 50) * (0.5 + 0.5 * Math.sin(Math.PI * u))}" ry="${(16 + k * 8)}" fill="none" stroke="#c9a0ff" stroke-width="7" stroke-dasharray="40 30" stroke-dashoffset="${-T * 600 * (k % 2 ? 1 : -1)}" opacity="${Math.sin(Math.PI * u) * 0.9}"/>`).join('');

// ---------- shots
const P = n => POS[n];
function shot(i, t, T) {
  const ch = { fx: [], over: [], back: [] }; let cam;
  const H = { wob: 0, hop: 0, glow: 0, inside: '' }; // what comes out of the hat is drawn in H.inside (clipped at the mouth)
  ch.M = { pose: P('stand'), fx: R.FACES.happy, look: [0.6, 0] };
  ch.Z = { pose: P('stand'), fx: R.FACES.happy, look: [0.6, 0] };
  ch.G = null;
  switch (i) {
    case 0: { // hook: Max is already pulling an endless string of hankies out of the hat, walking backwards
      const pull = t * 60, hand = [HX - 150 - pull, HY - 80 - 30 * Math.sin(t * 3)];
      ch.M = { x: hand[0] - 150, pose: poseLag([[0, 'pull'], [2.4, 'cheer']], t), fx: faceAt([[0, 'grin'], [1.2, 'shock'], [2.4, 'laugh']], t), look: [0.9, -0.1], hands: { r: 'open', l: 'open' },
        ...(t < 2.4 ? { ik: { r: hand, l: [hand[0] - 20, hand[1] + 30] } } : {}) };
      ch.Z = { x: 830, pose: poseLag([[0, 'shock'], [1.4, 'hands_head']], t), fx: faceAt([[0, 'shock'], [1.4, 'laugh']], t), look: [-0.6, -0.1], face: -1 };
      const end = t < 2.4 ? hand : [HX - 380, HY - 260 + 60 * Math.sin(t * 4)];
      ch.back.push(hankies(end, 8 + Math.floor(t * 4), T)); H.wob = Math.sin(T * 18) * 2; H.glow = 0.5;
      if (t > 2.4) ch.fx.push(sparkles(HX, HY - 40, prog(t, 2.4, 3.0), 7, 140));
      cam = { z: track([[0, 1.15], [1.5, 1.08], [3.0, 1.0]], t), c: track([[0, [560, 1360]], [1.5, [560, 1340]], [3.0, [560, 1300]]], t) };
      break;
    }
    case 1: { // "A puppy! A kite! A whole bike!" three pops, each flies out and lands
      ch.M = { x: 330, pose: gest(poseLag([[0, 'stand'], [POP1[0], 'shock'], [POP1[1], 'point_up'], [POP1[2] + 0.2, 'cheer']], t), talkOf('M', T), T, null), fx: faceAt([[0, 'grin'], [POP1[0], 'shock'], [POP1[2] + 0.2, 'laugh']], t), look: [0.6, -0.3], hands: { r: 'point' } };
      ch.Z = { x: 200, pose: poseLag([[0, 'stand'], [POP1[0] + 0.1, 'shock'], [1.5, 'cheer']], t), fx: faceAt([[0, 'curious'], [POP1[0] + 0.1, 'shock'], [1.5, 'laugh']], t), look: [0.8, -0.2] };
      const pp = prog(t, POP1[0], POP1[0] + 0.6), ppy = HY - Math.sin(Math.PI * pp) * 260 + (pp >= 1 ? 0 : 0);
      if (t > POP1[0]) { const x = lerp(HX, 470, pp), y = pp < 1 ? lerp(HY + 60, GROUND, pp) - Math.sin(Math.PI * pp) * 340 : GROUND - Math.abs(Math.sin((t - POP1[0] - 0.6) * 9)) * 30;
        (pp < 0.3 ? ch.back : ch.over).push(puppy(x, y, 0.95, T, -1)); ch.fx.push(puff(HX, HY - 30, prog(t, POP1[0], POP1[0] + 0.5), 0.8)); }
      if (t > POP1[1]) { const u = eout(prog(t, POP1[1], POP1[1] + 0.8)); const p = L2([HX, HY - 60], [900, 900], u); ch.back.push(`<path d="M${HX} ${HY} Q${(HX + p[0]) / 2 + 80} ${(HY + p[1]) / 2 + 80} ${p[0]} ${p[1] + 80}" stroke="${K}" stroke-width="3" fill="none"/>`); ch.over.push(kite(p[0], p[1], 0.9 + 0.3 * u, T)); ch.fx.push(puff(HX, HY - 30, prog(t, POP1[1], POP1[1] + 0.5), 0.8)); }
      if (t > POP1[2]) { const u = prog(t, POP1[2], POP1[2] + 0.7); const x = lerp(HX, 870, u), y = u < 1 ? lerp(HY + 40, GROUND, u) - Math.sin(Math.PI * u) * 320 : GROUND;
        (u < 0.25 ? ch.back : ch.over).push(bike(x, y, 1.0, (1 - u) * -40, u < 1 ? T : POP1[2] + 0.7 + Math.max(0, t - POP1[2] - 0.7) * 0.4)); ch.fx.push(puff(HX, HY - 30, prog(t, POP1[2], POP1[2] + 0.5), 1)); }
      H.wob = [0, 1, 2].reduce((a, k) => a + Math.sin(prog(t, POP1[k], POP1[k] + 0.3) * Math.PI) * 8, 0); H.hop = [0, 1, 2].reduce((a, k) => a + Math.sin(prog(t, POP1[k], POP1[k] + 0.25) * Math.PI) * 20, 0);
      ch.back.unshift(hankies([HX - 420, GROUND - 10], 10, 0));
      cam = { z: track([[0, 1.0], [2.6, 0.95]], t), c: track([[0, [540, 1260]], [2.6, [540, 1220]]], t) };
      ch.keep = { kite: 1, bike: 1, puppy: 1 };
      break;
    }
    case 2: { // "My turn! A RAINBOW!" Zoe reaches in and a rainbow shoots out and arcs over the garden
      ch.Z = { x: 470, pose: gest(poseLag([[0, 'reach'], [RAIN2, 'point_up'], [1.6, 'cheer']], t), talkOf('Z', T) * 0.4, T, null), fx: faceAt([[0, 'grin'], [RAIN2, 'shock'], [1.4, 'laugh']], t), look: t < RAIN2 ? [0.6, 0.4] : [-0.3, -0.8], sparkle: t > 1.4 ? 1 : 0,
        ...(t < RAIN2 ? { ik: { r: [HX - 40, HY - 10], l: [HX - 70, HY + 10] } } : {}) };
      ch.M = { x: 250, pose: poseLag([[0, 'stand'], [RAIN2 + 0.2, 'shock'], [1.6, 'cheer']], t), fx: faceAt([[0, 'curious'], [RAIN2 + 0.2, 'shock'], [1.6, 'laugh']], t), look: [0.2, -0.8] };
      ch.back.push(rainbow(eout(prog(t, RAIN2, RAIN2 + 0.9)), T));
      ch.fx.push(sparkles(HX, HY - 40, prog(t, RAIN2, RAIN2 + 0.7), 8, 160));
      ch.over.push(puppy(130, GROUND + 30, 0.9, T, 1), bike(900, GROUND, 1.0, 0, 0));
      H.glow = clamp(1 - Math.abs(t - RAIN2) * 2); H.wob = Math.sin(prog(t, RAIN2, RAIN2 + 0.4) * Math.PI) * 6;
      cam = { z: track([[0, 1.15], [RAIN2, 1.15], [RAIN2 + 0.8, 0.95], [2.6, 0.95]], t, eout), c: track([[0, [470, 1360]], [RAIN2, [470, 1360]], [RAIN2 + 0.8, [480, 1180]], [2.6, [480, 1180]]], t, eout) };
      break;
    }
    case 3: { // "Ahem! Children, that is MY hat!" the magician strides in, wand up, and reaches for his hat
      const walk = ease(prog(t, 0, 0.6));
      ch.G = { x: lerp(1080, HOME.G.x, walk), y: GROUND + 10 - Math.abs(Math.sin(walk * Math.PI * 3)) * 14 * (walk < 1 ? 1 : 0), pose: gest(poseLag([[0, 'run'], [0.6, 'fists'], [1.0, 'point'], [2.3, 'reach']], t), talkOf('G', T) * 0.5, T, 'la'), fx: faceAt([[0, 'stern'], [2.3, 'smug']], t), look: [-0.8, 0.2], wand: 1 };
      ch.M = { x: 230, pose: poseLag([[0, 'cheer'], [0.6, 'sheepish']], t), fx: faceAt([[0, 'laugh'], [0.7, 'sheepish']], t), look: [0.9, 0] };
      ch.Z = { x: 410, pose: poseLag([[0, 'stand'], [0.7, 'sheepish']], t), fx: faceAt([[0, 'happy'], [0.7, 'sheepish']], t), look: [0.9, 0] };
      ch.back.push(rainbow(1, T)); ch.over.push(puppy(110, GROUND + 30, 0.9, T, 1, 0.3));
      cam = { z: track([[0, 1.0], [3.0, 1.06]], t), c: track([[0, [600, 1260]], [3.0, [640, 1270]]], t) };
      break;
    }
    case 4: { // "But then... the hat pulled HIM in!" a swirl, he's lifted, flipped, and slurped in head first
      ch.M = { x: 230, pose: poseLag([[0, 'sheepish'], [SUCK4 + 0.1, 'shock'], [SUCKE, 'hands_head']], t), fx: faceAt([[0, 'sheepish'], [SUCK4 + 0.1, 'shock']], t), look: [0.9, -0.2] };
      ch.Z = { x: 410, pose: poseLag([[0, 'sheepish'], [SUCK4 + 0.2, 'shock'], [SUCKE + 0.1, 'hands_head']], t), fx: faceAt([[0, 'sheepish'], [SUCK4 + 0.2, 'shock']], t), look: [0.9, -0.2] };
      const a = ease(prog(t, SUCK4, SUCKB)), b = ein(prog(t, SUCKB, SUCKE));
      if (t < SUCKE) {
        const root = t < SUCKB ? [lerp(HOME.G.x - 60, HX, a), lerp(GROUND + 10, HY - 640, a) - Math.sin(Math.PI * a) * 120] : [HX + Math.sin(T * 40) * 6 * (1 - b), lerp(HY - 640, HY - 175, b)];
        ch.G = { x: root[0], y: root[1], rot: 180 * a, sx: 1 - 0.25 * b, sy: 1 + 0.15 * b, clip: t >= SUCKB, pose: poseLag([[0, 'reach'], [SUCK4, 'shock'], [SUCKB, 'cheer']], t), fx: faceAt([[0, 'smug'], [SUCK4, 'panic']], t), look: [0, 0.6], wand: 0 };
      } else ch.G = { x: HX, y: HY - 175, rot: 180, clip: true, pose: poseAt([[0, 'kick1'], [0.12, 'kick2']], (t * 6) % 0.24 / 1), fx: R.FACES.panic, look: [0, 0] };
      ch.fx.push(swirl(prog(t, SUCK4 - 0.1, SUCKE + 0.2), T));
      H.glow = prog(t, SUCK4 - 0.1, SUCK4 + 0.2) * (1 - prog(t, SUCKE, SUCKE + 0.3)); H.wob = t > SUCKE ? Math.sin(prog(t, SUCKE, SUCKE + 0.6) * Math.PI * 3) * 10 * (1 - prog(t, SUCKE, SUCKE + 0.6)) : 0;
      ch.back.push(rainbow(1 - prog(t, SUCK4, SUCKB), T)); ch.over.push(puppy(110, GROUND + 30, 0.9, T, 1, 0.2));
      cam = { z: track([[0, 1.0], [SUCK4, 1.0], [SUCKE, 1.1], [3.0, 1.18]], t), c: track([[0, [600, 1250]], [SUCK4, [600, 1200]], [SUCKE, [580, 1330]], [3.0, [560, 1360]]], t) };
      break;
    }
    case 5: { // "Help! It's dark in here!" (muffled) only his legs stick out, kicking; the hat hops about
      const k = (T * 5) % 1;
      ch.G = { x: HX, y: HY - 175, rot: 180, clip: true, pose: R.lerpPose(P('kick1'), P('kick2'), ease(k < 0.5 ? k * 2 : 2 - k * 2)), fx: R.FACES.panic, look: [0, 0], talk: 0 };
      H.hop = Math.abs(Math.sin(t * 7)) * 24; H.wob = Math.sin(t * 7) * 8;
      ch.M = { x: 260, pose: poseLag([[0, 'hands_head'], [1.4, 'shock']], t), fx: faceAt([[0, 'panic'], [1.4, 'worry']], t), look: [0.9, -0.1] };
      ch.Z = { x: 430, pose: poseLag([[0, 'shock'], [1.2, 'point']], t), fx: faceAt([[0, 'panic'], [1.2, 'worry']], t), look: [0.9, -0.2], hands: { r: 'point' } };
      ch.fx.push(`<g transform="translate(${HX + 150},${HY - 330 - H.hop}) rotate(${Math.sin(T * 6) * 6})"><text font-family="Luckiest Guy" font-size="${70 + 10 * Math.abs(Math.sin(T * 6))}" fill="#fff" stroke="${K}" stroke-width="12" paint-order="stroke">?!</text></g>`);
      ch.over.push(puppy(110, GROUND + 30, 0.9, T, 1, 1));
      cam = { z: track([[0, 1.2], [2.6, 1.26]], t), c: track([[0, [540, 1360]], [2.6, [540, 1360]]], t) };
      break;
    }
    case 6: { // "Pull, Zoe! PULL!" Max grabs the ankles, Zoe grabs Max; three tugs: he comes out a bit more each time
      const tug = TUG6.reduce((a, s) => a + Math.sin(prog(t, s, s + 0.35) * Math.PI) * 30, 0), outv = TUG6.reduce((a, s) => a + eout(prog(t, s, s + 0.3)) * 45, 0);
      const k = (T * 4) % 1, root = [HX, HY - 175 - outv];
      ch.G = { x: root[0], y: root[1], rot: 180, clip: true, pose: R.lerpPose(P('kick1'), P('kick2'), ease(k < 0.5 ? k * 2 : 2 - k * 2) * 0.4), fx: R.FACES.panic, look: [0, 0], talk: 0 };
      const mx = 470 - tug;
      ch.M = { x: mx, pose: gest(P('pull'), talkOf('M', T) * 0.3, T, null), fx: faceAt([[0, 'angry']], t), look: [0.8, -0.5], hands: { r: 'open', l: 'open' }, ik: { r: [root[0] - 30, root[1] + 50], l: [root[0] - 40, root[1] + 90] } };
      ch.Z = { x: mx - 170, pose: P('pull'), fx: faceAt([[0, 'angry'], [1.0, 'worry']], t), look: [0.9, 0], ik: { r: [mx - 40, GROUND - 230], l: [mx - 60, GROUND - 210] } };
      H.wob = -tug * 0.25; H.hop = 0;
      cam = { z: track([[0, 1.12], [2.4, 1.2]], t), c: track([[0, [520, 1380]], [2.4, [520, 1380]]], t) };
      break;
    }
    case 7: { // POP! he flies out, flips, lands dizzy... with a bunny on his top hat. The kids land on their bottoms
      const f = prog(t, POP7, LAND7), land = [HOME.G.x - 20, GROUND + 10];
      if (t < LAND7) ch.G = { x: lerp(HX, land[0], f), y: lerp(HY - 260, land[1], f) - Math.sin(Math.PI * f) * 520, rot: 180 + 180 * ease(f), pose: P('cheer'), fx: R.FACES.panic, look: [0, 0], talk: 0 };
      else ch.G = { x: land[0], y: land[1], squash: Math.sin(prog(t, LAND7, LAND7 + 0.3) * Math.PI) * 0.5, pose: poseLag([[0, 'shock'], [0.3, 'stand']], t - LAND7), fx: R.FACES.happy, look: [0, 0], dizzy: 1, talk: 0, bunny: 1 };
      ch.fx.push(puff(HX, HY - 30, prog(t, POP7, POP7 + 0.5), 1.3), sparkles(HX, HY - 60, prog(t, POP7, POP7 + 0.6), 8, 200));
      ch.M = { x: 360, pose: poseLag([[0, 'pull'], [POP7, 'sitfall']], t), fx: faceAt([[0, 'angry'], [POP7, 'shock'], [1.6, 'laugh']], t), look: [0.7, -0.4] };
      ch.Z = { x: 200, pose: poseLag([[0, 'pull'], [POP7 + 0.05, 'sitfall'], [1.4, 'point']], t), fx: faceAt([[0, 'angry'], [POP7, 'shock'], [1.2, 'laugh']], t), look: [0.8, -0.3], hands: { r: 'point' } };
      H.hop = Math.sin(prog(t, POP7, POP7 + 0.3) * Math.PI) * 40;
      ch.over.push(puppy(110, GROUND + 30, 0.9, T, 1, 1));
      cam = { z: track([[0, 1.05], [LAND7, 1.0], [LAND7 + 0.3, 1.06], [3.0, 1.08]], t, eout), c: track([[0, [560, 1240]], [LAND7, [600, 1220]], [LAND7 + 0.3, [640, 1260]], [3.0, [640, 1260]]], t, eout) };
      break;
    }
    case 8: { // "And now the bunny does the magic!" the bunny waves the wand at the hat: a fountain of carrots
      const rec = prog(t, 1.3, 1.6);
      ch.G = { x: HOME.G.x - 20, pose: poseLag([[0, 'stand'], [1.4, 'belly']], t), fx: faceAt([[0, 'happy'], [1.4, 'laugh']], t), look: [-0.7, -0.3], dizzy: 1 - rec, talk: 0, bunny: 1, bunnyWand: t > 0.1 ? Math.sin(prog(t, WAND8, WAND8 + 0.4) * Math.PI * 2) * 50 - 40 : undefined };
      ch.M = { x: 300, pose: poseLag([[0, 'sitfall'], [0.4, 'stand'], [BURST8 + 0.2, 'cheer']], t), fx: faceAt([[0, 'laugh'], [BURST8, 'shock'], [BURST8 + 0.5, 'laugh']], t), look: [0.6, -0.6] };
      ch.Z = { x: 150, pose: poseLag([[0, 'sitfall'], [0.5, 'stand'], [BURST8 + 0.3, 'cheer']], t), fx: faceAt([[0, 'laugh'], [BURST8 + 0.3, 'laugh']], t), look: [0.6, -0.6], sparkle: 1 };
      ch.fx.push(carrots(prog(t, BURST8, BURST8 + 1.6), T), puff(HX, HY - 30, prog(t, BURST8, BURST8 + 0.5), 1.1));
      const sp = prog(t, WAND8 + 0.1, BURST8); if (sp > 0 && sp < 1) ch.fx.push(`<path transform="translate(${lerp(HOME.G.x - 40, HX + 20, sp)},${lerp(GROUND - 900, HY - 40, sp)}) scale(2) rotate(${T * 400})" d="${STAR}" fill="#ffe36b" stroke="${K}" stroke-width="2"/>`);
      H.glow = prog(t, WAND8 + 0.3, BURST8) * (1 - prog(t, BURST8 + 0.6, BURST8 + 1)); H.hop = Math.sin(prog(t, BURST8, BURST8 + 0.25) * Math.PI) * 30;
      ch.over.push(puppy(110 + 400 * prog(t, 1.6, 2.6), GROUND + 30, 0.9, T, 1, 1));
      cam = { z: track([[0, 0.92], [3.0, 0.9]], t), c: track([[0, [540, 1200]], [3.0, [540, 1200]]], t) };
      break;
    }
    case 9: { // Zoe asks us; the magician bows, the bunny munches a carrot on his hat
      ch.Z = { x: 470, s: 1.05, pose: gest(poseLag([[0, 'cheer'], [0.4, 'explain'], [1.6, 'point']], t), talkOf('Z', T) * 0.5, T, 'la'), fx: faceAt([[0, 'laugh'], [0.4, 'grin']], t), look: t < 0.4 ? [0.5, 0] : [0.05, 0.15], hands: { r: t > 1.6 ? 'point' : 'open' } };
      ch.M = { x: 250, pose: poseLag([[0, 'cheer'], [0.6, 'stand']], t), fx: R.FACES.laugh, look: [0.6, 0], hands: { r: 'open' } };
      ch.G = { x: 880, pose: poseLag([[0, 'stand'], [0.6, 'wave'], [1.5, 'stand']], t), fx: faceAt([[0, 'laugh'], [1.5, 'grin']], t), look: [-0.6, 0], talk: 0, bunny: 1, chew: 1, wand: 0 };
      ch.over.push(puppy(620, GROUND + 40, 0.9, T, -1, 1));
      cam = { z: track([[0, 0.92], [3.2, 0.98]], t), c: track([[0, [570, 1250]], [3.2, [570, 1280]]], t) };
      break;
    }
  }
  return { cam, ch, H };
}

function frame(T) {
  let i = SH.length - 1; for (let k = 0; k < SH.length; k++) if (T < SH[k].start + SH[k].dur) { i = k; break; }
  const t = T - SH[i].start; const s = shot(i, t, T); const ch = s.ch, H = s.H;
  const fit = cm => { const o = { ...cm }; const hw = 540 / o.z, hh = 960 / o.z;
    o.c = [Math.min(1150 - hw, Math.max(-70 + hw, o.c[0])), Math.min(2044 - hh, Math.max(-124 + hh, o.c[1]))]; return o; };
  const lower = cm => ({ ...cm, z: cm.z * 1.28, c: [cm.c[0], cm.c[1] + 70] });
  s.cam = fit(lower(s.cam)); const c = { ...s.cam };
  c.c = [c.c[0] + Math.sin(T * 0.7) * 3, c.c[1] + Math.sin(T * 0.9) * 2.5];
  const n = fit(lower(shot(i, Math.min(t + 1 / 30, SH[i].dur - 0.001), T + 1 / 30).cam));
  const vx = (n.c[0] - s.cam.c[0]) * c.z, vy = (n.c[1] - s.cam.c[1]) * c.z, vz = (n.z - s.cam.z) * 260;
  const mb = Math.min(9, Math.hypot(vx, vy, vz) * 0.3);
  const mbF = mb > 2 ? `<filter id="mb" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="${Math.abs(vx) > Math.abs(vy) ? mb : mb * 0.15} ${Math.abs(vy) >= Math.abs(vx) ? mb : mb * 0.15}"/></filter>` : '';
  const closeO = clamp((c.z - 1.12) / 0.15);
  const bg = `<image href="${WIDE}" x="-70" y="-124" width="1220" height="2168" preserveAspectRatio="none"/>${closeO > 0 ? `<image href="${CLOSE}" x="-70" y="-124" width="1220" height="2168" preserveAspectRatio="none" opacity="${closeO * 0.5}"/>` : ''}`;
  // bunting flutter: nothing (painted); the balloons bob a little
  let w = ch.back.join('');
  const drawn = {}, items = [];
  for (const who of ['G', 'Z', 'M']) {
    const a = ch[who]; if (!a) continue;
    const st = { ...a, face: a.face ?? HOME[who].face };
    const x = st.x ?? HOME[who].x, y = st.y ?? HOME[who].y, sc = st.s ?? HOME[who].s;
    if (!st.rot) w += shadowAt(x, HOME[who].y, 80 * sc);
    drawn[who] = actor(who, { ...st, x, y, sx: undefined, sy: undefined, rot: undefined }, T);
    let svg = drawn[who].svg;
    if (who === 'G' && a.wand !== 0 && !a.bunnyWand && !a.rot) svg += MG.prop(drawn.G.rhand, st.face, T);
    if (who === 'G' && a.bunny) { const hd = drawn.G.head, hr = drawn.G.hr; svg += bunny(hd[0] + 10, hd[1] - hr * 2.55 + (a.squash || 0) * 60, 0.8, T, { wand: a.bunnyWand, chew: a.chew }); }
    if (st.rot || st.sx || st.sy) svg = `<g transform="translate(${x},${y}) rotate(${st.rot || 0}) scale(${st.sx ?? 1},${st.sy ?? 1}) translate(${-x},${-y})">${svg}</g>`;
    if (st.clip) { H.inside += svg; continue; }
    items.push({ y: (st.rot > 90 ? 0 : y) + 1, svg, who });
  }
  // the hat and table sit between the kids (front) and anything behind; people are sorted by feet
  items.sort((a, b) => a.y - b.y);
  const hat = table() + hatBack(H.wob, H.hop, H.glow) + (H.inside ? `<g clip-path="url(#hm)">${H.inside}</g>` : '') + hatFront(H.wob, H.hop);
  // draw order: everyone whose feet are behind the table's front (GROUND - 10) goes first
  w += items.filter(o => o.y < GROUND - 30 && o.who === 'G').map(o => o.svg).join('') + hat + items.filter(o => !(o.y < GROUND - 30 && o.who === 'G')).map(o => o.svg).join('');
  w += ch.over.join('');
  for (const e of ch.fx) if (typeof e === 'string') w += e;
  const defs = `<defs>${mbF}${mouthClip(H.wob, H.hop)}<radialGradient id="vig" cx="50%" cy="48%" r="75%"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#1f2a10" stop-opacity=".25"/></radialGradient></defs>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${defs}<rect width="1080" height="1920" fill="#9fd3f0"/>
    <g ${mbF ? 'filter="url(#mb)"' : ''}><g transform="translate(540,960) scale(${c.z}) translate(${-c.c[0]},${-c.c[1]})">${bg}${w}</g></g>
    <rect width="1080" height="1920" fill="#ffe2a0" opacity=".05"/><rect width="1080" height="1920" fill="url(#vig)"/>
    ${hook(T)}${caption(T)}${transition(T)}</svg>`;
}
function transition(T) { for (let k = 1; k < SH.length; k++) { const d = T - SH[k].start; if (d >= 0 && d < 0.07) return `<rect width="1080" height="1920" fill="#000" opacity="${0.25 * (1 - d / 0.07)}"/>`; } return ''; }
function hook(T) {
  if (T > SH[0].start + 2.95) return '';
  const words = LINES[0][1].split(' '), v = VO[0], st = SH[0].vo; let o = '';
  const rows = [words.slice(0, 3), words.slice(3, 6), words.slice(6)];
  let idx = 0;
  rows.forEach((row, r) => { let spans = ''; row.forEach(wd => { const at = st + idx / words.length * v; const a = clamp((T - at) / 0.12);
      spans += `<tspan opacity="${a}" fill="${/magic|hat|ANYTHING/.test(wd) ? '#ffd23b' : '#fff'}">${wd} </tspan>`; idx++; });
    const size = r === 2 ? 104 : 84;
    o += `<text x="540" y="${250 + r * 108}" font-family="Luckiest Guy" font-size="${size}" text-anchor="middle" stroke="#1d2b3a" stroke-width="16" paint-order="stroke" stroke-linejoin="round">${spans}</text>`; });
  const fade = 1 - clamp((T - SH[0].start - 2.55) / 0.4);
  return `<g opacity="${fade}">${o}</g>`;
}
const COL = { G: '#c9a0ff', M: '#ffb04a', Z: '#c9b3ff', N: '#9df07a' };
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
