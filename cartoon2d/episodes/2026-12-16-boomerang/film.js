// "What if everything you threw came back to you?" Snowy park. Snowballs, a paper plane and even
// Grandpa's candy wrapper boomerang back... until Max throws one so high it "never comes back".
const fs = require('fs');
const R = require('../../lib/rig2.js');
const K = R.K;
const LINES = JSON.parse(fs.readFileSync('lines.json', 'utf8'));
const AMP = JSON.parse(fs.readFileSync('amp.json', 'utf8'));
const VO = AMP.map(a => a.length / 30);
const DUR = [3.4, 3.0, 2.6, 3.6, 3.8, 1.6, 3.6, 2.6, 3.0, 3.4];
const OFF = [0.25, 0.35, 0.55, 0.2, 0.25, 0.5, 0.25, 0.7, 0.25, 0.15];
const SH = []; { let a = 0; DUR.forEach((d, i) => { SH.push({ start: a, vo: a + OFF[i], dur: d }); a += d; }); }
const TOTAL = SH[SH.length - 1].start + SH[SH.length - 1].dur;
const t0 = i => SH[i].start;
const img = f => 'data:image/jpeg;base64,' + fs.readFileSync(f).toString('base64');
const WIDE = img('../../backgrounds/snow_park_wide.jpg'), CLOSE = img('../../backgrounds/snow_park_close.jpg');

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
const waveArm = (P, T) => ({ ...P, ra: [P.ra[0] + Math.sin(T * 11) * 12, P.ra[1] + Math.sin(T * 11) * 30] });


// ---------- cast
const STY = {
  Z: { shirt: '#5cc46a', hair: 'pony', scarf: '#ff6f91' },
  M: { shirt: '#ff8a1f', scarf: '#3f7fe0' },
  V: { shirt: '#7b5cc4', hair: 'bald', stache: 1, glasses: 1, scarf: '#e9b23a' },
};
const SEED = { V: 0.4, M: 1.3, Z: 2.1 };
const HOME = { Z: { x: 290, y: 1400, s: 0.9, face: 1 }, M: { x: 780, y: 1405, s: 0.92, face: -1 }, V: { x: 540, y: 1300, s: 1.0, face: -1 } };
function actor(who, st, T) {
  const talk = st.talk ?? talkOf(who, T); const s0 = sacc(T, SEED[who] * 3);
  const look = st.look ? [st.look[0] + s0[0], st.look[1] + s0[1]] : undefined;
  return R.draw({ t: T, blink: blinkAt(T, SEED[who]), style: STY[who], talk, vis: 0.5 + 0.5 * Math.sin(T * 21 + SEED[who] * 5),
    browUp: Math.max(0, talk - 0.65) * 30, shadow: 0, ...HOME[who], ...st, look, pose: idle(st.pose, T, SEED[who]) });
}

// ---------- props
function snowball(p, r = 26, o = 1) {
  return `<g transform="translate(${p[0]},${p[1]})" opacity="${o}"><circle r="${r}" fill="#fbfdff" stroke="${K}" stroke-width="${Math.max(3, r * 0.2)}"/>
    <path d="M${-r * 0.55} ${r * 0.5} A${r * 0.8} ${r * 0.8} 0 0 0 ${r * 0.75} ${-r * 0.2}" stroke="#bcd6f2" stroke-width="${r * 0.28}" fill="none" stroke-linecap="round"/>
    <circle cx="${-r * 0.35}" cy="${-r * 0.35}" r="${r * 0.18}" fill="#fff"/></g>`;
}
function plane(p, ang, s = 1) {
  return `<g transform="translate(${p[0]},${p[1]}) rotate(${ang}) scale(${s})"><path d="M60 0 L-46 -30 L-26 0 L-46 30Z" fill="#fff" stroke="${K}" stroke-width="6" stroke-linejoin="round"/>
    <path d="M60 0 L-26 0 L-40 16Z" fill="#d9e6f5" stroke="${K}" stroke-width="5" stroke-linejoin="round"/></g>`;
}
function wrapper(p, s = 1, rot = 0) {
  return `<g transform="translate(${p[0]},${p[1]}) rotate(${rot}) scale(${s})"><path d="M-22 -14 L-34 -24 L-30 0 L-34 24 L-22 14 L22 14 L34 24 L30 0 L34 -24 L22 -14Z" fill="#ff5a6e" stroke="${K}" stroke-width="5" stroke-linejoin="round"/>
    <rect x="-14" y="-9" width="28" height="18" rx="4" fill="#ffe36b"/></g>`;
}
const star = (x, y, s, o = 1, c = '#fffbe0') => `<path transform="translate(${x},${y}) scale(${s})" d="M0 -12 L3 -3 L12 0 L3 3 L0 12 L-3 3 L-12 0 L-3 -3Z" fill="${c}" opacity="${o}" stroke="${K}" stroke-width="${o > 0.3 ? 1.5 : 0}"/>`;
function burst(p, u, s = 1) { if (u < 0 || u > 1) return ''; let o = '';
  for (let k = 0; k < 10; k++) { const a = k / 10 * 6.28 + 0.3; const d = 80 * s * eout(u);
    o += `<circle cx="${p[0] + Math.cos(a) * d}" cy="${p[1] + Math.sin(a) * d * 0.8 + 60 * u * u * s}" r="${(14 - 9 * u) * s}" fill="#fff" stroke="${K}" stroke-width="3" opacity="${1 - u * u}"/>`; }
  return o; }
