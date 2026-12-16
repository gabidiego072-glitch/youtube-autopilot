// Duel test: Max vs Zoe, cartoon sword-and-shield duel in the golden park. Nobody gets hurt: it ends in a fist bump.
const fs = require('fs');
const R = require('../../lib/rig2.js');
const K = R.K;
const LINES = JSON.parse(fs.readFileSync('lines.json', 'utf8'));
const AMP = JSON.parse(fs.readFileSync('amp.json', 'utf8'));
const VO = AMP.map(a => a.length / 30);
const DUR = [2.8, 2.0, 1.8, 2.4, 2.2, 1.8, 1.6, 1.4, 2.6, 2.2, 2.0, 2.4];
const OFF = [0.3, 0.2, 0, 0, 0, 0, 0.15, 0.15, 0, 0, 0.3, 0.25];
const SH = []; { let a = 0; DUR.forEach((d, i) => { SH.push({ start: a, vo: a + OFF[i], dur: d }); a += d; }); }
const TOTAL = SH[SH.length - 1].start + SH[SH.length - 1].dur;
const t0 = i => SH[i].start;
const img = f => 'data:image/jpeg;base64,' + fs.readFileSync(f).toString('base64');
const WIDE = img('../../backgrounds/park_golden_wide.jpg');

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

// ---------- cast: knights of the park
const helmet = plume => (f, t) => `<g transform="translate(0,-26)"><path d="M${-30 * f} -150 Q${-150 * f} ${-210 + Math.sin(t * 6) * 8} ${-230 * f} ${-120 + Math.sin(t * 6 + 1) * 10} Q${-150 * f} -170 ${-20 * f} -130Z" fill="${plume}" stroke="${K}" stroke-width="7" stroke-linejoin="round"/>
  <path d="M-138 -30 Q-132 -152 0 -154 Q132 -152 138 -30Z" fill="#b9c4cf" stroke="${K}" stroke-width="8" stroke-linejoin="round"/>
  <path d="M-80 -130 Q-20 -150 40 -140" stroke="#eef3f7" stroke-width="12" fill="none" stroke-linecap="round"/>
  <path d="M-142 -34 H142" stroke="${K}" stroke-width="16" stroke-linecap="round"/><path d="M-140 -34 H140" stroke="#8d99a6" stroke-width="8" stroke-linecap="round"/>
  ${[-100, -50, 50, 100].map(x => `<circle cx="${x}" cy="-34" r="5" fill="#5c6670"/>`).join('')}</g>`;
const STY = { M: { shirt: '#ff8a1f', hat: helmet('#e8393b') }, Z: { shirt: '#5cc46a', hair: 'pony', hat: helmet('#36b5d8') } };
const SHIELD = { M: ['#3f7fe0', 'bolt'], Z: ['#e8393b', 'star'] };
const SEED = { M: 1.3, Z: 2.1 };
const HOME = { M: { x: 300, y: 1350, s: 0.95, face: 1 }, Z: { x: 780, y: 1350, s: 0.95, face: -1 } };
function actor(who, st, T) {
  const talk = st.talk ?? talkOf(who, T); const s0 = sacc(T, SEED[who] * 3);
  const look = st.look ? [st.look[0] + s0[0], st.look[1] + s0[1]] : undefined;
  return R.draw({ t: T, blink: blinkAt(T, SEED[who]), style: STY[who], talk, vis: 0.5 + 0.5 * Math.sin(T * 21 + SEED[who] * 5),
    browUp: Math.max(0, talk - 0.65) * 30, shadow: 0, ...HOME[who], ...st, look, pose: idle(st.pose, T, SEED[who]) });
}

