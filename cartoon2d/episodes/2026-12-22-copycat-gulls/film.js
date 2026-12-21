// "What if seagulls copied EVERYTHING you did?" A sunny beach with a lifeguard tower. Max waves at a seagull: it
// waves back. Zoe spins: a whole row of gulls spins, one after the other. The lifeguard blows his whistle and points
// at the big waves. But then... the seagulls copy HIM: a dozen tiny whistles, a dozen pointing wings. "Stop copying
// me!" he stomps; they stomp. Zoe pulls a silly face (tongue out): every gull sticks its tongue out. "Everybody,
// dance!" and the beach becomes a dance party, and the lifeguard can't help dancing too. Zoe asks us.
const fs = require('fs');
const R = require('../../lib/rig2.js');
const O = require('../../lib/outfits.js');
const K = R.K, LG = O.JOBS.lifeguard;
const LINES = JSON.parse(fs.readFileSync('lines.json', 'utf8'));
const AMP = JSON.parse(fs.readFileSync('amp.json', 'utf8'));
const VO = AMP.map(a => a.length / 30);
const DUR = [3.0, 2.8, 2.6, 3.0, 3.0, 2.6, 2.6, 3.2, 3.2, 3.4];
const OFF = [0.15, 0.3, 0.3, 0.6, 0.35, 0.4, 0.45, 0.3, 0.3, 0.6];
const SH = []; { let a = 0; DUR.forEach((d, i) => { SH.push({ start: a, vo: a + OFF[i], dur: d }); a += d; }); }
const TOTAL = SH[SH.length - 1].start + SH[SH.length - 1].dur;
const img = f => 'data:image/jpeg;base64,' + fs.readFileSync(f).toString('base64');
const WIDE = img('../../backgrounds/beach_tower_wide.jpg'), CLOSE = img('../../backgrounds/beach_tower_close.jpg');
// key moments (time inside the shot), shared with audio.py
const WAVE0 = 0.5, LAND0 = 1.5;      // S0: Max waves, the gull waves back; three more gulls land
const JUMP1 = 1.5;                   // S1: "Whoa!" Max jumps, the gull jumps too
const SPIN2 = 0.75;                  // S2: Zoe spins; the gulls spin one after another (0.14 s apart)
const TWEET3 = [0.25, 0.55];         // S3: the lifeguard's two whistle blasts
const TWEET4 = 0.35;                 // S4: a dozen tiny whistles (each gull 0.06 s after the last)
const STOMP5 = [0.3, 0.75];          // S5: he stomps twice; they stomp back 0.35 s later
const TONGUE6 = 0.5;                 // S6: Zoe's silly face; the gulls copy from +0.35
const BEAT = 60 / 120;               // dance tempo (S7-S9): 120 bpm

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
const POS = { ...R.POSES,
  hips: { torso: 0, head: 4, la: [-30, -110], ra: [30, 110], ll: [-6, 3], rl: [6, -3], crouch: 0 },
  dance1: { torso: -8, head: -10, la: [-150, -20], ra: [40, 100], ll: [-20, 30], rl: [8, -2], crouch: 8 },
  dance2: { torso: 8, head: 10, la: [-40, -100], ra: [150, 20], ll: [-8, 2], rl: [20, 30], crouch: 8 },
  ears: { torso: 0, head: -6, la: [-150, -150], ra: [150, 150], ll: [-6, 3], rl: [6, -3], crouch: 4 },
  silly: { torso: 0, head: 8, la: [-120, -150], ra: [120, 150], ll: [-12, 6], rl: [12, -6], crouch: 10 },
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
const dance = (T, ph = 0) => { const b = (T / BEAT + ph) % 2; return R.lerpPose(POS.dance1, POS.dance2, ease(b < 1 ? b : 2 - b)); };
const danceDy = (T, ph = 0) => -Math.abs(Math.sin(Math.PI * (T / BEAT + ph))) * 26;

// ---------- cast and places
const STY = { Z: { shirt: '#7c5cff', hair: 'pony' }, M: { shirt: '#ff8a1f' }, L: LG.style };
const SEED = { L: 0.4, M: 1.3, Z: 2.1 };
const GROUND = 1790, GY = 90, GS = 1.45; // ground line; gulls are placed 90 lower and drawn 1.45x
const HOME = { M: { x: 190, y: GROUND, s: 0.95, face: 1 }, Z: { x: 450, y: GROUND - 10, s: 0.95, face: 1 }, L: { x: 850, y: GROUND + 10, s: 1.05, face: -1 } };
function actor(who, st, T) {
  const talk = st.talk ?? talkOf(who, T); const s0 = sacc(T, SEED[who] * 3);
  const look = st.look ? [st.look[0] + s0[0], st.look[1] + s0[1]] : undefined;
  return R.draw({ t: T, blink: blinkAt(T, SEED[who]), style: st.style || STY[who], talk, vis: 0.5 + 0.5 * Math.sin(T * 21 + SEED[who] * 5),
    browUp: Math.max(0, talk - 0.65) * 30, shadow: 0, ...HOME[who], ...st, look, pose: idle(st.pose, T, SEED[who]) });
}
const shadowAt = (x, y, rx, o = 0.2) => `<ellipse cx="${x + 10}" cy="${y + 4}" rx="${rx}" ry="${rx * 0.17}" fill="#8a6a35" opacity="${o}"/>`;

// ---------- the seagulls. act: idle | wave | spin | whistle | stomp | point | tongue | dance | fly ; u = seconds into it
function gull(x, y, s, act, u, T, f = 1, seed = 0) {
  let wingL = 0, wingR = 0, dy = 0, sx = 1, body = 0, beakOpen = 0, extra = '', legs = 0;
  const bob = Math.sin(T * 3 + seed * 2) * 3;
  if (act === 'wave' && u >= 0) { wingR = -110 + Math.sin(u * 16) * 25 * clamp(u * 4); }
  if (act === 'spin' && u >= 0) { const p = clamp(u / 0.5); sx = Math.cos(p * Math.PI * 2); dy = -Math.sin(Math.PI * p) * 50; wingL = wingR = -50 * Math.sin(Math.PI * p); }
  if (act === 'stomp' && u >= 0) { const k = u % 0.45; dy = k < 0.2 ? -Math.sin(Math.PI * k / 0.2) * 34 : 0; wingL = wingR = -30; legs = k < 0.2 ? 1 : 0; }
  if (act === 'point' && u >= 0) { wingR = -70 * clamp(u * 5); }
  if (act === 'whistle' && u >= 0) { beakOpen = 0; body = Math.sin(u * 30) * 3; wingL = wingR = -20;
    extra = `<rect x="34" y="-92" width="26" height="14" rx="5" fill="#c7cfd6" stroke="${K}" stroke-width="4"/>` + (Math.sin(u * 9) > -0.3 ? `<path d="M70 -96 l16 -8 M72 -86 h18 M70 -76 l16 8" stroke="${K}" stroke-width="4" stroke-linecap="round"/>` : ''); }
  if (act === 'tongue' && u >= 0) { beakOpen = 1; extra = `<path transform="rotate(${Math.sin(T * 14) * 12} 46 -80)" d="M38 -80 q8 26 16 0" fill="#ff6f86" stroke="${K}" stroke-width="4"/>`; }
  if (act === 'dance') { const b = (T / BEAT + seed * 0.5) % 2, e = ease(b < 1 ? b : 2 - b); wingL = -100 * e - 10; wingR = -100 * (1 - e) - 10; dy = -Math.abs(Math.sin(Math.PI * (T / BEAT + seed * 0.5))) * 26; body = (e - 0.5) * 16; }
  if (act === 'fly' && u >= 0) { const fl = Math.sin(T * 22 + seed) ; wingL = wingR = -60 + fl * 60; }
  const legY = 0, wing = (side, a) => `<g transform="translate(${side * 30},-60) rotate(${side * a})"><path d="M0 0 Q${side * 70} 10 ${side * 82} 46 Q${side * 40} 40 0 22Z" fill="#d7dde3" stroke="${K}" stroke-width="6" stroke-linejoin="round"/><path d="M${side * 60} 30 L${side * 82} 46 L${side * 52} 40Z" fill="#2a2e33"/></g>`;
  const beak = beakOpen ? `<path d="M30 -88 l34 -8 l-30 10Z M30 -78 l30 8 l-30 -2Z" fill="#ffc83a" stroke="${K}" stroke-width="5" stroke-linejoin="round"/>` : `<path d="M30 -88 L68 -82 Q62 -74 30 -76Z" fill="#ffc83a" stroke="${K}" stroke-width="5" stroke-linejoin="round"/><circle cx="60" cy="-80" r="4" fill="#e8393b"/>`;
  const leg = (dx, lift) => `<path d="M${dx} -14 L${dx} ${legY - lift}" stroke="${K}" stroke-width="11" stroke-linecap="round"/><path d="M${dx} -14 L${dx} ${legY - lift}" stroke="#ff9a3a" stroke-width="5" stroke-linecap="round"/><path d="M${dx - 12} ${legY - lift} h26" stroke="${K}" stroke-width="10" stroke-linecap="round"/><path d="M${dx - 12} ${legY - lift} h26" stroke="#ff9a3a" stroke-width="5" stroke-linecap="round"/>`;
  const g = `${act === 'fly' ? '' : leg(-12, 0) + leg(12, legs * 10)}${wing(-1, wingL)}
    <ellipse cx="0" cy="-48" rx="46" ry="38" fill="#fff" stroke="${K}" stroke-width="7"/><path d="M-40 -40 L-72 -30 L-44 -22Z" fill="#2a2e33" stroke="${K}" stroke-width="5" stroke-linejoin="round"/>
    <circle cx="16" cy="-86" r="30" fill="#fff" stroke="${K}" stroke-width="7"/>${beak}<circle cx="24" cy="-94" r="6.5" fill="${K}"/><circle cx="26" cy="-96" r="2.2" fill="#fff"/>
    <path d="M14 -106 q10 -6 20 2" stroke="${K}" stroke-width="4" fill="none" opacity="${act === 'stomp' || act === 'point' ? 1 : 0}"/>${extra}${wing(1, wingR)}`;
  return `<g transform="translate(${x},${y + dy + bob * (act === 'idle' ? 1 : 0)}) scale(${s * f * sx},${s}) rotate(${body})">${g}</g>`;
}
const gullShadow = (x, y, s, h = 0) => `<ellipse cx="${x}" cy="${y + 2}" rx="${44 * s * (1 - h / 400)}" ry="${8 * s}" fill="#8a6a35" opacity=".22"/>`;
const notes = (x, y, u) => u <= 0 || u >= 1 ? '' : [0, 1, 2].map(k => `<g transform="translate(${x - 60 + k * 60 + Math.sin(u * 8 + k) * 14},${y - 120 * u - k * 30}) scale(${1.3 * (1 - u * 0.5)})" opacity="${1 - u}"><path d="M0 0 v-30 l20 -6 v26" stroke="${K}" stroke-width="5" fill="none"/><ellipse cx="-6" cy="2" rx="9" ry="7" fill="${K}"/><ellipse cx="14" cy="-8" rx="9" ry="7" fill="${K}"/></g>`).join('');
const tweet = (x, y, u, s = 1) => u <= 0 || u >= 1 ? '' : `<g transform="translate(${x},${y}) scale(${s * (0.6 + 0.6 * eout(u))})" opacity="${1 - u}"><path d="M10 -20 l30 -16 M14 0 h36 M10 20 l30 16" stroke="${K}" stroke-width="9" stroke-linecap="round"/><path d="M10 -20 l30 -16 M14 0 h36 M10 20 l30 16" stroke="#fff" stroke-width="4" stroke-linecap="round"/></g>`;
const dust = (x, y, u) => u <= 0 || u >= 1 ? '' : [0, 1, 2, 3, 4].map(k => { const d = (k - 2) / 2; return `<circle cx="${x + d * 70 * eout(u)}" cy="${y - 10 - 20 * u}" r="${(12 + 8 * hash(k)) * (0.5 + u)}" fill="#f4e2b8" stroke="${K}" stroke-width="3" opacity="${(1 - u) * 0.9}"/>`; }).join('');
const confetti = (T, o) => o <= 0 ? '' : Array.from({ length: 26 }, (_, k) => { const x = (hash(k) * 1300 + T * 40 * (hash(k + 3) - 0.5)) % 1200 - 60, y = ((hash(k + 7) * 2000 + T * (180 + 120 * hash(k + 1))) % 2100) - 100;
  return `<rect x="${x}" y="${y}" width="16" height="9" fill="${['#ff6f86', '#ffd23b', '#5cd16a', '#6fb7ff', '#c9b3ff'][k % 5]}" transform="rotate(${T * 300 * (hash(k + 5) - 0.5) + k * 40} ${x} ${y})" opacity="${o}"/>`; }).join('');

// gull line-ups: [x, y, scale, delay]
const FLOCK = [[640, 1560, 0.9, 0], [740, 1610, 1.0, 1], [560, 1640, 1.05, 2], [880, 1660, 1.1, 3], [990, 1600, 0.95, 4], [470, 1580, 0.85, 5]];
const ROW = [[560, 1650, 0.95], [660, 1640, 0.92], [760, 1630, 0.9], [860, 1620, 0.87], [960, 1610, 0.84]];

// ---------- shots
const P = n => POS[n];
function shot(i, t, T) {
  const ch = { fx: [], gulls: [] }; let cam;
  ch.M = { pose: P('stand'), fx: R.FACES.happy, look: [0.6, 0] };
  ch.Z = { pose: P('stand'), fx: R.FACES.happy, look: [0.6, 0] };
  ch.L = null;
  switch (i) {
    case 0: { // hook: Max waves at a gull; it waves back. Then three more swoop down and land, all waving
      ch.M = { pose: poseLag([[0, 'stand'], [WAVE0, 'wave'], [2.3, 'shock']], t), fx: faceAt([[0, 'grin'], [WAVE0 + 0.6, 'shock'], [2.3, 'laugh']], t), look: [0.9, 0.1], hands: { r: 'open' } };
      ch.Z = { pose: poseLag([[0, 'stand'], [1.0, 'point']], t), fx: faceAt([[0, 'curious'], [1.1, 'shock']], t), look: [0.8, 0] };
      ch.gulls.push({ x: 640, y: 1640, s: 1.05, act: 'wave', u: t - WAVE0 - 0.4 });
      [[780, 1600], [900, 1650], [540, 1590]].forEach(([x, y], k) => { const a = LAND0 + k * 0.15, fl = clamp((t - a + 0.6) / 0.6);
        if (fl <= 0) return; const p = L2([x + 300, y - 700], [x, y], eout(fl)); ch.gulls.push({ x: p[0], y: p[1], s: 0.95, act: fl < 1 ? 'fly' : 'wave', u: fl < 1 ? 0 : t - a - 0.2, f: -1, h: (1 - fl) * 300 }); });
      cam = { z: track([[0, 1.18], [1.2, 1.12], [3.0, 1.0]], t), c: track([[0, [420, 1360]], [1.2, [440, 1340]], [3.0, [540, 1250]]], t) };
      break;
    }
    case 1: { // "Hi, birdie! Whoa, it waved back!" close two-shot; Max hops in surprise, the gull hops too
      const hop = t > JUMP1 ? Math.sin(Math.PI * prog(t, JUMP1, JUMP1 + 0.45)) * 60 : 0;
      ch.M = { x: 330, y: GROUND - hop, pose: gest(poseLag([[0, 'wave'], [JUMP1, 'shock'], [JUMP1 + 0.5, 'cheer']], t), talkOf('M', T), T, null), fx: faceAt([[0, 'grin'], [JUMP1, 'shock'], [JUMP1 + 0.5, 'laugh']], t), look: [0.9, 0.2], hands: { r: 'open' } };
      ch.Z = null;
      const gh = t > JUMP1 + 0.35 ? Math.sin(Math.PI * prog(t, JUMP1 + 0.35, JUMP1 + 0.8)) * 60 : 0;
      ch.gulls.push({ x: 700, y: 1660 - gh, s: 1.05, act: t < JUMP1 ? 'wave' : 'idle', u: t, f: -1, h: gh });
      cam = { z: track([[0, 1.3], [2.8, 1.38]], t), c: track([[0, [500, 1360]], [2.8, [510, 1350]]], t) };
      break;
    }
    case 2: { // "Watch this! Spin!" Zoe spins; the row of gulls spins one after another, like a wave
      const sp = prog(t, SPIN2, SPIN2 + 0.5);
      ch.Z = { x: 300, pose: gest(poseLag([[0, 'stand'], [SPIN2 - 0.2, 'cheer']], t), talkOf('Z', T) * 0.4, T, null), fx: faceAt([[0, 'grin'], [SPIN2 + 0.5, 'laugh']], t), look: [0.8, 0], sx: Math.cos(sp * Math.PI * 2) * (sp > 0 && sp < 1 ? 1 : 1), y: GROUND - 10 - Math.sin(Math.PI * sp) * 40 };
      ch.M = { x: 110, pose: poseLag([[0, 'stand'], [1.6, 'point']], t), fx: faceAt([[0, 'happy'], [1.6, 'shock']], t), look: [0.9, 0] };
      ROW.forEach(([x, y, s], k) => ch.gulls.push({ x, y, s, act: 'spin', u: t - SPIN2 - 0.35 - k * 0.14, f: -1 }));
      cam = { z: track([[0, 1.05], [2.6, 1.0]], t), c: track([[0, [520, 1340]], [2.6, [540, 1320]]], t) };
      break;
    }
    case 3: { // "Hey kids! Stay out of the big waves!" the lifeguard strides in, two whistle blasts, points at the sea
      const walk = ease(prog(t, 0, 0.5));
      ch.L = { x: lerp(1000, HOME.L.x, walk), pose: gest(poseLag([[0, 'stand'], [TWEET3[0] - 0.1, 'holdc'], [0.9, 'point']], t), talkOf('L', T) * 0.5, T, 'la'), fx: faceAt([[0, 'stern']], t), look: [-0.8, 0], whistle: t < 0.9, hands: { r: 'point' } };
      ch.M = { pose: poseLag([[0, 'stand'], [TWEET3[0], 'hands_head']], t), fx: faceAt([[0, 'happy'], [TWEET3[0], 'shock']], t), look: [0.9, 0] };
      ch.Z = { pose: poseLag([[0, 'stand'], [TWEET3[0], 'shock']], t), fx: faceAt([[0, 'happy'], [TWEET3[0], 'shock']], t), look: [0.9, 0] };
      FLOCK.slice(0, 4).forEach(([x, y, s], k) => ch.gulls.push({ x: x - 160, y: y + 90, s: s * 0.9, act: 'idle', u: 0, f: -1, seed: k }));
      cam = { z: track([[0, 1.0], [3.0, 1.06]], t), c: track([[0, [560, 1280]], [3.0, [580, 1260]]], t) };
      break;
    }
    case 4: { // "But then... the seagulls copied HIM!" a dozen whistles and pointing wings; he covers his ears
      ch.L = { x: HOME.L.x + 40, pose: poseLag([[0, 'point'], [TWEET4 + 0.4, 'ears']], t), fx: faceAt([[0, 'stern'], [TWEET4 + 0.4, 'shock']], t), look: [-0.6, 0.2] };
      ch.M = { pose: poseLag([[0, 'stand'], [TWEET4 + 0.6, 'belly']], t), fx: faceAt([[0, 'curious'], [TWEET4 + 0.6, 'laugh']], t), look: [0.9, 0.2] };
      ch.Z = { pose: poseLag([[0, 'stand'], [TWEET4 + 0.5, 'hands_head']], t), fx: faceAt([[0, 'curious'], [TWEET4 + 0.5, 'laugh']], t), look: [0.9, 0.2] };
      FLOCK.forEach(([x, y, s], k) => { const a = TWEET4 + k * 0.06, alt = k % 2; ch.gulls.push({ x: x - 120, y: y + 90, s: s * 0.85, act: alt && t > a + 0.9 ? 'point' : 'whistle', u: t - a - (alt && t > a + 0.9 ? 0.9 : 0), f: -1 });
        if (!alt || t < a + 0.9) ch.fx.push(tweet(x - 120 - 78 * s * 0.85, y + 90 - 76 * s * 0.85, ((t - a) % 0.5) / 0.5 * (t > a ? 1 : 0), 0.55)); });
      cam = { z: track([[0, 1.0], [0.3, 1.0], [3.0, 1.12]], t, eout), c: track([[0, [560, 1300]], [3.0, [600, 1330]]], t) };
      break;
    }
    case 5: { // "Hey! Stop copying me!" he stomps and points; the gulls stomp and point right back
      const st = STOMP5.some(s => t > s && t < s + 0.2);
      ch.L = { x: HOME.L.x - 60, y: GROUND + 10 - (st ? 20 : 0), pose: gest(poseLag([[0, 'fists'], [STOMP5[0], 'stomp'], [STOMP5[1] + 0.3, 'point']], t), talkOf('L', T) * 0.5, T, null), fx: faceAt([[0, 'angry'], [1.7, 'shock']], t), look: [-0.9, 0.3], hands: { r: 'point' } };
      for (const s of STOMP5) { ch.fx.push(dust(HOME.L.x - 60, GROUND + 14, prog(t, s, s + 0.5))); }
      ch.Z = null; ch.M = null;
      [[250, 1640, 1.05], [400, 1680, 1.15], [120, 1690, 1.0]].forEach(([x, y, s], k) => { const a = STOMP5[0] + 0.35 + k * 0.05;
        ch.gulls.push({ x, y, s, act: t < STOMP5[1] + 0.6 ? 'stomp' : 'point', u: t < STOMP5[1] + 0.6 ? t - a : t - STOMP5[1] - 0.6, f: 1, seed: k });
        if (t > a) ch.fx.push(dust(x, y + GY + 4, prog((t - a) % 0.45, 0, 0.4) * (t - a < 1 ? 1 : 0))); });
      cam = { z: track([[0, 1.12], [2.6, 1.18]], t), c: track([[0, [520, 1340]], [2.6, [520, 1330]]], t) };
      break;
    }
    case 6: { // "Copy THIS!" Zoe pulls a silly face (tongue out, wiggling); every gull sticks its tongue out
      const tg = eout(prog(t, TONGUE6, TONGUE6 + 0.25));
      ch.Z = { x: 360, pose: gest(poseLag([[0, 'hips'], [TONGUE6, 'silly']], t), talkOf('Z', T) * 0.4, T, null), fx: faceAt([[0, 'grin'], [TONGUE6, 'laugh']], t), look: [0.6, 0.1], tongue: tg, hands: { l: 'open', r: 'open' }, talk: t > TONGUE6 ? 0 : undefined,
        ...(t > TONGUE6 ? { ik: { l: [360 - 150 + Math.sin(T * 18) * 8, GROUND - 10 - 400], r: [360 + 150 - Math.sin(T * 18) * 8, GROUND - 10 - 400] } } : {}) };
      ch.M = null; ch.L = null;
      [[640, 1640, 1.05], [800, 1610, 0.95], [940, 1660, 1.1]].forEach(([x, y, s], k) => ch.gulls.push({ x, y, s, act: t > TONGUE6 + 0.35 + k * 0.1 ? 'tongue' : 'idle', u: 0, f: -1, seed: k }));
      cam = { z: track([[0, 1.15], [TONGUE6, 1.15], [TONGUE6 + 0.3, 1.32], [2.6, 1.34]], t, eout), c: track([[0, [560, 1330]], [TONGUE6, [560, 1330]], [TONGUE6 + 0.3, [520, 1270]], [2.6, [520, 1270]]], t, eout) };
      break;
    }
    case 7: { // "Everybody, dance!" Max starts it; Zoe and the whole flock join in, on the beat
      const go = 0.5;
      ch.M = { pose: t < go ? gest(P('cheer'), talkOf('M', T), T, null) : dance(T), y: GROUND + (t < go ? 0 : danceDy(T)), fx: R.FACES.laugh, look: [0.5, 0.1] };
      ch.Z = { pose: t < go + 0.3 ? P('cheer') : dance(T, 0.5), y: GROUND - 10 + (t < go + 0.3 ? 0 : danceDy(T, 0.5)), fx: R.FACES.laugh, look: [0.6, 0.1] };
      FLOCK.forEach(([x, y, s], k) => ch.gulls.push({ x: x + 40, y: y + 60, s: s * 0.9, act: t > go + 0.3 + k * 0.1 ? 'dance' : 'idle', u: 0, f: -1, seed: k }));
      ch.fx.push(notes(540, 1000, prog(t, go, go + 1.4)), notes(380, 1050, prog(t, go + 1.2, go + 2.6)));
      cam = { z: track([[0, 1.1], [3.2, 1.0]], t), c: track([[0, [430, 1330]], [3.2, [540, 1300]]], t) };
      break;
    }
    case 8: { // "And the lifeguard couldn't stop dancing either!" he tries to look stern... his feet start tapping... he dances
      const give = 1.4;
      ch.L = { x: HOME.L.x - 40, y: GROUND + 10 + (t > give ? danceDy(T, 0.2) : 0), pose: t < give ? poseLag([[0, 'fists'], [0.7, 'hips']], t) : dance(T, 0.2), fx: faceAt([[0, 'stern'], [0.8, 'sheepish'], [give, 'laugh']], t), look: [-0.5, 0], sparkle: t > give + 0.2 ? 1 : 0 };
      ch.L.pose = t > 0.7 && t < give ? { ...ch.L.pose, ll: [ch.L.pose.ll[0] + Math.sin(T * 12) * 10, ch.L.pose.ll[1]], head: ch.L.pose.head + Math.sin(T * 6) * 4 } : ch.L.pose;
      ch.M = { pose: dance(T), y: GROUND + danceDy(T), fx: R.FACES.laugh, look: [0.8, 0] };
      ch.Z = { pose: dance(T, 0.5), y: GROUND - 10 + danceDy(T, 0.5), fx: R.FACES.laugh, look: [0.8, 0] };
      FLOCK.slice(0, 4).forEach(([x, y, s], k) => ch.gulls.push({ x: x - 100 + k * 30, y: y + 110, s: s * 0.8, act: 'dance', u: 0, f: -1, seed: k }));
      ch.fx.push(confetti(T, prog(t, give, give + 0.3)), notes(HOME.L.x - 40, 980, prog(t, give, give + 1.3)));
      cam = { z: track([[0, 1.25], [give, 1.25], [give + 0.4, 1.0], [3.2, 1.0]], t, eout), c: track([[0, [760, 1240]], [give, [760, 1240]], [give + 0.4, [560, 1280]], [3.2, [560, 1280]]], t, eout) };
      break;
    }
    case 9: { // Zoe to us; behind her the dance party goes on; the front gull copies her pointing at the viewer
      ch.Z = { x: 470, pose: gest(poseLag([[0, 'dance1'], [0.5, 'explain'], [1.6, 'point']], t), talkOf('Z', T) * 0.5, T, 'la'), fx: faceAt([[0, 'laugh'], [0.5, 'grin']], t), look: t < 0.5 ? [0.5, 0] : [0.05, 0.15], hands: { r: t > 1.6 ? 'point' : 'open' }, s: 1.05 };
      ch.M = { x: 200, pose: dance(T), y: GROUND + danceDy(T), fx: R.FACES.laugh, look: [0.8, 0] };
      ch.L = { x: 860, pose: dance(T, 0.2), y: GROUND + 10 + danceDy(T, 0.2), fx: R.FACES.laugh, look: [-0.8, 0], sparkle: 1 };
      ch.gulls.push({ x: 680, y: 1760, s: 1.1, act: t > 1.95 ? 'point' : 'dance', u: t - 1.95, f: -1, seed: 1 });
      [[330, 1600, 0.8], [1000, 1610, 0.8]].forEach(([x, y, s], k) => ch.gulls.push({ x, y, s, act: 'dance', u: 0, f: k ? -1 : 1, seed: k + 2 }));
      ch.fx.push(confetti(T, 0.8));
      cam = { z: track([[0, 1.0], [3.4, 1.08]], t), c: track([[0, [540, 1280]], [3.4, [540, 1320]]], t) };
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
  const lower = cm => ({ ...cm, z: cm.z * 1.1, c: [cm.c[0], cm.c[1] + 150] });
  s.cam = fit(lower(s.cam)); const c = { ...s.cam };
  c.c = [c.c[0] + Math.sin(T * 0.7) * 3, c.c[1] + Math.sin(T * 0.9) * 2.5];
  const n = fit(lower(shot(i, Math.min(t + 1 / 30, SH[i].dur - 0.001), T + 1 / 30).cam));
  const vx = (n.c[0] - s.cam.c[0]) * c.z, vy = (n.c[1] - s.cam.c[1]) * c.z, vz = (n.z - s.cam.z) * 260;
  const mb = Math.min(9, Math.hypot(vx, vy, vz) * 0.3);
  const mbF = mb > 2 ? `<filter id="mb" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="${Math.abs(vx) > Math.abs(vy) ? mb : mb * 0.15} ${Math.abs(vy) >= Math.abs(vx) ? mb : mb * 0.15}"/></filter>` : '';
  const closeO = clamp((c.z - 1.12) / 0.15);
  const bg = `<image href="${WIDE}" x="-70" y="-124" width="1220" height="2168" preserveAspectRatio="none"/>${closeO > 0 ? `<image href="${CLOSE}" x="-70" y="-124" width="1220" height="2168" preserveAspectRatio="none" opacity="${closeO * 0.5}"/>` : ''}`;
  // the sea's waves glint (a few moving white strokes along the shoreline)
  let w = Array.from({ length: 7 }, (_, k) => { const x = ((k * 190 + T * 30) % 1300) - 100, y = 800 + (k % 3) * 22; return `<path d="M${x} ${y} q20 -8 40 0 q20 8 40 0" stroke="#fff" stroke-width="5" fill="none" opacity="${0.35 + 0.3 * Math.sin(T * 2 + k)}"/>`; }).join('');
  // shadows first, then the people sorted back to front with the gulls
  const items = [];
  for (const g of ch.gulls) { const gy = g.y + GY, gs = g.s * GS; w += gullShadow(g.x, gy + (g.h || 0), gs, g.h || 0); items.push({ y: gy + (g.h || 0), svg: gull(g.x, gy, gs, g.act, g.u ?? 0, T, g.f ?? 1, g.seed ?? 0) }); }
  const drawn = {};
  for (const who of ['L', 'Z', 'M']) {
    const a = ch[who]; if (!a) continue;
    const st = { ...a, face: a.face ?? HOME[who].face };
    const x = st.x ?? HOME[who].x, sc = st.s ?? HOME[who].s;
    w += shadowAt(x, HOME[who].y, 80 * sc);
    drawn[who] = actor(who, st, T);
    let svg = drawn[who].svg;
    if (who === 'L' && a.whistle) { const m = drawn.L.mouth || drawn.L.head; svg += `<rect x="${m[0] - 34}" y="${m[1] - 6}" width="34" height="18" rx="6" fill="#c7cfd6" stroke="${K}" stroke-width="5"/>`; }
    items.push({ y: (st.y ?? HOME[who].y) + 1, svg });
  }
  // whistle blasts come out of his mouth
  let tw = '';
  if (i === 3 && drawn.L) { const m = drawn.L.mouth || drawn.L.head; tw = TWEET3.map(b => `<g transform="translate(${2 * (m[0] - 50)},0) scale(-1,1)">${tweet(m[0] - 50, m[1], prog(t, b, b + 0.35), 1.1)}</g>`).join(''); }
  items.sort((a, b) => a.y - b.y);
  w += items.map(o => o.svg).join('') + tw;
  for (const e of ch.fx) if (typeof e === 'string') w += e;
  const sh = c.sh ? `translate(${Math.sin(T * 71) * c.sh},${Math.cos(T * 53) * c.sh})` : '';
  const defs = `<defs>${mbF}<radialGradient id="vig" cx="50%" cy="48%" r="75%"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#3b2a10" stop-opacity=".25"/></radialGradient></defs>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${defs}<rect width="1080" height="1920" fill="#9fd3f0"/>
    <g ${mbF ? 'filter="url(#mb)"' : ''}><g transform="${sh} translate(540,960) scale(${c.z}) translate(${-c.c[0]},${-c.c[1]})">${bg}${w}</g></g>
    <rect width="1080" height="1920" fill="#ffe2a0" opacity=".06"/><rect width="1080" height="1920" fill="url(#vig)"/>
    ${hook(T)}${caption(T)}${transition(T)}</svg>`;
}
function transition(T) { for (let k = 1; k < SH.length; k++) { const d = T - SH[k].start; if (d >= 0 && d < 0.07) return `<rect width="1080" height="1920" fill="#000" opacity="${0.25 * (1 - d / 0.07)}"/>`; } return ''; }
function hook(T) {
  if (T > SH[0].start + 2.95) return '';
  const words = LINES[0][1].split(' '), v = VO[0], st = SH[0].vo; let o = '';
  const rows = [words.slice(0, 2), words.slice(2, 4), words.slice(4)];
  let idx = 0;
  rows.forEach((row, r) => { let spans = ''; row.forEach(wd => { const at = st + idx / words.length * v; const a = clamp((T - at) / 0.12);
      spans += `<tspan opacity="${a}" fill="${/seagulls|EVERYTHING/.test(wd) ? '#ffd23b' : '#fff'}">${wd} </tspan>`; idx++; });
    const size = r === 1 ? 100 : 84;
    o += `<text x="540" y="${250 + r * 108}" font-family="Luckiest Guy" font-size="${size}" text-anchor="middle" stroke="#1d2b3a" stroke-width="16" paint-order="stroke" stroke-linejoin="round">${spans}</text>`; });
  const fade = 1 - clamp((T - SH[0].start - 2.55) / 0.4);
  return `<g opacity="${fade}">${o}</g>`;
}
const COL = { L: '#ff8a7a', M: '#ffb04a', Z: '#c9b3ff', N: '#9df07a' };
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