// snow stuck on a face (o = how much is left)
function snowFace(d, o) { if (o <= 0) return ''; const h = d.head, r = d.hr;
  return `<g opacity="${clamp(o * 1.4)}">${[[-0.2, -0.1, 0.55], [0.3, 0.05, 0.45], [-0.05, 0.35, 0.5], [0.4, -0.35, 0.3], [-0.5, 0.25, 0.32]].map(([x, y, rr]) =>
    `<circle cx="${h[0] + x * r}" cy="${h[1] + y * r}" r="${rr * r * (0.6 + 0.4 * o)}" fill="#fbfdff" stroke="${K}" stroke-width="5"/>`).join('')}
    <circle cx="${h[0] - 0.05 * r}" cy="${h[1] + 0.05 * r}" r="${0.62 * r * (0.6 + 0.4 * o)}" fill="#fbfdff"/></g>`; }
// little clouds of breath in the cold
function breath(d, f, talk, T, seed) { if (talk < 0.25) return ''; let o = '';
  for (let k = 0; k < 2; k++) { const u = (T * 1.6 + k * 0.5 + seed) % 1; const p = [d.mouth[0] + f * (20 + 70 * u), d.mouth[1] - 10 - 30 * u];
    o += `<circle cx="${p[0]}" cy="${p[1]}" r="${(10 + 26 * u) * d.hr / 110}" fill="#fff" opacity="${0.45 * (1 - u) * Math.min(1, talk * 1.5)}"/>`; }
  return o; }
// a loop path: leaves a with velocity "up", swings out by D towards dir, comes back to b
function loopPath(a, b, u, D, H, dir) {
  const x = a[0] + dir * D * (1 - Math.cos(2 * Math.PI * u)) / 2 + (b[0] - a[0]) * u;
  const y = a[1] - H * Math.sin(2 * Math.PI * u) * 0.5 - H * Math.sin(Math.PI * u) * 0.6 + (b[1] - a[1]) * u;
  return [x, y];
}
const shadowAt = (x, y, rx, o = 0.22) => `<ellipse cx="${x + 16}" cy="${y + 4}" rx="${rx}" ry="${rx * 0.17}" fill="#3a5a8c" opacity="${o}"/>`;