// ---------- weapons and effects
function swordAt(p, ang, s = 1, glint = 0) { // ang: degrees, blade points along ang
  return `<g transform="translate(${p[0]},${p[1]}) rotate(${ang}) scale(${s})">
    <path d="M40 -13 L250 -9 L282 0 L250 9 L40 13Z" fill="#e4ebf1" stroke="${K}" stroke-width="7" stroke-linejoin="round"/>
    <path d="M44 0 L262 0" stroke="#aab6c2" stroke-width="5"/><path d="M60 -6 L230 -5" stroke="#fff" stroke-width="4" opacity=".9"/>
    <rect x="26" y="-42" width="18" height="84" rx="8" fill="#f2c14e" stroke="${K}" stroke-width="6"/>
    <rect x="-22" y="-10" width="50" height="20" rx="8" fill="#7a4a24" stroke="${K}" stroke-width="6"/><circle cx="-26" cy="0" r="13" fill="#f2c14e" stroke="${K}" stroke-width="6"/>
    ${glint > 0 ? `<path transform="translate(${150 + glint * 100},0) scale(${Math.sin(glint * Math.PI) * 2.4})" d="M0 -12 L3 -3 L12 0 L3 3 L0 12 L-3 3 L-12 0 L-3 -3Z" fill="#fff"/>` : ''}</g>`;
}
const angOf = (d, side) => { const h = side === 'r' ? d.rhand : d.lhand, e = side === 'r' ? d.relbow : d.lelbow; return Math.atan2(h[1] - e[1], h[0] - e[0]) * 180 / Math.PI; };
const tipOf = (p, ang, s) => [p[0] + Math.cos(ang * Math.PI / 180) * 270 * s, p[1] + Math.sin(ang * Math.PI / 180) * 270 * s];
function shield(p, s, who) { const [c, em] = SHIELD[who];
  const emb = em === 'bolt' ? `<path d="M8 -40 L-22 6 H0 L-10 42 L24 -8 H2Z" fill="#ffe36b" stroke="${K}" stroke-width="5" stroke-linejoin="round"/>`
    : `<path d="M0 -38 L11 -12 L38 -12 L16 4 L24 32 L0 16 L-24 32 L-16 4 L-38 -12 L-11 -12Z" fill="#ffe36b" stroke="${K}" stroke-width="5" stroke-linejoin="round"/>`;
  return `<g transform="translate(${p[0]},${p[1]}) scale(${s})"><circle r="78" fill="${c}" stroke="${K}" stroke-width="9"/><circle r="66" fill="none" stroke="#c7cfd6" stroke-width="10"/>
    <path d="M-50 -40 A64 64 0 0 1 10 -64" stroke="#fff" stroke-width="9" fill="none" opacity=".5" stroke-linecap="round"/>${emb}</g>`; }
const star = (x, y, s, o = 1, c = '#fffbe0') => `<path transform="translate(${x},${y}) scale(${s})" d="M0 -12 L3 -3 L12 0 L3 3 L0 12 L-3 3 L-12 0 L-3 -3Z" fill="${c}" opacity="${o}"/>`;
function sparks(p, u, s = 1) { if (u < 0 || u > 1) return ''; let o = `<circle cx="${p[0]}" cy="${p[1]}" r="${(30 + 140 * eout(u)) * s}" fill="#fff6c8" opacity="${0.8 * (1 - u)}"/>`;
  for (let k = 0; k < 12; k++) { const a = k / 12 * 6.28 + hash(k) * 0.4, r0 = 30 * s + 160 * s * eout(u) * (0.6 + hash(k + 3) * 0.6), r1 = r0 + 50 * s * (1 - u);
    o += `<path d="M${p[0] + Math.cos(a) * r0} ${p[1] + Math.sin(a) * r0} L${p[0] + Math.cos(a) * r1} ${p[1] + Math.sin(a) * r1}" stroke="${k % 2 ? '#ffd23b' : '#fff'}" stroke-width="${9 * s * (1 - u) + 2}" stroke-linecap="round"/>`; }
  return o + star(p[0], p[1], 4 * s * (1 - u), 1 - u * 0.5, '#fff'); }
