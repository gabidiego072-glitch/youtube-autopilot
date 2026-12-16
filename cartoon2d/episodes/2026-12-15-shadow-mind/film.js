// "What if your shadow had a mind of its own?" Golden-hour park. Shadows are separately posed rigs
// projected on the ground; what a shadow takes vanishes from the real world.
const fs = require('fs');
const R = require('../../lib/rig2.js');
const K = R.K;
const LINES = JSON.parse(fs.readFileSync('lines.json', 'utf8'));
const AMP = JSON.parse(fs.readFileSync('amp.json', 'utf8'));
const VO = AMP.map(a => a.length / 30);
const DUR = [3.6, 3.8, 3.0, 3.6, 2.8, 3.8, 2.4, 2.2, 5.4];
const OFF = [0.3, 0.3, 0.25, 0.3, 0.2, 0.3, 0.3, 0.6, 3.5];
const SH = []; { let a = 0; DUR.forEach((d, i) => { SH.push({ start: a, vo: a + OFF[i], dur: d }); a += d; }); }
const TOTAL = SH[SH.length - 1].start + SH[SH.length - 1].dur;
const t0 = i => SH[i].start;
const img = f => 'data:image/jpeg;base64,' + fs.readFileSync(f).toString('base64');
const WIDE = img('../../backgrounds/park_golden_wide.jpg'), CLOSE = img('../../backgrounds/park_golden_close.jpg');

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
const STY = { V: { shirt: '#ff7a7a', hair: 'bald', stache: 1, cap: '#ff5a6e' }, M: {}, Z: { shirt: '#5cc46a', hair: 'pony' } };
const SEED = { V: 0.4, M: 1.3, Z: 2.1 };
const HOME = { Z: { x: 185, y: 1345, s: 0.9 }, M: { x: 480, y: 1355, s: 0.92 }, V: { x: 850, y: 1300, s: 1.04 } };
function actor(who, st, T) {
  const talk = st.talk ?? talkOf(who, T); const s0 = sacc(T, SEED[who] * 3);
  const look = st.look ? [st.look[0] + s0[0], st.look[1] + s0[1]] : undefined;
  return R.draw({ face: 1, t: T, blink: blinkAt(T, SEED[who]), style: STY[who], talk, vis: 0.5 + 0.5 * Math.sin(T * 21 + SEED[who] * 5),
    browUp: Math.max(0, talk - 0.65) * 30, shadow: 0, ...HOME[who], ...st, look, pose: idle(st.pose, T, SEED[who]) });
}