// ---------- shots
const P = n => R.POSES[n];
function shot(i, t, T) {
  const ch = {}; let cam, plate = false; const fx = [];  // fx: {z:'back'|'front', svg} or fn(drawn)
  ch.Z = { pose: P('stand'), fx: R.FACES.happy, look: [0.6, 0] };
  ch.M = { pose: P('stand'), fx: R.FACES.happy, look: [0.6, 0] };
  switch (i) {
    case 0: { // hook: Max throws a snowball. It loops round... and comes straight back to his hand.
      const rel = 0.55, back_ = 1.95;
      ch.M = { pose: poseLag([[0, 'windup'], [rel - 0.12, 'throw'], [back_ - 0.35, 'offer'], [back_ + 0.05, 'holdc']], t), fx: faceAt([[0, 'grin'], [1.1, 'curious'], [back_, 'shock']], t),
        look: t < rel ? [-0.8, -0.2] : t < back_ ? [-0.6, -0.9] : [0.3, 0.6], hands: { r: t > rel && t < back_ ? 'open' : 'mitt' }, talk: 0 };
      ch.Z = { pose: poseLag([[0, 'stand'], [1.3, 'point_up'], [2.2, 'shock']], t), fx: faceAt([[0, 'happy'], [1.2, 'curious'], [2.1, 'shock']], t), look: t < 1.2 ? [0.8, -0.2] : t < 2.1 ? [0.6, -0.9] : [0.9, 0.1], hands: { r: 'point' } };
      ch.ball = { who: 'M', from: rel, to: back_, D: 380, H: 520, dir: -1, r: 26, home: 'M' };
      ch.heldBall = { M: t < rel || t >= back_ };
      cam = { z: track([[0, 1.02], [3.4, 1.12]], t), c: track([[0, [535, 1060]], [3.4, [540, 1110]]], t) };
      break;
    }
    case 1: { // Zoe scoops, packs, throws at Max... it loops back into her own face
      const rel = 1.55, hit = 2.55;
      ch.Z = { pose: gest(poseLag([[0, 'scoop'], [0.45, 'pack'], [1.2, 'windup'], [rel - 0.1, 'throw'], [hit, 'shock']], t), talkOf('Z', T) * 0.4, T, ''), fx: faceAt([[0, 'grin'], [0.4, 'smug'], [rel, 'grin'], [2.1, 'shock']], t),
        look: t < 2.0 ? [0.9, -0.1] : [0.5, -0.6], hands: { r: t > rel && t < hit ? 'open' : 'mitt' } };
      if (t > 0.45 && t < 1.2) ch.Z.ik = { l: [HOME.Z.x + 62, HOME.Z.y - 300], r: [HOME.Z.x + 92, HOME.Z.y - 300] };
      ch.M = { pose: poseLag([[0, 'stand'], [1.6, 'duck'], [2.35, 'stand']], t), fx: faceAt([[0, 'happy'], [1.0, 'curious'], [1.6, 'panic'], [2.35, 'curious'], [2.7, 'laugh']], t), look: t < 2.3 ? [-0.9, 0] : [-0.9, -0.3] };
      ch.ball = { who: 'Z', from: rel, to: hit, D: 460, H: 260, dir: 1, r: 24, home: 'Zface' };
      ch.heldBall = { Z: t > 0.5 && t < rel };
      ch.splat = { who: 'Z', at: hit };
      cam = { z: track([[0, 1.18], [hit, 1.24], [hit + 0.05, 1.32]], t), c: track([[0, [535, 1150]], [hit, [500, 1140]], [hit + 0.05, [430, 1120]]], t), sh: t > hit && t < hit + 0.18 ? 9 : 0 };
      break;
    }
    case 2: { // close on Zoe, face full of snow. "Hey! It came back!"
      const wipe = [0.15, 0.75];
      ch.Z = { pose: gest(poseLag([[0, 'shock'], [wipe[0], 'wipe'], [wipe[1], 'shout']], t), talkOf('Z', T), T, 'ra'), fx: faceAt([[0, 'shock'], [0.6, 'angry'], [1.6, 'shock']], t), look: [0.9, -0.1], hands: { l: 'open', r: 'open' } };
      if (t > wipe[0] && t < wipe[1] + 0.05) ch.Z.ik = { l: [HOME.Z.x + 20 + Math.sin(t * 30) * 40, HOME.Z.y - 470] };
      ch.snowLeft = { Z: 1 - prog(t, wipe[0], wipe[1]) * 0.75 };
      ch.M = { pose: poseLag([[0, 'belly']], t), fx: R.FACES.laugh, look: [-0.8, 0], y: HOME.M.y - Math.abs(Math.sin(t * 12)) * 6, talk: 0 };
      plate = true;
      cam = { z: track([[0, 1.95], [2.6, 2.05]], t), c: [310, 1050] };
      break;
    }
    case 3: { // Max: "Ha! Watch this!" — paper plane loops the loop and boinks his nose
      const rel = 1.05, hit = 2.75;
      ch.M = { pose: gest(poseLag([[0, 'holdc'], [0.75, 'windup'], [rel - 0.1, 'throw'], [1.6, 'cool'], [hit, 'shock']], t), talkOf('M', T) * 0.5, T, 'la'),
        fx: faceAt([[0, 'smug'], [1.2, 'grin'], [2.35, 'curious'], [hit, 'shock']], t), look: t < rel ? [-0.5, 0] : t < hit - 0.4 ? [-0.6, -0.8] : [-0.2, 0.0],
        squash: t > hit && t < hit + 0.3 ? 0.35 * Math.sin((t - hit) / 0.3 * Math.PI) : 0 };
      ch.Z = { pose: poseLag([[0, 'stand'], [1.4, 'point_up'], [hit + 0.1, 'belly']], t), fx: faceAt([[0, 'curious'], [hit + 0.1, 'laugh']], t), look: t < hit ? [0.5, -0.8] : [0.9, 0], hands: { r: 'point' } };
      ch.plane = { from: rel, to: hit };
      ch.stars = { who: 'M', at: hit };
      cam = { z: track([[0, 1.45], [rel, 1.4], [rel + 0.4, 1.12], [hit - 0.3, 1.12], [hit, 1.55]], t), c: track([[0, [700, 1060]], [rel, [690, 1060]], [rel + 0.4, [560, 900]], [hit - 0.3, [600, 960]], [hit, [740, 1030]]], t),
        sh: t > hit && t < hit + 0.15 ? 6 : 0 };
      break;
    }
    case 4: { // But then... Grandpa walks in: "Kids, things don't just come back." Tosses a wrapper away... it comes back.
      const arrive = 1.0, toss = 2.05, back_ = 3.45;
      const x = lerp(1010, HOME.V.x, ease(prog(t, 0, arrive)));
      let pose = poseLag([[0, 'holdc'], [arrive, 'explain'], [toss - 0.35, 'holdc'], [toss - 0.1, 'backhand'], [toss + 0.5, 'stand'], [back_ - 0.35, 'offer'], [back_, 'holdc']], t);
      if (t < arrive) pose = walk(pose, t * 1.3, 18);
      ch.V = { x, pose: gest(pose, talkOf('V', T) * 0.6, T, 'la'), fx: faceAt([[0, 'happy'], [0.4, 'smug'], [toss + 0.6, 'curious'], [back_, 'shock']], t),
        look: t < toss + 0.4 ? [0.9, 0] : t < back_ - 0.2 ? [0.6, -0.7] : [-0.2, 0.7], hands: { r: t > toss && t < back_ ? 'open' : 'mitt' } };
      ch.wrap = { from: toss, to: back_ };
      ch.Z = { pose: P('stand'), fx: faceAt([[0, 'curious'], [back_, 'shock']], t), look: [0.8, -0.3] };
      ch.M = { pose: poseLag([[0, 'stand'], [back_ + 0.05, 'shock']], t), fx: faceAt([[0, 'curious'], [back_, 'shock']], t), look: [-0.8, -0.3], hands: { l: 'open', r: 'open' } };
      cam = { z: track([[0, 1.12], [3.0, 1.2]], t), c: track([[0, [600, 1080]], [3.0, [560, 1060]]], t) };
      break;
    }
    case 5: { // close-up: Grandpa stares at the wrapper. "Huh?"
      const on = SH[5].vo - t0(5);
      ch.V = { pose: poseLag([[0, 'holdc'], [0.15, 'lick']], t), fx: faceAt([[0, 'curious'], [on, 'shock']], t), look: [0.4, 0.5], sweat: 1, hands: { r: 'mitt' } };
      ch.wrapHeld = true;
      plate = true;
      cam = { z: (t > on ? 2.45 : 2.2) + (t > on ? 0.14 * Math.exp(-(t - on) * 6) : 0), c: [560, 870], sh: t > on && t < on + 0.18 ? 6 : 0 };
      break;
    }
    case 6: { // Max: "Then I'll throw it so high, it never comes back!" — rockets a snowball into the sky
      const rel = 2.6;
      ch.M = { pose: gest(poseLag([[0, 'scoop'], [0.5, 'pack'], [1.0, 'fists'], [2.2, 'windup'], [rel - 0.08, 'throw_up']], t), talkOf('M', T) * 0.5, T, ''),
        fx: faceAt([[0, 'grin'], [0.6, 'angry'], [1.2, 'grin'], [rel, 'smug']], t), look: t < rel ? [-0.5, -0.1] : [0, -1], hands: { r: t > rel ? 'open' : 'mitt' } };
      if (t > 0.5 && t < 1.0) ch.M.ik = { l: [HOME.M.x - 95, HOME.M.y - 305], r: [HOME.M.x - 60, HOME.M.y - 305] };
      ch.heldBall = { M: t > 0.55 && t < rel };
      ch.up = { from: rel };
      ch.Z = { pose: poseLag([[0, 'stand'], [rel + 0.2, 'look_up']], t), fx: faceAt([[0, 'curious'], [rel + 0.2, 'shock']], t), look: t < rel ? [0.8, 0] : [0.3, -1] };
      const up = ease(prog(t, rel, 3.6));
      cam = { z: track([[0, 1.38], [rel, 1.44], [3.6, 1.15]], t), c: [lerp(690, 640, up), lerp(1100, 700, up)] };
      break;
    }
    case 7: { // everyone stares at the sky. Nothing. "Max... where did it go?"
      for (const w of ['Z', 'M']) ch[w] = { pose: poseLag([[0, 'look_up']], t), fx: R.FACES.curious, look: [w === 'Z' ? 0.3 : -0.3, -1] };
      ch.Z.pose = gest(ch.Z.pose, talkOf('Z', T) * 0.4, T, ''); ch.Z.look = t > 1.2 ? [0.9, -0.2] : [0.3, -1];
      ch.V = { pose: P('look_up'), fx: R.FACES.curious, look: [0, -1], wrapHand: true };
      cam = { z: track([[0, 1.0], [2.6, 1.06]], t), c: track([[0, [540, 1090]], [2.6, [540, 1110]]], t) };
      break;
    }
    case 8: { // "See? Gone forever." ...then a huge shadow spreads over them
      const dark = 1.35;
      ch.M = { pose: gest(poseLag([[0, 'shrug'], [1.0, 'cool'], [1.95, 'shock'], [2.5, 'look_up']], t), talkOf('M', T) * 0.5, T, 'la'), fx: faceAt([[0, 'smug'], [1.9, 'curious'], [2.5, 'panic']], t), look: t < 1.9 ? [-0.7, 0] : t < 2.5 ? [0, 1] : [0, -1] };
      ch.Z = { pose: poseLag([[0, 'stand'], [1.95, 'shock'], [2.5, 'look_up']], t), fx: faceAt([[0, 'stern'], [1.9, 'curious'], [2.5, 'panic']], t), look: t < 1.9 ? [0.8, 0] : t < 2.5 ? [0, 1] : [0, -1] };
      ch.V = { pose: poseLag([[0, 'stand'], [2.0, 'shock'], [2.55, 'look_up']], t), fx: faceAt([[0, 'curious'], [2.5, 'panic']], t), look: t < 2.0 ? [0.5, 0] : t < 2.55 ? [0, 1] : [0, -1], wrapHand: true };
      ch.bigShadow = ease(prog(t, dark, 3.0));
      cam = { z: track([[0, 1.08], [3.0, 1.18]], t), c: track([[0, [540, 1120]], [3.0, [540, 1150]]], t) };
      break;
    }
    case 9: { // "Run!" — the giant snowball lands. Three heads pop out of the snow.
      const land = 1.45;
      const run = ease(prog(t, 0.25, land));
      if (t < land) {
        ch.Z = { x: lerp(HOME.Z.x, 120, run), pose: walk(P('run'), t * 1.7, 30), fx: R.FACES.panic, look: [-0.8, -0.6], face: -1 };
        ch.M = { x: lerp(HOME.M.x, 960, run), pose: walk(P('run'), t * 1.7 + 1, 30), fx: R.FACES.panic, look: [0.8, -0.6], face: 1 };
        ch.V = { x: lerp(HOME.V.x, 650, run), pose: walk(P('run'), t * 1.5 + 2, 24), fx: R.FACES.panic, look: [0.6, -0.6], face: 1 };
      } else { // buried: only heads show above the mound
        const pop = k => back(prog(t, land + 0.55 + k * 0.22, land + 0.85 + k * 0.22));
        ch.Z = { x: 250, y: 1470 + (1 - pop(0)) * 260, pose: P('stand'), fx: faceAt([[0, 'shock'], [land + 1.1, 'sheepish']], t), look: [0.6, -0.2], buried: 1 };
        ch.M = { x: 800, y: 1480 + (1 - pop(1)) * 260, pose: P('stand'), fx: faceAt([[0, 'shock'], [land + 1.3, 'grin']], t), look: [-0.6, -0.2], buried: 1, face: -1 };
        ch.V = { x: 540, y: 1430 + (1 - pop(2)) * 280, pose: P('stand'), fx: faceAt([[0, 'shock'], [land + 1.55, 'curious']], t), look: [0, -0.8], buried: 1, face: -1 };
        ch.wrapDrop = land + 1.25;  // and the wrapper floats back down onto Grandpa's head
      }
      ch.giant = { land };
      cam = { z: track([[0, 0.98], [land, 1.0], [land + 0.1, 1.08], [3.4, 1.14]], t), c: track([[0, [540, 960]], [land, [540, 1000]], [land + 0.1, [540, 1110]], [3.4, [540, 1130]]], t),
        sh: t > land && t < land + 0.35 ? 16 * (1 - (t - land) / 0.35) : 0 };
      break;
    }
  }
  return { cam, ch, plate };
}