const dust = (p, u, s = 1) => u < 0 || u > 1 ? '' : [-2, -1, 1, 2].map(k => `<circle cx="${p[0] + k * 46 * s * (0.4 + u)}" cy="${p[1] - 10 - Math.abs(k) * 6 * u}" r="${(20 * (1 - u) + 6) * s}" fill="#f6dcb8" stroke="${K}" stroke-width="3" opacity="${1 - u}"/>`).join('');
const shadowAt = (x, y, rx, o = 0.25) => `<ellipse cx="${x + 22}" cy="${y + 4}" rx="${rx}" ry="${rx * 0.16}" fill="#4b2340" opacity="${o}"/>`;
function speedLines(T, dir, y0, y1, o = 0.5) { let s = ''; for (let k = 0; k < 14; k++) { const y = y0 + hash(k) * (y1 - y0), x = ((hash(k + 5) * 1400 + T * 2600 * dir) % 1400 + 1400) % 1400 - 160;
  s += `<path d="M${x} ${y} h${160 + hash(k + 9) * 200}" stroke="#fff" stroke-width="${3 + hash(k) * 5}" opacity="${o}" stroke-linecap="round"/>`; } return s; }

// ---------- shots
const P = n => R.POSES[n];
const run = (t, k = 0) => walk(P('slash'), t * 2.2 + k, 34);
function shot(i, t, T) {
  const ch = {}; let cam; const ev = { clash: [] };
  ch.M = { pose: P('guard'), fx: R.FACES.stern, look: [0.8, -0.1] };
  ch.Z = { pose: P('guard'), fx: R.FACES.stern, look: [0.8, -0.1] };
  switch (i) {
    case 0: { // showdown at sunset
      ch.M = { pose: gest(poseLag([[0, 'guard']], t), talkOf('M', T) * 0.5, T, ''), fx: faceAt([[0, 'stern'], [0.6, 'smug']], t), look: [0.9, 0] };
      ch.Z = { pose: { ...P('guard'), ra: [35 + Math.sin(t * 7) * 40 * prog(t, 1.4, 1.6), 75] }, fx: faceAt([[0, 'stern'], [1.4, 'smug']], t), look: [0.9, 0] };
      ev.leaves = true; ev.glint = { who: 'M', u: (t - 0.8) / 0.5 };
      cam = { z: track([[0, 1.0], [2.6, 1.1]], t), c: track([[0, [540, 1060]], [2.6, [540, 1080]]], t) };
      break;
    }
    case 1: { // Zoe raises her sword: "Then let's settle this!"
      ch.Z = { pose: gest(poseLag([[0, 'guard'], [0.75, 'raise']], t), talkOf('Z', T) * 0.4, T, 'la'), fx: faceAt([[0, 'smug'], [0.7, 'angry']], t), look: [0.9, 0], wind: 1 };
      ev.glint = { who: 'Z', u: (t - 1.05) / 0.5 };
      cam = { z: track([[0, 1.85], [1.8, 2.0]], t), c: [730, 960] };
      break;
    }
    case 2: { // the charge -> first clash
      const hit = 1.25; const u = ease(prog(t, 0.1, hit));
      ch.M = { x: lerp(300, 400, u), pose: t < hit - 0.25 ? run(t) : poseLag([[0, 'raise'], [hit - 0.08, 'slash']], t), fx: R.FACES.angry, look: [1, 0], hairLag: 10 };
      ch.Z = { x: lerp(780, 680, u), pose: t < hit - 0.25 ? run(t, 1) : poseLag([[0, 'raise'], [hit - 0.08, 'slash']], t), fx: R.FACES.angry, look: [1, 0], hairLag: 10 };
      ev.clash.push(hit); ev.speed = t < hit ? 1 : 0;
      cam = { z: track([[0, 1.15], [hit, 1.35], [hit + 0.04, 1.6], [1.8, 1.55]], t), c: track([[0, [540, 1100]], [hit, [540, 1080]], [hit + 0.04, [540, 1010]]], t), sh: t > hit && t < hit + 0.2 ? 12 : 0 };
      break;
    }
    case 3: { // a flurry of clashes
      const hits = [0.35, 0.9, 1.45, 2.0];
      let mP = [[0, 'slash']], zP = [[0, 'slash']];
      hits.forEach((h, k) => { const atk = k % 2 ? zP : mP, def = k % 2 ? mP : zP; atk.push([h - 0.28, 'raise'], [h - 0.06, 'slash']); def.push([h - 0.22, 'block']); });
      ch.M = { x: 400 + Math.sin(t * 5) * 8, pose: poseLag(mP, t), fx: faceAt([[0, 'angry'], [1.0, 'stern'], [1.5, 'angry']], t), look: [1, -0.1] };
      ch.Z = { x: 680 - Math.sin(t * 5) * 8, pose: poseLag(zP, t), fx: faceAt([[0, 'angry'], [0.9, 'stern'], [1.45, 'angry']], t), look: [1, -0.1] };
      ev.clash.push(...hits);
      const k = hits.filter(h => t > h).length;
      cam = { z: 1.95 + (hits.some(h => t > h && t < h + 0.1) ? 0.08 : 0), c: [540, 1000], r: (k % 2 ? 1 : -1) * 3 * (k > 0 ? 1 : 0), sh: hits.some(h => t > h && t < h + 0.15) ? 8 : 0 };
      break;
    }
    case 4: { // Zoe sweeps low... Max jumps over it
      const sweep = 0.6, up = [0.4, 1.15];
      const lift = t > up[0] && t < up[1] ? Math.sin(prog(t, ...up) * Math.PI) * 270 : 0;
      ch.M = { x: 400, y: HOME.M.y - lift, pose: poseLag([[0, 'guard'], [up[0] - 0.1, 'jump'], [up[1] - 0.05, 'guard']], t), fx: faceAt([[0, 'stern'], [up[0], 'grin'], [up[1], 'smug']], t), look: [0.8, 0.6],
        squash: t > up[1] && t < up[1] + 0.2 ? 0.3 * Math.sin((t - up[1]) / 0.2 * Math.PI) : 0, lift };
      const spin = prog(t, sweep - 0.3, sweep + 0.25);
      ch.Z = { x: 680, pose: { ...poseLag([[0, 'guard'], [sweep - 0.3, 'raise'], [sweep, 'slash'], [1.4, 'shock']], t), crouch: 22 + 30 * Math.sin(spin * Math.PI) }, fx: faceAt([[0, 'angry'], [1.2, 'shock']], t), look: [0.9, -0.6],
        sx: spin > 0 && spin < 1 ? Math.cos(spin * 2 * Math.PI) : 1 };
      ev.dust = [{ p: [400, HOME.M.y], at: up[1] }]; ev.swoosh = { who: 'Z', at: sweep };
      cam = { z: 1.45, c: [540, track([[0, 1120], [0.8, 1060], [1.4, 1110]], t)] };
      break;
    }
    case 5: { // shield bash! Zoe slides back
      const bash = 0.35;
      ch.M = { x: lerp(400, 480, eout(prog(t, 0.15, bash))), pose: poseLag([[0, 'guard'], [0.15, 'bash'], [1.1, 'guard']], t), fx: faceAt([[0, 'angry'], [1.0, 'grin']], t), look: [1, 0] };
      const sl = eout(prog(t, bash + 0.05, 1.1));
      ch.Z = { x: lerp(680, 850, sl), pose: poseLag([[0, 'guard'], [bash + 0.05, 'shock'], [1.0, 'guard']], t), fx: faceAt([[0, 'stern'], [bash, 'shock'], [1.1, 'angry']], t), look: [0.9, 0] };
      ev.bash = bash; ev.dust = [0.5, 0.7, 0.9].map(a => ({ p: [lerp(680, 850, eout(prog(a, bash + 0.05, 1.1))), HOME.Z.y], at: a - 0.05, s: 0.8 }));
      cam = { z: 1.6, c: [track([[0, 540], [1.2, 640]], t), 1030], sh: t > bash && t < bash + 0.15 ? 9 : 0 };
      break;
    }
    case 6: { // "Give up?"
      ch.M = { x: 480, pose: gest(poseLag([[0, 'guard'], [0.1, 'cool']], t), talkOf('M', T) * 0.5, T, 'la'), fx: R.FACES.smug, look: [1, 0], swordRest: true };
      cam = { z: 2.05, c: [510, 930] };
      break;
    }
    case 7: { // "Never!"
      ch.Z = { x: 850, pose: poseLag([[0, 'guard'], [0.15, 'raise']], t), fx: R.FACES.angry, look: [0.9, 0], wind: 1 };
      ev.glint = { who: 'Z', u: (t - 0.5) / 0.5 };
      cam = { z: track([[0, 2.0], [0.25, 2.15], [1.3, 2.2]], t), c: [820, 930], sh: t > 0.25 && t < 0.35 ? 5 : 0 };
      break;
    }
    case 8: { // both leap -> mid-air clash in slow motion -> swords fly away
      const tt = t < 0.8 ? t : t < 1.8 ? 0.8 + (t - 0.8) * 0.3 : 1.1 + (t - 1.8) * 1.2; // slow-mo around the hit
      const hit = 0.95, up = [0.35, 1.6];
      const lift = tt > up[0] && tt < up[1] ? Math.sin(prog(tt, ...up) * Math.PI) * 420 : 0;
      const gx = ease(prog(tt, 0, 0.5));
      ch.M = { x: lerp(480, 400, gx), y: HOME.M.y - lift, pose: tt < up[0] ? run(tt) : poseLag([[0, 'jump'], [hit - 0.15, 'raise'], [hit, 'slash'], [hit + 0.1, 'shock']], tt), fx: faceAt([[0, 'angry'], [hit + 0.1, 'shock']], tt), look: [1, -0.2], lift, noSword: tt > hit };
      ch.Z = { x: lerp(850, 680, gx), y: HOME.Z.y - lift, pose: tt < up[0] ? run(tt, 1) : poseLag([[0, 'jump'], [hit - 0.15, 'raise'], [hit, 'slash'], [hit + 0.1, 'shock']], tt), fx: faceAt([[0, 'angry'], [hit + 0.1, 'shock']], tt), look: [1, -0.2], lift, noSword: tt > hit };
      ev.clash.push(hit); ev.flyFrom = hit; ev.tt = tt; ev.slowmo = t > 0.8 && t < 1.8;
      cam = { z: track([[0, 1.2], [0.8, 1.3], [1.6, 1.5], [2.6, 1.3]], t), c: track([[0, [540, 1080]], [0.8, [540, 840]], [2.6, [540, 960]]], t), sh: tt > hit && tt < hit + 0.06 ? 10 : 0 };
      break;
    }
    case 9: { // they land... and the swords come down and stick in the ground between them
      const land = 0.12;
      for (const w of ['M', 'Z']) ch[w] = { x: w === 'M' ? 400 : 680, pose: poseLag([[0, 'jump'], [land, 'scoop'], [0.5, 'shock'], [1.5, 'curious' in R.POSES ? 'curious' : 'shrug']], t),
        fx: faceAt([[0, 'shock'], [1.3, 'curious'], [1.8, 'laugh']], t), look: t < 1.4 ? [0, -0.8] : [1, 0], noSword: true, squash: t < land + 0.15 ? 0.25 : 0 };
      ev.stick = [{ x: 300, at: 0.85, rot: 98 }, { x: 780, at: 1.1, rot: 84 }];
      ev.dust = [{ p: [400, HOME.M.y], at: land }, { p: [680, HOME.Z.y], at: land }];
      cam = { z: track([[0, 1.45], [2.2, 1.55]], t), c: track([[0, [540, 1040]], [2.2, [540, 1060]]], t) };
      break;
    }
    case 10: { // "Rematch tomorrow?"
      ch.M = { x: 400, pose: poseLag([[0, 'belly']], t), fx: R.FACES.laugh, look: [1, 0], noSword: true, y: HOME.M.y - Math.abs(Math.sin(t * 11)) * 5 };
      ch.Z = { x: 680, pose: gest(poseLag([[0, 'belly'], [0.25, 'explain']], t), talkOf('Z', T) * 0.6, T, 'la'), fx: faceAt([[0, 'laugh'], [0.25, 'grin']], t), look: [1, 0], noSword: true };
      ev.stick = [{ x: 300, at: -9, rot: 98 }, { x: 780, at: -9, rot: 84 }];
      cam = { z: 1.6, c: [540, 1010] };
      break;
    }
    case 11: { // "Deal!" fist bump, pull back to the sunset
      const bump = 0.75;
      const reach = ease(prog(t, 0.3, bump));
      ch.M = { x: 400, pose: gest(P('stand'), talkOf('M', T) * 0.5, T, 'la'), fx: faceAt([[0, 'grin'], [bump, 'laugh']], t), look: [1, 0], noSword: true, ik: { r: [lerp(470, 532, reach), lerp(1160, 1080, reach)] } };
      ch.Z = { x: 680, pose: P('stand'), fx: faceAt([[0, 'grin'], [bump, 'laugh']], t), look: [1, 0], noSword: true, ik: { r: [lerp(610, 548, reach), lerp(1160, 1080, reach)] } };
      ev.bump = bump; ev.stick = [{ x: 300, at: -9, rot: 98 }, { x: 780, at: -9, rot: 84 }];
      cam = { z: track([[0, 1.6], [bump, 1.7], [2.4, 1.05]], t), c: track([[0, [540, 1010]], [bump, [540, 1010]], [2.4, [540, 1060]]], t) };
      break;
    }
  }
  return { cam, ch, ev };
}