// ---------- props
function cone(p, s = 1, bite = 0, rot = 0) {
  const scoop = bite < 1 ? `<path d="M-30 -4 Q-34 -46 0 -50 Q34 -46 30 -4 Q15 4 0 -2 Q-15 4 -30 -4Z" transform="translate(0,${bite * 22}) scale(1,${1 - bite * 0.7})" fill="#ff9fbf" stroke="${K}" stroke-width="6" stroke-linejoin="round"/>
    <circle cx="${-8}" cy="${-28 + bite * 20}" r="5" fill="#fff" opacity=".8"/>` : '';
  return `<g transform="translate(${p[0]},${p[1]}) rotate(${rot}) scale(${s})">${scoop}<path d="M-26 -4 L0 58 L26 -4Z" fill="#e9b062" stroke="${K}" stroke-width="6" stroke-linejoin="round"/>
    <path d="M-14 8 L10 30 M0 0 L18 14 M-18 22 L4 44" stroke="#b5762e" stroke-width="4"/></g>`;
}
function cartBack(cx, base) {
  const px = cx + 150, top = base - 800;
  const stripes = [0, 1, 2, 3, 4, 5].map(k => `<path d="M${px - 210 + k * 70} ${top + 140} L${px} ${top} L${px - 210 + (k + 1) * 70} ${top + 140}Z" fill="${k % 2 ? '#fff' : '#ff5a6e'}"/>`).join('');
  return `<g><rect x="${px - 6}" y="${top}" width="12" height="${800 - 150}" fill="#777" stroke="${K}" stroke-width="5"/>
    <path d="M${px - 210} ${top + 140} Q${px} ${top - 20} ${px + 210} ${top + 140}Z" fill="#ff5a6e"/>${stripes}
    <path d="M${px - 210} ${top + 140} Q${px} ${top - 20} ${px + 210} ${top + 140}Z" fill="none" stroke="${K}" stroke-width="8"/>
    <path d="M${px - 210} ${top + 140} q35 24 70 0 q35 24 70 0 q35 24 70 0 q35 24 70 0 q35 24 70 0 q35 24 70 0" fill="#fff" stroke="${K}" stroke-width="6"/>
    <circle cx="${px}" cy="${top - 6}" r="10" fill="#ffd23b" stroke="${K}" stroke-width="5"/></g>`;
}
function cartFront(cx, base) {
  return `<g><rect x="${cx - 150}" y="${base - 176}" width="300" height="140" rx="14" fill="#fff7ef" stroke="${K}" stroke-width="8"/>
    <rect x="${cx - 150}" y="${base - 176}" width="300" height="30" rx="10" fill="#7fd0ff" stroke="${K}" stroke-width="6"/>
    <text x="${cx}" y="${base - 82}" font-family="Luckiest Guy" font-size="44" text-anchor="middle" fill="#ff5a6e" stroke="${K}" stroke-width="3">ICE CREAM</text>
    ${[-90, 0, 90].map((dx, k) => `<circle cx="${cx + dx}" cy="${base - 182}" r="26" fill="${['#ff9fbf', '#fff3c9', '#8a5a3c'][k]}" stroke="${K}" stroke-width="6"/>`).join('')}
    <circle cx="${cx - 100}" cy="${base - 22}" r="26" fill="#555" stroke="${K}" stroke-width="7"/><circle cx="${cx + 100}" cy="${base - 22}" r="26" fill="#555" stroke="${K}" stroke-width="7"/>
    <circle cx="${cx - 100}" cy="${base - 22}" r="8" fill="#ddd"/><circle cx="${cx + 100}" cy="${base - 22}" r="8" fill="#ddd"/></g>`;
}
const star = (x, y, s, o = 1, c = '#fffbe0') => `<path transform="translate(${x},${y}) scale(${s})" d="M0 -12 L3 -3 L12 0 L3 3 L0 12 L-3 3 L-12 0 L-3 -3Z" fill="${c}" opacity="${o}"/>`;
function poof(p, u, s = 1) { if (u < 0 || u > 1) return ''; let o = '';
  for (let k = 0; k < 7; k++) { const a = k / 7 * 6.28; o += `<circle cx="${p[0] + Math.cos(a) * 46 * s * eout(u)}" cy="${p[1] + Math.sin(a) * 36 * s * eout(u) - 20 * u}" r="${(22 - 14 * u) * s}" fill="#fff" stroke="${K}" stroke-width="4" opacity="${1 - u}"/>`; }
  return o + star(p[0], p[1], 2.6 * (1 - u) * s, 1 - u); }
const dust = (p, u) => u < 0 || u > 1 ? '' : [-2, -1, 1, 2].map(k => `<circle cx="${p[0] + k * 40 * (0.4 + u)}" cy="${p[1] - 10 - Math.abs(k) * 5 * u}" r="${18 * (1 - u) + 6}" fill="#f6dcb8" stroke="${K}" stroke-width="3" opacity="${1 - u}"/>`).join('');