// ---------- light, snow
const SUN = [-31, -7];
function sunFx(T) {
  const rays = [...Array(12).keys()].map(k => { const a = k / 12 * 6.28 + T * 0.04; return `<path d="M${SUN[0]} ${SUN[1]} L${SUN[0] + Math.cos(a - 0.04) * 2000} ${SUN[1] + Math.sin(a - 0.04) * 2000} L${SUN[0] + Math.cos(a + 0.04) * 2000} ${SUN[1] + Math.sin(a + 0.04) * 2000}Z" fill="#fffbe6" opacity=".07"/>`; }).join('');
  return `<radialGradient id="sg"><stop offset="0" stop-color="#fffbe6" stop-opacity=".8"/><stop offset="1" stop-color="#fff2c0" stop-opacity="0"/></radialGradient>
    <circle cx="${SUN[0]}" cy="${SUN[1]}" r="${460 + Math.sin(T * 1.3) * 20}" fill="url(#sg)"/>${rays}`;
}
function snowfall(T, near) {
  let o = ''; const n = near ? 14 : 70;
  for (let k = 0; k < n; k++) { const sp = near ? 260 : 70 + hash(k) * 90; const x = (hash(k + 11 + (near ? 500 : 0)) * 1180 + Math.sin(T * 0.9 + k) * 40) % 1180 - 50;
    const y = (hash(k + 3 + (near ? 500 : 0)) * 1980 + T * sp) % 1980 - 30; const r = near ? 9 + hash(k + 7) * 8 : 2 + hash(k + 5) * 4;
    o += `<circle cx="${x}" cy="${y}" r="${r}" fill="#fff" opacity="${near ? 0.55 : 0.85}"/>`; }
  return near ? `<g filter="url(#soft)">${o}</g>` : o;
}