// ---------- light
const SUN = [141, 485];
function sunFx(T) {
  const rays = [...Array(12).keys()].map(k => { const a = k / 12 * 6.28 + T * 0.05; return `<path d="M${SUN[0]} ${SUN[1]} L${SUN[0] + Math.cos(a - 0.05) * 1400} ${SUN[1] + Math.sin(a - 0.05) * 1400} L${SUN[0] + Math.cos(a + 0.05) * 1400} ${SUN[1] + Math.sin(a + 0.05) * 1400}Z" fill="#fff2c0" opacity=".06"/>`; }).join('');
  return `<radialGradient id="sg"><stop offset="0" stop-color="#fff6c8" stop-opacity=".7"/><stop offset="1" stop-color="#ffcf70" stop-opacity="0"/></radialGradient>
    <circle cx="${SUN[0]}" cy="${SUN[1]}" r="${420 + Math.sin(T * 1.3) * 20}" fill="url(#sg)"/>${rays}`;
}
function leaves(T) { let o = ''; for (let k = 0; k < 10; k++) { const u = (T * 0.35 + hash(k)) % 1; const x = -60 + u * 1250, y = 900 + hash(k + 2) * 500 + Math.sin(T * 3 + k) * 40;
  o += `<ellipse cx="${x}" cy="${y}" rx="14" ry="7" transform="rotate(${T * 200 + k * 40} ${x} ${y})" fill="${k % 2 ? '#e8823a' : '#d9a441'}" stroke="${K}" stroke-width="3"/>`; } return o; }