// ---------- living shadows: a rig drawn at the origin, projected onto the ground
const KX = 0.36, KY = 0.6;
const proj = (sh, p) => [sh.x + sh.s * (p[0] - KX * p[1]), sh.y - sh.s * KY * p[1]];
function shadow(sh, T) {
  // sh: {x,y,s, pose, face, style, prop:{cone:'r'|'l', coneBite, cap:'head'|'r'}, eyes:0..1, eyeMood, look, op}
  const st = { x: 0, y: 0, s: 1, face: sh.face || 1, pose: sh.pose, fx: R.FACES.happy, t: T, style: { ...sh.style, cap: sh.prop && sh.prop.cap === 'head' ? sh.style.cap : null }, ik: sh.ik };
  const d = R.draw(st);
  let props = '';
  if (sh.prop && sh.prop.cone) props += cone(sh.prop.cone === 'r' ? d.rhand : d.lhand, 1, sh.prop.coneBite || 0);
  if (sh.prop && sh.prop.cap === 'r') props += `<g transform="translate(${d.rhand[0]},${d.rhand[1] + 40}) rotate(${-20})">${R.capSvg('#000', 1)}</g>`;
  const m = `matrix(${sh.s},0,${-sh.s * KX},${-sh.s * KY},${sh.x},${sh.y})`;
  let svg = `<g opacity="${(sh.op ?? 1) * 0.5}" style="mix-blend-mode:multiply"><g filter="url(#sil)"><g transform="${m}">${d.svg}${props}</g></g></g>`;
  if (sh.eyes > 0) { // living eyes, drawn upright on the shadow's head
    const h = proj(sh, d.head), e = sh.eyes, r = 34 * sh.s, L = sh.look || [0, 0];
    const eye = dx => sh.eyeMood === 'happy' ? `<path d="M${h[0] + dx - r} ${h[1] + 6} Q${h[0] + dx} ${h[1] - r * 1.2} ${h[0] + dx + r} ${h[1] + 6}" stroke="#fff" stroke-width="${10 * sh.s}" fill="none" stroke-linecap="round" opacity="${e}"/>`
      : `<g transform="translate(${h[0] + dx},${h[1]}) scale(1,${e})"><ellipse rx="${r}" ry="${r * 1.2}" fill="#fff"/><circle cx="${L[0] * r * 0.4}" cy="${L[1] * r * 0.4}" r="${r * 0.5}" fill="#2a1022"/>
          ${sh.eyeMood === 'sly' ? `<rect x="${-r - 2}" y="${-r * 1.3}" width="${2 * r + 4}" height="${r * 0.9}" fill="#4b2340"/>` : ''}</g>`;
    svg += `<g filter="url(#glow)">${eye(-44 * sh.s)}${eye(44 * sh.s)}</g>`;
  }
  return { svg, d, hand: k => proj(sh, k === 'r' ? d.rhand : d.lhand), head: proj(sh, d.head) };
}

// ---------- light
const SUN = [141, 485];
function sunFx(T) {
  const rays = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11].map(k => { const a = k / 12 * 6.28 + T * 0.05; return `<path d="M${SUN[0]} ${SUN[1]} L${SUN[0] + Math.cos(a - 0.05) * 1400} ${SUN[1] + Math.sin(a - 0.05) * 1400} L${SUN[0] + Math.cos(a + 0.05) * 1400} ${SUN[1] + Math.sin(a + 0.05) * 1400}Z" fill="#fff2c0" opacity=".06"/>`; }).join('');
  let motes = ''; for (let k = 0; k < 26; k++) { const u = (T * 0.05 + hash(k)) % 1; const x = hash(k + 1) * 1080 + Math.sin(T * 0.5 + k) * 25; const y = 300 + hash(k + 2) * 1300 - u * 200;
    motes += `<circle cx="${x}" cy="${y}" r="${1.5 + hash(k + 4) * 2.5}" fill="#fff4cf" opacity="${0.5 * Math.abs(Math.sin(T * 1.2 + k))}"/>`; }
  return `<radialGradient id="sg"><stop offset="0" stop-color="#fff6c8" stop-opacity=".7"/><stop offset="1" stop-color="#ffcf70" stop-opacity="0"/></radialGradient>
    <circle cx="${SUN[0]}" cy="${SUN[1]}" r="${420 + Math.sin(T * 1.3) * 20}" fill="url(#sg)"/>${rays}${motes}`;
}