function frame(T) {
  let i = SH.length - 1; for (let k = 0; k < SH.length; k++) if (T < SH[k].start + SH[k].dur) { i = k; break; }
  const t = T - SH[i].start; const s = shot(i, t, T); const ch = s.ch;
  const G = (cm, pl) => pl ? cm : { ...cm, z: cm.z * 1.2, c: [cm.c[0], cm.c[1] - 120] }; // tighter framing on wide shots
  s.cam = G(s.cam, s.plate); const c = { ...s.cam };
  c.c = [c.c[0] + Math.sin(T * 0.7) * 3, c.c[1] + Math.sin(T * 0.9) * 2.5];
  const n1 = shot(i, Math.min(t + 1 / 30, SH[i].dur - 0.001), T + 1 / 30); const n = G(n1.cam, n1.plate);
  const vx = (n.c[0] - s.cam.c[0]) * c.z, vy = (n.c[1] - s.cam.c[1]) * c.z, vz = (n.z - s.cam.z) * 260;
  const mb = Math.min(9, Math.hypot(vx, vy, vz) * 0.3);
  const mbF = mb > 2 ? `<filter id="mb" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="${Math.abs(vx) > Math.abs(vy) ? mb : mb * 0.15} ${Math.abs(vy) >= Math.abs(vx) ? mb : mb * 0.15}"/></filter>` : '';
  let plateSvg = '';
  if (s.plate) { const k = 1.2, w = 941 * 1.1477 * k, h = 1672 * 1.1477 * k; plateSvg = `<image href="${CLOSE}" x="${540 - w / 2 - (c.c[0] - 540) * 0.2}" y="${960 - h / 2 + 60}" width="${w}" height="${h}" preserveAspectRatio="none" filter="url(#dof)"/>`; }
  let w = s.plate ? '' : `<image href="${WIDE}" x="-70" y="-124" width="1220" height="2168" preserveAspectRatio="none"/>` + sunFx(T);
  if (ch.bigShadow) w += `<ellipse cx="540" cy="1400" rx="${80 + ch.bigShadow * 620}" ry="${20 + ch.bigShadow * 150}" fill="#1e2f55" opacity="${0.15 + ch.bigShadow * 0.35}"/>`;
  if (ch.giant && t < ch.giant.land) { const u = prog(t, 0, ch.giant.land); w += `<ellipse cx="540" cy="1400" rx="${700 + u * 120}" ry="${170 + u * 30}" fill="#1e2f55" opacity="${0.5 + u * 0.2}"/>`; }
  // contact shadows
  const order = ['V', 'Z', 'M'];
  for (const who of order) { const a = ch[who]; if (!a || a.buried) continue; const x = a.x ?? HOME[who].x, y = a.y ?? HOME[who].y, sc = a.s ?? HOME[who].s; w += shadowAt(x, HOME[who].y, 85 * sc); }
  const drawn = {}; let fore = '';
  // wrapper thrown far away: drawn behind everyone while it is "far"
  let wrapSvg = '', wrapFar = false;
  if (ch.wrap) { const { from, to } = ch.wrap; }
  for (const who of order) {
    const a = ch[who]; if (!a) continue;
    const f = a.face ?? HOME[who].face;
    drawn[who] = actor(who, { ...a, face: f }, T);
    w += drawn[who].svg;
    if (!a.buried) w += breath(drawn[who], f, a.talk ?? talkOf(who, T), T, SEED[who]);
    if (ch.snowLeft && ch.snowLeft[who] !== undefined) w += snowFace(drawn[who], ch.snowLeft[who]);
    if (ch.heldBall && ch.heldBall[who]) w += snowball(drawn[who].rhand, who === 'M' && i === 6 ? 34 : 26);
    if (a.wrapHand || ch.wrapHeld && who === 'V') w += wrapper(drawn[who].rhand, 0.9, -15);
  }
  // splat on Zoe: from the hit moment on, the snow stays on her face
  if (ch.splat && drawn[ch.splat.who] && t >= ch.splat.at) { const d = drawn[ch.splat.who]; w += snowFace(d, 1) + burst(d.head, (t - ch.splat.at) / 0.45, 1.4); }
  // flying snowball
  if (ch.ball) { const b = ch.ball; const u = prog(t, b.from, b.to); if (t >= b.from && t < b.to) {
    const thrower = drawn[b.who]; const a = thrower.rhand; const end = b.home === 'Zface' ? drawn.Z.head : thrower.rhand;
    const p = loopPath([a[0], a[1]], end, ease(u) * 0.5 + u * 0.5, b.D, b.H, b.dir);
    const depth = Math.sin(Math.PI * u); const r = b.r * (1 - 0.45 * depth * (b.H > 500 ? 1 : 0.3));
    w += shadowAt(p[0] - 16, HOME[b.who].y + 10 - depth * 60, r * 1.2, 0.18 * (1 - depth * 0.6)) + snowball(p, r);
    for (let k = 1; k < 5; k++) { const q = loopPath(a, end, clamp(ease(u - k * 0.02) * 0.5 + (u - k * 0.02) * 0.5), b.D, b.H, b.dir); w += `<circle cx="${q[0]}" cy="${q[1]}" r="${r * (1 - k * 0.2)}" fill="#fff" opacity="${0.35 - k * 0.07}"/>`; }
    if (u > 0.42 && u < 0.6) { const q = loopPath(a, end, 0.5, b.D, b.H, b.dir); w += star(q[0], q[1], 2.2 * Math.sin((u - 0.42) / 0.18 * Math.PI), 1); }
  } }
  // paper plane: loop-the-loop, back to Max's nose
  if (ch.plane && drawn.M) { const { from, to } = ch.plane; const u = prog(t, from, to);
    const pos = uu => { const a = drawn.M.rhand, b = [drawn.M.head[0] - 70, drawn.M.head[1] + 20];
      const cx = 420, cy = 560, R0 = 190; // the loop in the sky
      if (uu < 0.3) return L2(a, [cx + R0, cy + R0 * 0.2], ease(uu / 0.3));
      if (uu < 0.75) { const th = (uu - 0.3) / 0.45 * 2 * Math.PI; return [cx + Math.cos(th) * R0, cy + Math.sin(-th) * R0 * 0.9 + R0 * 0.2 * Math.cos(th)]; }
      return L2([cx + R0, cy + R0 * 0.2], b, ease((uu - 0.75) / 0.25)); };
    if (t < from) w += plane([drawn.M.rhand[0], drawn.M.rhand[1] - 20], 200, 0.9);
    else if (t < to) { const p = pos(u), q = pos(Math.min(1, u + 0.01)); const ang = Math.atan2(q[1] - p[1], q[0] - p[0]) * 180 / Math.PI;
      for (let k = 1; k < 7; k++) { const r = pos(Math.max(0, u - k * 0.025)); w += `<circle cx="${r[0]}" cy="${r[1]}" r="${5 - k * 0.6}" fill="#fff" opacity="${0.6 - k * 0.08}"/>`; }
      w += plane(p, ang, 1.7); }
    else { const d = drawn.M; w += plane([d.head[0] - 60 - (t - to) * 40, d.head[1] + 30 + (t - to) * 300], 160 + (t - to) * 200, 1); }
  }
  if (ch.stars && drawn[ch.stars.who] && t > ch.stars.at) { const h = drawn[ch.stars.who].head; for (let k = 0; k < 4; k++) { const a = T * 5 + k * 1.57; w += star(h[0] + Math.cos(a) * 110, h[1] - 150 + Math.sin(a) * 26, 2.1, 1, '#ffe36b'); } }
  // grandpa's wrapper: out to the bin (shrinking), pops out, back into his hand
  if (ch.wrap && drawn.V) { const { from, to } = ch.wrap; const d = drawn.V;
    if (t < from) w += wrapper(d.rhand, 0.9, -10);
    else if (t < to) { const bin = [656, 905]; const mid = (from + to) / 2;
      let p, sc;
      if (t < mid - 0.1) { const u = ease(prog(t, from, mid - 0.1)); p = [lerp(d.rhand[0], bin[0], u), lerp(d.rhand[1], bin[1], u) - Math.sin(u * Math.PI) * 260]; sc = lerp(0.9, 0.3, u); }
      else if (t < mid + 0.1) { p = [bin[0], bin[1] + 30]; sc = 0; }
      else { const u = ease(prog(t, mid + 0.1, to)); p = [lerp(bin[0], d.rhand[0], u), lerp(bin[1], d.rhand[1], u) - Math.sin(u * Math.PI) * 330]; sc = lerp(0.3, 0.9, u); }
      if (sc > 0) w += wrapper(p, sc, t * 900);
      if (t > mid + 0.1 && t < mid + 0.4) w += star(bin[0], bin[1] - 60, 2 * Math.sin((t - mid - 0.1) / 0.3 * Math.PI));
    } else w += wrapper(d.rhand, 0.9, -10);
  }
  // snowball rocketing into the sky
  if (ch.up && drawn.M && t > ch.up.from) { const u = prog(t, ch.up.from, ch.up.from + 1.0); const a = drawn.M.rhand;
    const p = [lerp(a[0], 600, eout(u)), lerp(a[1], 160, eout(u))];
    if (u < 1) { for (let k = 1; k < 6; k++) w += `<circle cx="${p[0]}" cy="${p[1] + k * 26}" r="${30 - k * 4}" fill="#fff" opacity="${0.5 - k * 0.08}"/>`; w += snowball(p, 34 * (1 - u * 0.75)); }
    if (u > 0.85 && u < 1.15) w += star(600, 160, 3 * Math.sin((u - 0.85) / 0.3 * Math.PI));
  }
  // the giant snowball
  if (ch.giant) { const L = ch.giant.land;
    if (t < L) { const u = Math.pow(prog(t, 0, L), 1.8); w += snowball([540, lerp(-900, 1050, u)], 560); }
    else { const u = prog(t, L, L + 0.6);
      // mound in front of the buried trio
      w += `<path d="M-200 1700 Q-40 1260 260 1330 Q400 1170 560 1220 Q760 1180 860 1330 Q1150 1250 1300 1700 L1300 2600 L-200 2600Z" fill="#fbfdff" stroke="${K}" stroke-width="9"/>
        <path d="M60 1560 Q300 1450 520 1500 Q760 1440 1000 1560" stroke="#cfe0f3" stroke-width="40" fill="none" stroke-linecap="round" opacity=".8"/>`;
      w += burst([540, 1250], u, 5) + burst([300, 1350], u * 1.1, 3) + burst([800, 1340], u * 1.05, 3);
      if (ch.wrapDrop && drawn.V) { const v = prog(t, ch.wrapDrop, ch.wrapDrop + 0.55); const hp = [drawn.V.head[0], drawn.V.head[1] - drawn.V.hr - 8];
        if (v > 0) w += wrapper([hp[0] + Math.sin(v * 9) * 60 * (1 - v), lerp(hp[1] - 700, hp[1], ease(v))], 0.9, Math.sin(v * 9) * 30 * (1 - v)); }
      // Max's paper plane, back again too
      const pv = prog(t, L + 0.9, L + 1.7); if (pv > 0 && drawn.M) w += plane([lerp(1180, drawn.M.head[0] + 40, ease(pv)), lerp(700, drawn.M.head[1] - drawn.M.hr - 10, ease(pv))], lerp(160, 175, pv), 0.9);
    }
  }
  const flash = ch.giant && t > ch.giant.land && t < ch.giant.land + 0.25 ? 1 - (t - ch.giant.land) / 0.25 : 0;
  const sh = c.sh ? `translate(${Math.sin(T * 71) * c.sh},${Math.cos(T * 53) * c.sh})` : '';
  const defs = `<defs><filter id="dof"><feGaussianBlur stdDeviation="2.5"/></filter><filter id="soft"><feGaussianBlur stdDeviation="3"/></filter>${mbF}
    <radialGradient id="vig" cx="50%" cy="48%" r="75%"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#0f1d3a" stop-opacity=".38"/></radialGradient></defs>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${defs}<rect width="1080" height="1920" fill="#cfe4fb"/>
    <g ${mbF ? 'filter="url(#mb)"' : ''}>${plateSvg}<g transform="${sh} translate(540,960) scale(${c.z}) translate(${-c.c[0]},${-c.c[1]})">${w}</g></g>
    ${snowfall(T, false)}${snowfall(T, true)}<rect width="1080" height="1920" fill="#9fc8ff" opacity=".05"/><rect width="1080" height="1920" fill="url(#vig)"/>
    ${flash ? `<rect width="1080" height="1920" fill="#fff" opacity="${flash}"/>` : ''}${hook(T)}${caption(T)}${transition(T)}</svg>`;
}
function transition(T) { for (let k = 1; k < SH.length; k++) { const d = T - SH[k].start; if (d >= 0 && d < 0.07) return `<rect width="1080" height="1920" fill="#000" opacity="${0.25 * (1 - d / 0.07)}"/>`; } return ''; }
// the hook question, written big in the first shot
function hook(T) {
  if (T > SH[0].start + 3.3) return '';
  const words = LINES[0][1].split(' '), v = VO[0], st = SH[0].vo; let o = '';
  const rows = [words.slice(0, 4), words.slice(4)];
  let idx = 0;
  rows.forEach((row, r) => { let spans = ''; row.forEach(wd => { const at = st + idx / words.length * v; const a = clamp((T - at) / 0.12);
      spans += `<tspan opacity="${a}" fill="${/everything|back/i.test(wd) ? '#ffe36b' : '#fff'}">${wd} </tspan>`; idx++; });
    o += `<text x="540" y="${330 + r * 112}" font-family="Luckiest Guy" font-size="${r ? 92 : 84}" text-anchor="middle" stroke="#0f1d3a" stroke-width="16" paint-order="stroke" stroke-linejoin="round">${spans}</text>`; });
  const fade = 1 - clamp((T - SH[0].start - 2.9) / 0.4);
  return `<g opacity="${fade}">${o}</g>`;
}
const COL = { V: '#c9a8ff', M: '#ffb04a', Z: '#7be07f', N: '#ffe36b' };
function caption(T) {
  for (let i = 1; i < SH.length; i++) { const sc = SH[i], v = VO[i]; if (T < sc.vo || T > sc.vo + v + 0.35) continue;
    const words = LINES[i][1].split(' '); const tot = words.reduce((a, w) => a + w.length + 2, 0); const p = (T - sc.vo) / v * tot;
    let c = 0, k = 0; const startOf = []; for (let j = 0; j < words.length; j++) { startOf.push(c); c += words[j].length + 2; }
    for (k = 0; k < words.length - 1; k++) if (startOf[k + 1] > p) break;
    const g = Math.floor(k / 3) * 3, grp = words.slice(g, g + 3);
    const spans = grp.map((w, j) => { const idx = g + j; if (startOf[idx] > p + 0.01) return `<tspan fill="#fff" opacity="0">${w}</tspan>`; return `<tspan fill="${idx === k ? COL[LINES[i][0]] : '#fff'}">${w}</tspan>`; }).join(' ');
    const fit = Math.min(1, 940 / (grp.join(' ').length * 50)), age = (p - startOf[k]) / tot * v, sc2 = fit * (1 + 0.18 * Math.max(0, 1 - age / 0.12)), rot = (hash(i * 10 + g) - 0.5) * 4;
    return `<g transform="translate(540,1470) rotate(${rot}) scale(${sc2})"><text x="0" y="9" font-family="Luckiest Guy" font-size="88" text-anchor="middle" fill="#000" stroke="#000" stroke-width="16" stroke-linejoin="round" opacity=".3">${spans.replace(/fill="[^"]*"/g, '')}</text>
      <text x="0" y="0" font-family="Luckiest Guy" font-size="88" text-anchor="middle" stroke="#000" stroke-width="16" paint-order="stroke" stroke-linejoin="round">${spans}</text></g>`;
  }
  return '';
}
module.exports = { frame, TOTAL, SH, VO };