function frame(T) {
  let i = SH.length - 1; for (let k = 0; k < SH.length; k++) if (T < SH[k].start + SH[k].dur) { i = k; break; }
  const t = T - SH[i].start; const s = shot(i, t, T); const c = { ...s.cam }; const ch = s.ch, ev = s.ev;
  c.c = [c.c[0] + Math.sin(T * 0.7) * 3, c.c[1] + Math.sin(T * 0.9) * 2.5];
  const n = shot(i, Math.min(t + 1 / 30, SH[i].dur - 0.001), T + 1 / 30).cam;
  const vx = (n.c[0] - s.cam.c[0]) * c.z, vy = (n.c[1] - s.cam.c[1]) * c.z, vz = (n.z - s.cam.z) * 260;
  const mb = Math.min(10, Math.hypot(vx, vy, vz) * 0.3);
  const mbF = mb > 2 ? `<filter id="mb" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="${Math.abs(vx) > Math.abs(vy) ? mb : mb * 0.15} ${Math.abs(vy) >= Math.abs(vx) ? mb : mb * 0.15}"/></filter>` : '';
  const blurBg = c.z > 1.5 ? Math.min(4, (c.z - 1.5) * 6) : 0;
  let w = `<image href="${WIDE}" x="-70" y="-124" width="1220" height="2168" preserveAspectRatio="none" ${blurBg ? 'filter="url(#dof)"' : ''}/>` + sunFx(T);
  if (ev.leaves) w += leaves(T);
  if (ev.speed) w += speedLines(T, 1, 900, 1300, 0.45);
  for (const who of ['M', 'Z']) { const a = ch[who]; if (!a) continue; const lift = a.lift || 0; w += shadowAt(a.x ?? HOME[who].x, HOME[who].y, 90 * Math.max(0.4, 1 - lift / 600), 0.25 * Math.max(0.3, 1 - lift / 500)); }
  // swords stuck in the ground (behind the kids)
  if (ev.stick) for (const st of ev.stick) { const u = st.at < 0 ? 1 : prog(t, st.at - 0.5, st.at); if (u <= 0) continue;
    const y = lerp(-200, HOME.M.y + 30, eout(u)); const wob = st.at < 0 ? 0 : (t > st.at ? Math.sin((t - st.at) * 40) * 10 * Math.exp(-(t - st.at) * 5) : u * 900);
    w += swordAt([st.x, y - 290], st.rot + wob, 1.0); if (st.at > 0) w += dust([st.x, HOME.M.y + 20], (t - st.at) / 0.4, 0.7); }
  const drawn = {}; let top = '';
  for (const who of ['M', 'Z']) { const a = ch[who]; if (!a) continue; const f = a.face ?? HOME[who].face;
    const d = actor(who, { ...a, face: f }, T); drawn[who] = d;
    const sc = a.s ?? HOME[who].s;
    let swd = '';
    if (!a.noSword) { const ang = a.swordRest ? (f > 0 ? -130 : -50) : angOf(d, 'r');
      const gl = ev.glint && ev.glint.who === who ? ev.glint.u : -1; swd = swordAt(d.rhand, ang, sc, gl > 0 && gl < 1 ? gl : 0); d.tip = tipOf(d.rhand, ang, sc); d.ang = ang; }
    w += swd + d.svg + shield(d.lhand, sc * (a.noSword ? 0.0001 : 1), who);
  }
  // clashes: sparks at the meeting point of the blades
  for (const h of ev.clash) { const tt = ev.tt ?? t; const u = (tt - h) / (ev.slowmo ? 0.5 : 0.3); if (u >= 0 && u <= 1 && drawn.M && drawn.Z) {
    const pm = drawn.M.tip || drawn.M.rhand, pz = drawn.Z.tip || drawn.Z.rhand; const p = [(drawn.M.rhand[0] + drawn.Z.rhand[0]) / 2, Math.min(drawn.M.rhand[1], drawn.Z.rhand[1]) - 80];
    top += sparks(p, u, 1.2); } }
  // swords flying away after the mid-air clash
  if (ev.flyFrom !== undefined && (ev.tt > ev.flyFrom)) { const u = ev.tt - ev.flyFrom; const base = [540, 760];
    for (const [k, dir] of [[0, -1], [1, 1]]) { const p = [base[0] + dir * (60 + u * 420), base[1] - u * 900 + u * u * 300]; w += swordAt(p, u * 900 * dir + (dir > 0 ? 0 : 180), 0.95); } }
  if (ev.dust) for (const d0 of ev.dust) w += dust(d0.p, (t - d0.at) / 0.45, d0.s || 1);
  if (ev.bash !== undefined && drawn.M) top += sparks([drawn.M.lhand[0] + 60, drawn.M.lhand[1]], (t - ev.bash) / 0.3, 0.8);
  if (ev.swoosh && drawn.Z) { const u = (t - ev.swoosh.at + 0.15) / 0.35; if (u > 0 && u < 1) top += `<path d="M${drawn.Z.rhand[0] + 200} ${HOME.Z.y - 160} A260 60 0 0 1 ${drawn.Z.rhand[0] - 260} ${HOME.Z.y - 150}" stroke="#fff" stroke-width="${26 * (1 - u)}" fill="none" opacity="${0.8 * (1 - u)}" stroke-linecap="round"/>`; }
  if (ev.bump !== undefined && t > ev.bump) { const u = prog(t, ev.bump, ev.bump + 0.6); top += sparks([540, 1080], u, 0.9); for (let k = 0; k < 6; k++) { const a = k / 6 * 6.28 + 0.3; top += star(540 + Math.cos(a) * 160 * eout(u), 1060 + Math.sin(a) * 120 * eout(u), 2.4 * (1 - u), 1 - u, '#ffe36b'); } }
  w += top;
  const flash = ev.clash.some(h => { const tt = ev.tt ?? t; return tt > h && tt < h + (ev.slowmo ? 0.025 : 0.05); }) ? (ev.slowmo ? 0.4 : 0.55) : 0;
  const sh = c.sh ? `translate(${Math.sin(T * 71) * c.sh},${Math.cos(T * 53) * c.sh})` : '';
  const rot = c.r ? `rotate(${c.r} 540 960)` : '';
  const defs = `<defs><filter id="dof"><feGaussianBlur stdDeviation="${blurBg || 3}"/></filter>${mbF}
    <radialGradient id="vig" cx="50%" cy="48%" r="75%"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#2a0d10" stop-opacity="${ev.slowmo ? 0.65 : 0.42}"/></radialGradient></defs>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${defs}<rect width="1080" height="1920" fill="#f3c48a"/>
    <g ${mbF ? 'filter="url(#mb)"' : ''}><g transform="${rot} ${sh} translate(540,960) scale(${c.z * 1.06}) translate(${-c.c[0]},${-c.c[1]})">${w}</g></g>
    <rect width="1080" height="1920" fill="#ff9a4a" opacity=".07"/><rect width="1080" height="1920" fill="url(#vig)"/>
    ${flash ? `<rect width="1080" height="1920" fill="#fff" opacity="${flash}"/>` : ''}${ev.slowmo ? `<rect width="1080" height="150" fill="#000"/><rect y="1770" width="1080" height="150" fill="#000"/>` : ''}${caption(T)}${transition(T)}</svg>`;
}
function transition(T) { for (let k = 1; k < SH.length; k++) { const d = T - SH[k].start; if (d >= 0 && d < 0.07) return `<rect width="1080" height="1920" fill="#000" opacity="${0.25 * (1 - d / 0.07)}"/>`; } return ''; }
const COL = { V: '#c9a8ff', M: '#ffb04a', Z: '#7be07f', N: '#ffe36b' };
function caption(T) {
  for (let i = 0; i < SH.length; i++) { const sc = SH[i], v = VO[i]; if (!LINES[i][1] || T < sc.vo || T > sc.vo + v + 0.35) continue;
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