// ---------- shots
const P = n => R.POSES[n];
function shot(i, t, T) {
  const ch = {}, sh = {}; let cam, plate = false, over = '', top = '';
  const base = who => ({ pose: P('stand'), fx: R.FACES.happy, look: [0.3, 0] });
  const mirror = (who, a, extra = {}) => ({ x: (a.x ?? HOME[who].x), y: HOME[who].y, s: HOME[who].s, face: a.face || 1, pose: a.pose, style: STY[who], ...extra });
  ch.Z = { ...base('Z'), look: [0.5, 0] }; ch.M = { ...base('M'), look: [0.8, -0.2] }; ch.V = { ...base('V'), face: -1, look: [-0.6, 0.2] };
  switch (i) {
    case 0: { // hook: Max's shadow opens its eyes and waves at us
      ch.M = { pose: poseLag([[0, 'stand']], t), fx: faceAt([[0, 'happy']], t), look: [0.8, -0.1], talk: 0 };
      sh.M = mirror('M', ch.M, { pose: t > 0.9 && t < 2.2 ? waveArm(poseLag([[0, 'stand'], [0.9, 'wave'], [2.1, 'stand']], t), T) : poseLag([[0, 'stand'], [0.9, 'wave'], [2.1, 'stand']], t),
        eyes: t < 2.2 ? back(prog(t, 0.5, 0.8)) : 1 - prog(t, 2.2, 2.35), eyeMood: t > 1.0 && t < 2.0 ? 'happy' : '', look: [0, -0.4] });
      cam = { z: track([[0, 2.0], [2.4, 1.9], [3.3, 1.55]], t), c: track([[0, [620, 1600]], [2.4, [620, 1590]], [3.3, [520, 1060]]], t) };
      break;
    }
    case 1: { // vendor hands over a strawberry cone
      const give = [2.1, 2.45];
      ch.V = { face: -1, pose: gest(poseLag([[0, 'stand'], [0.9, 'holdc'], [1.7, 'offer'], [2.7, 'stand']], t), talkOf('V', T), T, 'la'), fx: faceAt([[0, 'happy'], [0.6, 'grin']], t), look: [-0.8, 0.2] };
      ch.M = { pose: poseLag([[0, 'stand'], [1.8, 'offer'], [2.55, 'holdc']], t), fx: faceAt([[0, 'happy'], [1.6, 'grin']], t), look: [1, -0.3], hands: { r: 'open' } };
      ch.V.cone = t < give[0] && t > 0.9 ? 'r' : null; ch.M.cone = t > give[1] ? 'r' : null;
      ch.coneFly = t >= give[0] && t <= give[1] ? ease(prog(t, ...give)) : null;
      sh.M = mirror('M', ch.M, { prop: { cone: ch.M.cone } });
      sh.V = mirror('V', ch.V, { face: -1, prop: { cap: 'head' } });
      cam = { z: track([[0, 1.42], [3.8, 1.5]], t), c: track([[0, [670, 1090]], [3.8, [665, 1080]]], t) };
      break;
    }
    case 2: { // "Thanks!" ...the shadow snatches its cone. The real one vanishes.
      const grab = 0.9, gone = 1.05;
      ch.M = { pose: poseLag([[0, 'holdc'], [0.55, 'lick'], [1.35, 'holdc'], [1.7, 'shock']], t), fx: faceAt([[0, 'grin'], [0.55, 'laugh'], [1.25, 'curious'], [1.7, 'shock']], t),
        look: t < 1.4 ? [0.6, -0.2] : [0.5, 0.9], hands: { r: t > gone ? 'open' : 'mitt' }, talk: t > 1.2 && t < 1.4 ? 0.5 : undefined };
      ch.M.cone = t < gone ? 'r' : null;
      const shP = t < grab - 0.15 ? ch.M.pose : poseLag([[0, 'lick'], [grab - 0.15, 'lick'], [grab + 0.2, 'lickL']], t);
      sh.M = mirror('M', ch.M, { pose: shP, prop: { cone: t < grab + 0.05 ? 'r' : 'l' }, eyes: back(prog(t, 0.7, 0.85)), eyeMood: t < grab + 0.2 ? 'sly' : 'happy', look: [-0.6, 0] });
      over = ch.M && t > gone ? '__poofM' : '';
      plate = true;
      cam = { z: track([[0, 1.65], [1.0, 1.7], [1.7, 1.8]], t), c: track([[0, [560, 1240]], [1.7, [560, 1225]]], t), sh: t > gone && t < gone + 0.15 ? 5 : 0 };
      break;
    }
    case 3: { // Zoe points: "your shadow just stole your ice cream" -> tilt down: the shadow licks it
      ch.Z = { pose: gest(poseLag([[0, 'stand'], [0.25, 'point_down']], t), talkOf('Z', T) * 0.6, T, 'la'), fx: faceAt([[0, 'shock'], [0.4, 'curious']], t), look: [0.8, 0.8], hands: { r: 'point' } };
      ch.M = { pose: P('shock'), fx: R.FACES.shock, look: [0.4, 0.9], hands: { r: 'open', l: 'open' } };
      const bite = clamp((t - 1.6) / 1.8) * 0.85;
      sh.M = mirror('M', ch.M, { pose: { ...P('lickL'), head: -6 + Math.sin(t * 9) * 6 }, prop: { cone: 'l', coneBite: bite }, eyes: 1, eyeMood: 'happy' });
      plate = t < 1.55;
      cam = { z: track([[0, 1.8], [1.5, 1.86], [1.95, 1.8]], t), c: track([[0, [270, 1090]], [1.5, [270, 1080]], [1.95, [610, 1580]]], t) };
      break;
    }
    case 4: { // "Hey! Give it back!" — stomping on his own shadow (it always slips away)
      const hops = [0.9, 1.45, 2.0];
      let lift = 0, xo = 0; for (const h of hops) { const u = (t - h) / 0.4; if (u > 0 && u < 1) lift = Math.sin(u * Math.PI) * 90; if (t > h) xo += 0; }
      const fwd = track([[0, 0], [0.9, 0], [2.4, 70]], t);
      ch.M = { y: HOME.M.y + fwd - lift, pose: poseLag([[0, 'fists'], [0.85, 'stomp']], t), fx: R.FACES.angry, look: [0.4, 0.8], hands: { l: 'fist', r: 'fist' } };
      sh.M = mirror('M', ch.M, { y: HOME.M.y + fwd, pose: { ...P('lickL'), torso: Math.sin(t * 7) * 22 }, prop: { cone: 'l', coneBite: 0.85 }, eyes: 1, eyeMood: 'happy' });
      over = hops.map(h => dust([HOME.M.x, HOME.M.y + fwd + 8], (t - h - 0.4) / 0.4)).join('');
      plate = true;
      cam = { z: 1.6, c: [560, 1320], sh: hops.some(h => t > h + 0.38 && t < h + 0.5) ? 7 : 0 };
      break;
    }
    case 5: { // vendor laughs... his shadow lifts his cap off. The real cap: poof.
      const grab = 2.0, gone = 2.45;
      ch.V = { face: -1, pose: poseLag([[0, 'belly'], [2.7, 'stand']], t), fx: faceAt([[0, 'laugh'], [2.7, 'curious']], t), look: [-0.4, 0.3], nocap: t > gone, y: HOME.V.y - (t < 2.6 ? Math.abs(Math.sin(t * 12)) * 5 : 0) };
      const shP = poseLag([[0, 'belly'], [1.5, 'belly'], [grab - 0.3, 'grabcap'], [3.1, 'stand']], t);
      sh.V = mirror('V', ch.V, { face: -1, pose: shP, eyes: back(prog(t, 1.2, 1.4)), eyeMood: t > gone ? 'happy' : 'sly', look: [0.5, -0.3],
        prop: { cap: t < grab ? 'head' : t < 3.1 ? 'r' : 'head' } });
      over = t > gone ? '__poofV' : '';
      plate = true;
      cam = { z: track([[0, 1.6], [2.4, 1.66], [2.6, 1.6]], t), c: track([[0, [880, 1200]], [3.8, [885, 1200]]], t), sh: t > gone && t < gone + 0.15 ? 5 : 0 };
      ch.glint = (t - 2.95) / 0.35;
      break;
    }
    case 6: { // "Uh... sir? Your hat."
      ch.Z = { pose: gest(poseLag([[0, 'stand'], [0.3, 'point']], t), talkOf('Z', T) * 0.6, T, 'la'), fx: R.FACES.curious, look: [1, -0.4], hands: { r: 'point' } };
      ch.M = { pose: P('shock'), fx: R.FACES.worry, look: [1, -0.3], hands: { r: 'open', l: 'open' } };
      ch.V = { face: -1, pose: P('stand'), fx: R.FACES.curious, look: [-0.8, 0.2], nocap: true };
      sh.M = mirror('M', ch.M, { pose: P('lickL'), prop: { cone: 'l', coneBite: 0.9 }, eyes: 1, eyeMood: 'happy' });
      sh.Z = mirror('Z', ch.Z);
      plate = true;
      cam = { z: track([[0, 1.55], [2.4, 1.62]], t), c: [360, 1150] };
      break;
    }
    case 7: { // the vendor feels his bald head: "My lucky hat?!"
      ch.V = { face: -1, pose: poseLag([[0, 'stand'], [0.15, 'sheepish']], t), fx: faceAt([[0, 'curious'], [0.5, 'shock']], t), look: [0, -0.9], nocap: true, sweat: 1 };
      plate = true;
      const on = SH[7].vo - t0(7);
      cam = { z: (t > on ? 2.15 : 1.95) + (t > on ? 0.12 * Math.exp(-(t - on) * 6) : 0), c: [850, 900], sh: t > on && t < on + 0.2 ? 6 : 0 };
      ch.glint = (t - 0.2) / 0.35;
      break;
    }
    case 8: { // all three shadows wake up, wave... and stroll off into the sunset
      const leave = [1.5, 4.6];
      ch.Z = { pose: poseLag([[0, 'stand'], [0.6, 'shock'], [3.4, 'shrug']], t), fx: faceAt([[0, 'curious'], [0.6, 'shock'], [3.3, 'worry']], t), look: t < 1.5 ? [0.5, 0.9] : [-0.6, -0.3] };
      ch.M = { pose: gest(poseLag([[0, 'shock'], [3.3, 'shrug']], t), talkOf('M', T) * 0.5, T, ''), fx: faceAt([[0, 'shock'], [3.3, 'worry']], t), look: t < 1.5 ? [0.4, 0.9] : t < 3.2 ? [-0.8, -0.3] : [0.2, 0.1], hands: { l: 'open', r: 'open' } };
      ch.V = { face: -1, pose: poseLag([[0, 'sheepish'], [2.0, 'shrug']], t), fx: faceAt([[0, 'shock'], [2.0, 'sheepish']], t), look: t < 1.5 ? [-0.4, 0.9] : [-0.9, -0.3], nocap: true };
      const u = ease(prog(t, ...leave));
      const dest = { Z: [230, 1222], M: [320, 1216], V: [410, 1224] };
      for (const who of ['Z', 'M', 'V']) {
        const h = HOME[who], k = { Z: 0, M: 0.15, V: 0.3 }[who];
        const uu = ease(prog(t, leave[0] + k, leave[1] + k * 0.5));
        let pose = t < 0.9 ? R.POSES.stand : waveArm(R.POSES.wave, T + k);
        if (uu > 0) pose = walk(R.POSES.wave, T * 0.9 + k, 16);
        sh[who] = { x: lerp(h.x, dest[who][0], uu), y: lerp(h.y, dest[who][1], uu), s: h.s * lerp(1, 0.28, uu), face: who === 'V' ? -1 : 1, pose: waveArm(pose, T + k), style: STY[who],
          eyes: back(prog(t, 0.3 + k, 0.5 + k)), eyeMood: 'happy', op: 1 - prog(t, 4.3, 5.1),
          prop: who === 'M' ? { cone: 'l', coneBite: 0.9 } : who === 'V' ? { cap: 'head' } : {} };
      }
      cam = { z: track([[0, 1.25], [4.6, 1.08]], t), c: track([[0, [540, 1230]], [4.6, [500, 1100]]], t) };
      top = sunFlare(t);
      break;
    }
  }
  return { cam, ch, sh, plate, over, top };
}
const sunFlare = t => '';

function frame(T) {
  let i = SH.length - 1; for (let k = 0; k < SH.length; k++) if (T < SH[k].start + SH[k].dur) { i = k; break; }
  const t = T - SH[i].start; const s = shot(i, t, T); const c = { ...s.cam };
  c.c = [c.c[0] + Math.sin(T * 0.7) * 3, c.c[1] + Math.sin(T * 0.9) * 2.5];
  // motion blur from camera speed
  const n = shot(i, Math.min(t + 1 / 30, SH[i].dur - 0.001), T + 1 / 30).cam;
  const vx = (n.c[0] - s.cam.c[0]) * c.z, vy = (n.c[1] - s.cam.c[1]) * c.z, vz = (n.z - s.cam.z) * 260;
  const mb = Math.min(20, Math.hypot(vx, vy, vz) * 0.35);
  const mbF = mb > 2 ? `<filter id="mb" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="${Math.abs(vx) > Math.abs(vy) ? mb : mb * 0.15} ${Math.abs(vy) >= Math.abs(vx) ? mb : mb * 0.15}"/></filter>` : '';
  let plateSvg = '';
  if (s.plate) { // blurred close plate, aligned so its kerb sits on the world kerb
    const curbS = 960 + (1198 - c.c[1]) * c.z, k = Math.max(1.16, (1920 - curbS) / 537 + 0.05);
    const w = 941 * k, h = 1672 * k, x = 540 - w / 2 - (c.c[0] - 540) * 0.25, y = curbS - 1135 * k;
    plateSvg = `<image href="${CLOSE}" x="${x}" y="${y}" width="${w}" height="${h}" preserveAspectRatio="none" filter="url(#dof)"/>`;
  }
  let w = s.plate ? '' : `<image href="${WIDE}" x="-70" y="-124" width="1220" height="2168" preserveAspectRatio="none"/>`;
  if (!s.plate) w += sunFx(T);
  // shadows on the ground (cart's too)
  w += `<path d="M${HOME.V.x - 150} ${HOME.V.y + 30} L${HOME.V.x + 150} ${HOME.V.y + 30} L${HOME.V.x + 330} ${HOME.V.y + 330} L${HOME.V.x + 60} ${HOME.V.y + 330}Z" fill="#4b2340" opacity=".32" style="mix-blend-mode:multiply"/>`;
  const shadows = {};
  for (const who of ['V', 'Z', 'M']) {
    const sp = s.sh[who] || (s.ch[who] ? { x: s.ch[who].x ?? HOME[who].x, y: HOME[who].y, s: HOME[who].s, face: s.ch[who].face || 1, pose: s.ch[who].pose, style: { ...STY[who], cap: s.ch[who].nocap ? null : STY[who].cap },
      prop: { cone: s.ch[who].cone, cap: s.ch[who].nocap ? null : 'head' } } : null);
    if (!sp) continue;
    if (!sp.prop) sp.prop = {};
    if (who === 'V' && sp.prop.cap === undefined) sp.prop.cap = 'head';
    shadows[who] = shadow(sp, T); w += shadows[who].svg;
  }
  // vendor behind the cart, kids in front
  const drawn = {};
  w += cartBack(HOME.V.x - 30, HOME.V.y + 40);
  if (s.ch.V) { drawn.V = actor('V', s.ch.V, T); w += drawn.V.svg; }
  w += cartFront(HOME.V.x - 30, HOME.V.y + 40);
  if (s.ch.V && s.ch.V.cone) w += cone(drawn.V.rhand, 1.0);
  for (const who of ['Z', 'M']) if (s.ch[who]) { drawn[who] = actor(who, s.ch[who], T); w += `<ellipse cx="${HOME[who].x}" cy="${HOME[who].y + 4}" rx="70" ry="12" fill="#4b2340" opacity=".25"/>` + drawn[who].svg;
    if (s.ch[who].cone) w += cone(drawn[who].rhand, 0.95); }
  if (s.ch.coneFly != null && drawn.V && drawn.M) { const p = L2(drawn.V.rhand, drawn.M.rhand, s.ch.coneFly); w += cone([p[0], p[1] - Math.sin(s.ch.coneFly * Math.PI) * 40], 1); }
  if (s.over === '__poofM' && drawn.M) w += poof(drawn.M.rhand, (t - 1.05) / 0.5);
  if (s.over === '__poofV' && drawn.V) w += poof([drawn.V.head[0], drawn.V.head[1] - 120], (t - 2.45) / 0.55, 1.4);
  else if (s.over && !s.over.startsWith('__')) w += s.over;
  if (s.ch.glint !== undefined && drawn.V) { const g = s.ch.glint; if (g > 0 && g < 1) w += star(drawn.V.head[0] - 40, drawn.V.head[1] - 100, Math.sin(g * Math.PI) * 3.4); }
  // sparkles trailing departing shadows
  if (i === 8) for (const who of ['Z', 'M', 'V']) if (shadows[who]) { const h = shadows[who].head; for (let k = 0; k < 4; k++) { const a = ((T * 30 + k * 6) % 20) / 20; w += star(h[0] + Math.sin(k * 7 + T) * 50, h[1] + 30 * a, 1.2 * (1 - a), 1 - a); } }
  const sh = c.sh ? `translate(${Math.sin(T * 71) * c.sh},${Math.cos(T * 53) * c.sh})` : '';
  const defs = `<defs><filter id="sil" x="-20%" y="-20%" width="140%" height="140%"><feFlood flood-color="#4b2340"/><feComposite in2="SourceAlpha" operator="in"/><feGaussianBlur stdDeviation="1.6"/></filter>
    <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur in="SourceGraphic" stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <filter id="dof"><feGaussianBlur stdDeviation="3"/></filter>${mbF}
    <radialGradient id="vig" cx="50%" cy="48%" r="75%"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#2a0d10" stop-opacity=".42"/></radialGradient></defs>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${defs}<rect width="1080" height="1920" fill="#f3c48a"/>
    <g ${mbF ? 'filter="url(#mb)"' : ''}>${plateSvg}<g transform="${sh} translate(540,960) scale(${c.z}) translate(${-c.c[0]},${-c.c[1]})">${w}</g></g>
    <rect width="1080" height="1920" fill="#ff9a4a" opacity=".06"/><rect width="1080" height="1920" fill="url(#vig)"/>${hook(T)}${caption(T)}${transition(T)}</svg>`;
}
function transition(T) { for (let k = 1; k < SH.length; k++) { const d = T - SH[k].start; if (d >= 0 && d < 0.07) return `<rect width="1080" height="1920" fill="#000" opacity="${0.25 * (1 - d / 0.07)}"/>`; } return ''; }
// the hook question, written big in the first shot
function hook(T) {
  if (T > SH[0].start + 3.3) return '';
  const words = LINES[0][1].split(' '), v = VO[0], st = SH[0].vo; let o = '';
  const rows = [words.slice(0, 4), words.slice(4)];
  let idx = 0;
  rows.forEach((row, r) => { let spans = ''; row.forEach(wd => { const at = st + idx / words.length * v; const a = clamp((T - at) / 0.12);
      spans += `<tspan opacity="${a}" fill="${/shadow|mind/i.test(wd) ? '#ffe36b' : '#fff'}">${wd} </tspan>`; idx++; });
    o += `<text x="540" y="${1340 + r * 112}" font-family="Luckiest Guy" font-size="${r ? 92 : 84}" text-anchor="middle" stroke="#2a0d10" stroke-width="16" paint-order="stroke" stroke-linejoin="round">${spans}</text>`; });
  const fade = 1 - clamp((T - SH[0].start - 2.9) / 0.4);
  return `<g opacity="${fade}">${o}</g>`;
}
const COL = { V: '#ff9a9a', M: '#ffb04a', Z: '#7be07f', N: '#ffe36b' };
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
