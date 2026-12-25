// "What if your ECHO answered back?" In the canyon Max shouts... and a blue Max climbs up to complain about the noise. Zoe
// says she is the best dancer; her pink echo disagrees. Then every echo climbs out, and one of them wakes up the BIG one.
const S = require('../../lib/stage.js');
const A = require('../../lib/interact.js');
const O = require('../../lib/outfits.js');
const { K, clamp, ease, eout, ein, back, lerp, L2, prog, bell, hash, ring, track, arc, POS, poseAt, poseLag, faceAt, gest, R } = S;
const DUR = [2.45, 1.95, 2.6, 2.1, 3.0, 3.4, 3.4, 1.95, 3.7, 3.3];
const OFF = [0.15, 0.3, 0.55, 0.45, 0.6, 0.35, 0.5, 0.35, 0.95, 0.3];
const GROUND = 1790, RAIL = 1494, EDGE = 1600; // where the kids stand; the top rail; under this height a thing behind the fence is hidden
const STY = { Z: { shirt: '#7c5cff', hair: 'pony' }, M: { shirt: '#ff8a1f' }, G: O.JOBS.ranger.style, E: { shirt: '#ff8a1f' }, F: { shirt: '#7c5cff', hair: 'pony' } };
const HOME = { M: { x: 340, y: GROUND, s: 0.95, face: 1 }, Z: { x: 140, y: GROUND - 14, s: 0.95, face: 1 }, G: { x: 900, y: GROUND, s: 1.0, face: -1 }, E: { x: 700, y: 1770, s: 0.95, face: -1, ghost: 'blue' }, F: { x: 780, y: 1770, s: 0.95, face: -1, ghost: 'pink' } };
const gh = (n, d, l) => { const row = k => [0.3, 0.55, 0.15].map(w => (w * (l[k] - d[k])).toFixed(3)).join(' ') + ` 0 ${d[k]}`; return `<filter id="ghost_${n}" x="-30%" y="-30%" width="160%" height="160%"><feColorMatrix type="matrix" values="${row(0)} ${row(1)} ${row(2)} 0 0 0 1 0" result="c"/><feGaussianBlur in="c" stdDeviation="16" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="c"/></feMerge></filter>`; }; // ink -> d, white -> l, and a glow
const DEFS = gh('blue', [0.02, 0.12, 0.42], [0.66, 0.93, 1]) + gh('pink', [0.42, 0.03, 0.3], [1, 0.8, 0.95]) + gh('green', [0.02, 0.3, 0.16], [0.76, 1, 0.78]) + gh('gold', [0.44, 0.22, 0], [1, 0.95, 0.62]);
const RL = 'M-90 1556 Q420 1456 960 1524', RL2 = 'M-90 1622 Q420 1520 960 1586';
const fence = (() => { const post = (x, y, h) => `<path d="M${x - 26} ${y} h52 v${h} h-52z" fill="#8a5a34" stroke="${K}" stroke-width="8" stroke-linejoin="round"/><path d="M${x - 26} ${y} l10 -14 h50 l-8 14z" fill="#b98252" stroke="${K}" stroke-width="7" stroke-linejoin="round"/><path d="M${x + 10} ${y + 24} v${h - 50}" stroke="#6b4224" stroke-width="7" stroke-linecap="round"/>`;
  return `${[RL2, RL].map(d => `<path d="${d}" stroke="${K}" stroke-width="42" fill="none"/><path d="${d}" stroke="#a87246" stroke-width="27" fill="none"/>`).join('')}<path d="M-90 1549 Q420 1449 960 1517" stroke="#d09a68" stroke-width="7" fill="none"/>${post(75, 1482, 170)}${post(342, 1448, 172)}${post(670, 1448, 164)}${post(900, 1472, 164)}`; })();
// a shout: arcs that fly out of a mouth and grow
const shout = (x, y, u, a, reach = 520, col = '#ffffff', n = 4, w = 15) => { let o = ''; for (let k = 0; k < n; k++) { const q = u * 1.35 - k * 0.13; if (q <= 0 || q >= 1) continue; const r = 40 + reach * eout(q), sp = 0.55, p = b => [x + Math.cos(a + b) * r, y + Math.sin(a + b) * r].map(v => v.toFixed(1)); const d = `M${p(-sp)} A${r.toFixed(1)} ${r.toFixed(1)} 0 0 1 ${p(sp)}`; o += `<path d="${d}" stroke="${K}" stroke-width="${(w + 9) * (1 - q * 0.6)}" fill="none" stroke-linecap="round" opacity="${(1 - q * q).toFixed(2)}"/><path d="${d}" stroke="${col}" stroke-width="${w * (1 - q * 0.6)}" fill="none" stroke-linecap="round" opacity="${(1 - q * q).toFixed(2)}"/>`; } return o; };
const cup = (x, y, s = 0.95, f = 1) => ({ l: [x + f * 92 * s, y - 326 * s], r: [x + f * 142 * s, y - 392 * s] }); // hands round the mouth
// the BIG one: a hill with pines on its head... that has eyes
function giant(x, y, s, { T, lid = 1, talk = 0, look = [0, 0], brow = 0, smile = 0.6, rot = 0 }) {
  const eye = ex => { const c = clamp(lid); return `<path d="M${ex - 92} -60 Q${ex} -150 ${ex + 92} -60 Q${ex + 80} 44 ${ex} 52 Q${ex - 80} 44 ${ex - 92} -60Z" fill="#7c3a22" stroke="${K}" stroke-width="12" stroke-linejoin="round"/><clipPath id="ge${ex}"><ellipse cx="${ex}" cy="-36" rx="70" ry="70"/></clipPath><ellipse cx="${ex}" cy="-36" rx="70" ry="70" fill="#fff8e6" stroke="${K}" stroke-width="10"/><g clip-path="url(#ge${ex})"><circle cx="${ex + look[0] * 28}" cy="${-36 + look[1] * 26}" r="37" fill="#4c9b57" stroke="${K}" stroke-width="7"/><circle cx="${ex + look[0] * 28}" cy="${-36 + look[1] * 26}" r="19" fill="${K}"/><circle cx="${ex + look[0] * 28 + 12}" cy="${-50 + look[1] * 26}" r="9" fill="#fff"/><rect x="${ex - 90}" y="-190" width="180" height="${84 + 146 * c}" fill="#d97a42" stroke="${K}" stroke-width="11"/><path d="M${ex - 60} ${-120 + 146 * c - 20} h50 M${ex + 10} ${-120 + 146 * c - 34} h40" stroke="#b85c32" stroke-width="7" stroke-linecap="round"/></g>`; };
  const m = talk, pine = (px, py, q) => `<g transform="translate(${px},${py}) scale(${q}) rotate(${Math.sin(T * 2 + px) * 2 + rot * 0.6})"><path d="M0 10 V-30" stroke="${K}" stroke-width="26"/><path d="M0 10 V-30" stroke="#7a4a24" stroke-width="13"/>${[0, 58, 112].map((d, k) => `<path d="M0 ${-120 - d} L${74 - k * 16} ${-20 - d} Q0 ${-4 - d} ${-74 + k * 16} ${-20 - d}Z" fill="${['#2f7d4a', '#378c54', '#42a063'][k]}" stroke="${K}" stroke-width="9" stroke-linejoin="round"/>`).join('')}</g>`;
  const br = (bx, f) => `<g transform="translate(${bx},${-158 - brow}) rotate(${f * (6 - brow * 0.2)})"><path d="M-96 16 Q-90 -30 -40 -26 Q-10 -50 30 -28 Q84 -36 96 12 Q60 34 20 20 Q-20 36 -50 20 Q-80 32 -96 16Z" fill="#7cb84a" stroke="${K}" stroke-width="10" stroke-linejoin="round"/><path d="M-60 0 q14 -12 30 -2 M14 -4 q16 -12 34 0" stroke="#b9e27a" stroke-width="8" fill="none" stroke-linecap="round"/></g>`;
  return `<g transform="translate(${x},${y}) scale(${s}) rotate(${rot})">${pine(-190, -330, 0.9)}${pine(30, -396, 1.25)}${pine(210, -326, 0.8)}
    <path d="M-520 900 L-560 560 L-420 420 L-384 130 L-342 -160 L-226 -326 L-30 -392 L196 -342 L330 -184 L380 110 L424 410 L566 540 L540 900Z" fill="#d97a42" stroke="${K}" stroke-width="15" stroke-linejoin="round"/>
    <path d="M330 -184 L380 110 L424 410 L566 540 L540 900 L300 900 L280 480 L300 160 L236 -60 L196 -342Z" fill="#b2562f"/><path d="M-342 -160 L-226 -326 L-60 -384 L-120 -250 L-250 -190 L-300 60 L-368 60Z" fill="#f0a163"/><path d="M-420 420 L-300 470 L-330 640 L-560 560Z" fill="#f0a163"/><path d="M-300 470 L-270 900 M280 480 L200 640 M-150 -290 L-90 -230 L-110 -190 M150 -300 L110 -240 L130 -200 M-340 260 L-280 300 M320 250 L270 330" stroke="#8f4223" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M-236 -318 Q-240 -374 -170 -366 Q-120 -420 -30 -412 Q80 -428 130 -376 Q206 -384 208 -326 Q170 -292 130 -318 Q100 -286 60 -322 Q0 -290 -50 -326 Q-110 -286 -150 -320 Q-200 -290 -236 -318Z" fill="#8cc653" stroke="${K}" stroke-width="11" stroke-linejoin="round"/>
    ${eye(-150)}${eye(150)}${br(-150, -1)}${br(150, 1)}
    <path d="M-54 40 L-22 -96 Q0 -112 22 -96 L60 40 Q76 104 0 112 Q-76 104 -54 40Z" fill="#ec9a5c" stroke="${K}" stroke-width="12" stroke-linejoin="round"/><path d="M22 -90 L58 40 Q70 98 10 108 Q36 40 22 -90Z" fill="#c06636"/>
    <path d="M-196 ${196 - 30 * smile} Q0 ${214 + 40 * smile} 196 ${196 - 30 * smile} Q${190} ${230 + 210 * m} 0 ${236 + 250 * m} Q-190 ${230 + 210 * m} -196 ${196 - 30 * smile}Z" fill="#5a2318" stroke="${K}" stroke-width="13" stroke-linejoin="round"/>${m > 0.08 ? `<path d="M-120 ${208 + 6 * smile} l8 44 h56 l6 -34z M14 ${214 + 24 * smile} l6 34 h54 l8 -44z" fill="#fff1d6" stroke="${K}" stroke-width="8" stroke-linejoin="round"/><path d="M-90 ${244 + 200 * m} Q0 ${170 + 200 * m} 90 ${244 + 200 * m} Q0 ${250 + 236 * m} -90 ${244 + 200 * m}Z" fill="#e2705a"/>` : ''}
    <path d="M-60 ${300 + 250 * m} Q-70 ${380 + 230 * m} -20 ${400 + 230 * m} Q0 ${450 + 230 * m} 26 ${398 + 230 * m} Q76 ${380 + 230 * m} 62 ${298 + 250 * m} Q0 ${330 + 250 * m} -60 ${300 + 250 * m}Z" fill="#7cb84a" stroke="${K}" stroke-width="10" stroke-linejoin="round"/></g>`;
}
const zzz = (x, y, T) => [0, 1, 2].map(k => { const u = (T * 0.45 + k / 3) % 1; return `<text x="${x + 150 * u + 24 * Math.sin(u * 9)}" y="${y - 260 * u}" font-family="Luckiest Guy" font-size="${50 + 60 * u}" fill="#fff" stroke="${K}" stroke-width="12" paint-order="stroke" opacity="${Math.sin(u * Math.PI)}">Z</text>`; }).join('');
const mug = (x, y, s, T, r = 0) => `<g transform="translate(${x},${y}) scale(${s}) rotate(${r})"><path d="M84 -130 q96 0 84 74 q-14 66 -96 58" stroke="${K}" stroke-width="40" fill="none"/><path d="M84 -130 q96 0 84 74 q-14 66 -96 58" stroke="#3f7fe0" stroke-width="20" fill="none"/><path d="M-100 -180 H100 L88 12 Q0 36 -88 12Z" fill="#3f7fe0" stroke="${K}" stroke-width="11" stroke-linejoin="round"/><path d="M-84 -150 L-76 -10" stroke="#7fb0ff" stroke-width="14" stroke-linecap="round"/><ellipse cx="0" cy="-180" rx="100" ry="22" fill="#6b3a1c" stroke="${K}" stroke-width="10"/><path d="M-26 -64 a26 26 0 0 1 26 -20 a26 26 0 0 1 26 20 q0 26 -26 46 q-26 -20 -26 -46z" fill="#fff"/>${[-40, 0, 40].map((q, k) => `<path d="M${q} -206 q-18 -30 0 -58 q18 -28 0 -58" stroke="#fff" stroke-width="13" fill="none" stroke-linecap="round" opacity="${(0.55 + 0.3 * Math.sin(T * 4 + k)).toFixed(2)}"/>`).join('')}</g>`;
const paw = (x, y, s, f = 1) => `<g transform="translate(${x},${y}) scale(${s * f},${s})"><path d="M-40 700 L-90 120 Q-110 20 -30 0 H90 Q150 10 140 90 L160 700Z" fill="#d97a42" stroke="${K}" stroke-width="13" stroke-linejoin="round"/>${[0, 1, 2].map(k => `<rect x="-116" y="${-6 + k * 58}" width="176" height="56" rx="26" fill="${k === 1 ? '#e58d52' : '#ec9a5c'}" stroke="${K}" stroke-width="11"/>`).join('')}</g>`;

function shot(i, t, T, X) {
  const ch = {}, back0 = [], mid = [fence], fx = [], over = []; let cam, shake = 0, soft = 0.5, order, bg;
  const talk = w => X.talkOf(w, T), H = (x, y = GROUND, s = 0.95) => [x, y - 433 * s];
  // an echo that hangs from the rail: rises u = 0..1, hands on the wood
  const hang = (x, u, o = {}) => ({ x, y: lerp(2230, 1772, u), clipY: EDGE, front: 0, pose: POS.stand, ik: { l: [x - 104, RAIL + 14 + 60 * (1 - u)], r: [x + 104, RAIL + 14 + 60 * (1 - u)] }, shadow: false, ...o });
  switch (i) {
    case 0: { // hook: Max shouts into the canyon; behind the fence, somebody blue is listening
      const u = prog(t, 0.2, 1.0), u2 = prog(t, 1.05, 1.9), pk = back(prog(t, 0.75, 1.1)), hd = H(330);
      ch.M = { x: 330, pose: { ...POS.shout, torso: 10 + 8 * bell(t, 0.1, 0.7) }, ik: cup(334, GROUND), hands: { l: 'open', r: 'open' }, fx: { ...R.FACES.shock }, talk: 0.55 + 0.45 * Math.abs(Math.sin(t * 9)), look: [0.8, -0.3], squash: 0.06 * Math.sin(t * 18) };
      ch.Z = { x: 118, pose: poseLag([[0, 'think'], [0.5, 'cheer'], [1.6, 'explain']], t), fx: faceAt([[0, 'grin'], [1.5, 'curious']], t), look: [0.8, 0] };
      ch.E = hang(742, 0.2 + 0.48 * pk, { fx: R.FACES.stern, look: [track([[1.1, 0.9], [1.35, 0.7], [1.8, 0]], t), track([[1.6, 0], [1.85, -0.5]], t)], y: undefined }); ch.E.y = lerp(2230, 1900, pk); ch.E.ik = { l: [640, RAIL + 10], r: [846, RAIL + 16] };
      fx.push(shout(hd[0] + 130, hd[1] + 30, u, -0.35, 760), shout(hd[0] + 130, hd[1] + 30, u2, -0.35, 760));
      order = ['E', 'Z', 'M']; cam = { z: track([[0, 1.02], [2.45, 1.14]], t), c: track([[0, [540, 1040]], [2.45, [545, 1180]]], t) }; break;
    }
    case 1: { // "Hellooo!" ... and he waits for the answer
      const hd = H(330), u = prog(t, 0.3, 1.0), listen = t > 1.05;
      ch.M = { x: 330, pose: poseLag([[0, 'shout'], [1.05, 'lean']], t), ik: listen ? { l: L2(cup(330, GROUND).l, [hd[0] - 132, hd[1] + 20], back(prog(t, 1.05, 1.25))) } : cup(330, GROUND), hands: { l: 'open', r: 'open' }, fx: faceAt([[0, 'shock'], [1.05, 'curious']], t), look: listen ? [0.9, -0.1] : [0.7, -0.4], squash: t < 0.8 ? 0.1 * Math.sin(t * 24) * prog(t, 0.3, 0.4) : 0 };
      ch.Z = { x: 112, pose: poseAt([[0, 'think'], [1.05, 'lean']], t), fx: R.FACES.curious, look: [0.8, 0.1] };
      ch.E = hang(742, 1, { y: 1890, fx: faceAt([[0, 'stern'], [0.35, 'panic'], [1.15, 'angry']], t), look: [0.8, 0.1], hairLag: 40 * bell(t, 0.35, 1.0), tilt: 9 * bell(t, 0.35, 1.0), ik: { l: [640, RAIL + 10], r: [846, RAIL + 16] } });
      fx.push(shout(hd[0] + 130, hd[1] + 30, u, 0.02, 700, '#ffd23b', 5, 20)); order = ['E', 'Z', 'M'];
      shake = 0.3 * bell(t, 0.3, 0.9); cam = { z: track([[0, 1.24], [1.0, 1.32], [1.95, 1.4]], t), c: track([[0, [440, 1280]], [1.0, [470, 1290]], [1.95, [500, 1320]]], t) }; break;
    }
    case 2: { // "Hi! No need to shout!" The echo jumps up, nose to nose. Max sits down without a chair
      const u = back(prog(t, 0.02, 0.34)), f = prog(t, 0.3, 0.62), dn = ein(f);
      ch.E = hang(610, u, { pose: gest(poseLag([[0, 'stand'], [0.4, 'lean']], t), talk('E'), T, null), fx: faceAt([[0, 'angry'], [1.5, 'stern'], [1.95, 'smug']], t), look: [0.8, 0.35], ik: { l: [520, RAIL + 12], r: t < 0.45 ? [712, RAIL + 12] : [610 + 106 + 5 * Math.sin(T * 30), 1770 - 420 + 6 * Math.cos(T * 30)] }, hands: { r: 'point' } });
      ch.M = f < 1 ? { x: lerp(350, 270, f), y: GROUND - 60 * bell(t, 0.3, 0.62), pose: POS.shock, fx: R.FACES.shock, tilt: -18 * dn, look: [0.9, -0.1] } : { x: 262, pose: poseAt([[0, 'sitfall']], t), fx: faceAt([[0, 'shock'], [1.6, 'sheepish']], t), look: [0.8, -0.45], squash: 0.22 * ring(t - 0.62), sweat: 1 };
      ch.Z = { x: 92, pose: POS.shock, fx: R.FACES.shock, look: [0.8, -0.1], hands: { l: 'open', r: 'open' } };
      fx.push(S.puff(250, GROUND + 6, prog(t, 0.62, 1.1), 90, 9), S.lines(610, 1370, prog(t, 0.05, 0.4), 190, 330, 12, '#9fe6ff', 11)); order = ['E', 'Z', 'M'];
      shake = 0.25 * bell(t, 0.6, 0.85); cam = { z: track([[0, 1.16], [0.7, 1.2], [2.6, 1.3]], t), c: track([[0, [470, 1260]], [2.6, [470, 1300]]], t) }; break;
    }
    case 3: { // "I'm the best dancer!"
      const b = Math.sin(t * 11), hd = H(400, GROUND);
      ch.Z = { x: 400 + 34 * b, y: GROUND - 34 * Math.abs(Math.cos(t * 11)), s: 1.0, pose: R.lerpPose(POS.cheer, { ...POS.hips, ra: [150, 20], torso: 14, rl: [44, 10] }, 0.5 + 0.5 * b), fx: faceAt([[0, 'grin'], [0.4, 'happy']], t), look: [0.6, -0.1], hairLag: -b * 34, face: 1, sparkle: 1 };
      ch.M = { x: 150, pose: poseAt([[0, 'cheer'], [0.7, 'explain'], [1.2, 'cheer']], t), fx: R.FACES.laugh, look: [0.8, 0], y: GROUND - 16 * Math.abs(Math.sin(t * 11)) };
      ch.E = hang(760, 1, { fx: R.FACES.smug, look: [0.8, 0.1], tilt: 4 * b, ik: { l: [656, RAIL + 12], r: [862, RAIL + 18] } });
      fx.push(shout(hd[0] + 130, hd[1] + 24, prog(t, 0.5, 1.5), -0.1, 560, '#e6b3ff', 5)); order = ['E', 'M', 'Z'];
      for (let k = 0; k < 4; k++) { const q = (t * 0.8 + k / 4) % 1; fx.push(`<g transform="translate(${190 + 170 * k + 20 * Math.sin(q * 8)},${1330 - 330 * q}) scale(${1.5 * Math.sin(q * Math.PI)}) rotate(${12 * Math.sin(q * 9)})"><path d="M-14 16 V-34 L20 -42 V8" stroke="${K}" stroke-width="9" fill="none"/><ellipse cx="-22" cy="18" rx="14" ry="10" fill="${K}"/><ellipse cx="12" cy="10" rx="14" ry="10" fill="${K}"/></g>`); }
      cam = { z: track([[0, 1.18], [2.1, 1.28]], t), c: track([[0, [470, 1280]], [2.1, [500, 1290]]], t) }; break;
    }
    case 4: { // "Nope! I'M the best dancer!" The pink echo lands on the rail and does things nobody can do
      const j = prog(t, 0, 0.42), p = j < 1 ? arc([820, 1990], [620, RAIL - 6], 420, j) : [620 + 90 * Math.sin((t - 0.42) * 3.4) * prog(t, 0.42, 0.9), RAIL - 6], sp = prog(t, 1.55, 2.15), b = Math.sin(t * 13), hop = 150 * bell(t, 1.5, 2.2);
      ch.F = { x: p[0], y: p[1] - hop, s: 0.86, clipY: j < 0.4 ? EDGE : 4000, front: j < 0.5 ? 0 : 1, shadow: false, tilt: j < 1 ? -360 * (1 - eout(j)) : sp > 0 && sp < 1 ? 360 * ease(sp) : 0.001, pivot: [p[0], p[1] - hop - 230], face: -1, pose: sp > 0 && sp < 1 ? POS.cheer : R.lerpPose({ ...POS.cheer, ll: [-46, 60] }, { ...POS.hips, ra: [120, 60], rl: [70, -80] }, 0.5 + 0.5 * b), fx: faceAt([[0, 'grin'], [0.6, 'smug'], [2.2, 'laugh']], t), look: [0.6, 0.4], hairLag: 40 * b, sparkle: 1, squash: 0.2 * ring(t - 0.42) + 0.16 * ring(t - 2.2) };
      ch.Z = { x: 250, s: 1.0, pose: poseLag([[0, 'hips'], [0.35, 'shock'], [1.4, 'fists']], t), fx: faceAt([[0, 'happy'], [0.35, 'shock'], [1.4, 'angry']], t), look: [0.8, -0.8], y: GROUND - (t > 2.2 ? 20 * Math.abs(Math.sin(t * 15)) : 0) };
      ch.M = { x: 84, pose: poseLag([[0, 'shock'], [1.5, 'cheer']], t), fx: faceAt([[0, 'shock'], [1.5, 'laugh']], t), look: [0.8, -0.7] };
      ch.E = hang(900, 1, { fx: R.FACES.laugh, look: [0.5, -0.6], ik: { l: [806, RAIL + 14], r: [1000, RAIL + 30] } });
      if (t > 1.0) fx.push(S.sparkles(p[0], 1290, prog(t, 1.5, 2.2), 9, 330), S.lines(p[0], 1290 - hop, prog(t, 1.75, 2.2), 230, 400, 14, '#ffb3e6', 12)); order = ['E', 'F', 'M', 'Z'];
      cam = { z: track([[0, 1.0], [0.45, 1.08], [1.45, 1.14], [1.8, 1.02], [3.0, 1.1]], t), c: track([[0, [540, 1100]], [3.0, [510, 1150]]], t) }; break;
    }
    case 5: { // the echoes climb out: blue, pink, green, gold... every shout of the day
      const L = [['E', 740, 'blue', 0.1, 640, 1700], ['F', 230, 'pink', 0.35, 150, 1700], ['E', 520, 'green', 0.62, 420, 1690], ['F', 900, 'gold', 0.9, 930, 1700], ['E', 60, 'gold', 1.2, 300, 1716], ['F', 640, 'green', 1.45, 790, 1712]];
      const far = [], close = [];
      L.forEach(([w, x, g, t0, x1, y1], k) => { const up = back(prog(t, t0, t0 + 0.3)), j = prog(t, t0 + 0.5, t0 + 0.95), run = Math.max(0, t - t0 - 0.95); if (t < t0) return;
        if (j <= 0) { const d = X.actor(w, { ...hang(x, up), s: 0.82, ghost: g, y: lerp(2200, 1730, up), fx: R.FACES.grin, look: [0, -0.2], talk: 0.6, tilt: 0 }, T); far.push(d.svg); }
        else { const p = j < 1 ? arc([x, 1730], [x1, y1], 330, j) : [x1 + 60 * Math.sin(run * 5 + k), y1 - 46 * Math.abs(Math.sin(run * 9 + k))]; const d = X.actor(w, { x: p[0], y: p[1], s: 0.82, ghost: g, face: j < 1 ? (x1 > x ? 1 : -1) : Math.cos(run * 5 + k) > 0 ? 1 : -1, pose: j < 1 ? POS.jump : poseAt([[0, 'cheer']], t), fx: k % 2 ? R.FACES.laugh : R.FACES.grin, tilt: j < 1 ? 360 * ease(j) * (x1 > x ? 1 : -1) : 0, pivot: [p[0], p[1] - 200], talk: 0.5 + 0.5 * Math.sin(T * 17 + k * 2), squash: 0.2 * ring(run), hairLag: 30 * Math.sin(T * 9 + k) }, T); close.push((j >= 1 ? S.blob(p[0], y1, 74) : '') + d.svg); if (run > 0) close.push(S.puff(x1, y1, prog(run, 0, 0.4), 60, 7)); } });
      back0.push(far.join('')); mid.push(close.join(''));
      ch.M = { x: 470, y: GROUND + 60, s: 1.02, face: 1, pose: poseLag([[0, 'shock'], [1.4, 'hug']], t), fx: faceAt([[0, 'shock'], [1.2, 'panic']], t), look: [0.9 * Math.sin(t * 5), -0.4], sweat: 1 };
      ch.Z = { x: 630, y: GROUND + 54, s: 1.02, face: -1, pose: poseLag([[0, 'shock'], [1.4, 'hug']], t), fx: faceAt([[0, 'shock'], [1.2, 'panic']], t), look: [0.9 * Math.sin(t * 5 + 2), -0.4] };
      shake = 0.12; cam = { z: track([[0, 1.2], [1.1, 1.0], [3.4, 0.94]], t), c: track([[0, [560, 1240]], [1.1, [540, 1090]], [3.4, [540, 1050]]], t) }; break;
    }
    case 6: { // "Shhh! You'll wake up the BIG one!" The hill behind the fence is... breathing
      const br = Math.sin(T * 1.9), gy = 1500 - 18 * br;
      back0.push(`<clipPath id="gcl"><path d="M-300 -400 H1400 V1610 Q540 1560 -300 1650Z"/></clipPath><g clip-path="url(#gcl)">${giant(640, gy - 60, 0.92, { T, lid: 1, talk: 0.04 + 0.05 * Math.max(0, br), smile: 0.3, brow: 4 * br })}</g>`, zzz(820, 1080, T));
      const st = t < 0.35 ? 0 : 1, fr = { still: 1, talk: 0 };
      const w = A.walk({ t, x: 1240, y: GROUND + 40, s: 1.05, v: -900 }), tp = prog(t, 0.0, 0.42); // he runs in, brakes, and whispers
      ch.G = tp < 1 ? { ...w, fx: R.FACES.panic, look: [0.8, 0] } : { x: 862, y: GROUND + 40, s: 1.05, face: -1, pose: gest(poseLag([[0, 'tiptoe'], [1.6, 'think']], t), talk('G') * 0.5, T, null), ik: { l: [862 - 74, GROUND + 40 - 392 * 1.05], r: track([[1.5, [980, 1540]], [1.75, [1000, 1380]], [2.6, [1000, 1384]]], t) }, hands: { l: 'point', r: 'point' }, fx: faceAt([[0, 'panic'], [1.7, 'worry']], t), look: [track([[1.4, 0.8], [1.7, -0.3], [2.5, 0.8]], t), track([[1.4, 0], [1.7, -0.6], [2.5, 0]], t)], sweat: 1, squash: 0.18 * ring(t - 0.42) };
      ch.M = { x: 400, y: GROUND + 40, pose: POS.tiptoe, fx: faceAt([[0, 'laugh'], [0.45, 'shock'], [2.4, 'worry']], t), look: t < 1.8 ? [0.8, -0.1] : [0.5, -0.9] };
      ch.Z = { x: 210, y: GROUND + 34, pose: POS.think, fx: faceAt([[0, 'grin'], [0.45, 'curious'], [2.4, 'shock']], t), look: t < 1.8 ? [0.8, -0.1] : [0.7, -0.9] };
      ch.E = { x: 590, y: GROUND - 40, s: 0.86, face: 1, pose: st ? { ...POS.jump } : POS.cheer, ...fr, fx: faceAt([[0, 'laugh'], [0.4, 'curious']], t), look: [0.8, 0], tilt: st ? 8 : 0 };
      ch.F = { x: 70, y: GROUND - 50, s: 0.86, face: 1, pose: st ? { ...POS.cheer, ll: [-50, 60] } : POS.cheer, ...fr, fx: faceAt([[0, 'laugh'], [0.4, 'curious']], t), look: [0.8, 0] };
      order = ['E', 'F', 'Z', 'M', 'G']; cam = { z: track([[0, 1.0], [0.5, 1.12], [1.8, 1.16], [3.4, 1.06]], t), c: track([[0, [540, 1120]], [1.7, [580, 1230]], [3.4, [570, 1100]]], t) }; break;
    }
    case 7: { // "WHAT BIG ONE?!" ... oh no
      const u = prog(t, 0.35, 1.15), op = back(prog(t, 1.4, 1.62)), k = bell(t, 0.3, 1.1);
      back0.push(`<clipPath id="gcl"><path d="M-300 -400 H1400 V1610 Q540 1560 -300 1650Z"/></clipPath><g clip-path="url(#gcl)">${giant(560, 1420, 0.92, { T, lid: 1 - op, look: [0, 0.6], brow: 20 * op, smile: 0.1 })}</g>`);
      ch.E = { x: 540, y: GROUND + 60, s: 1.15, face: 1, pose: { ...POS.shout, head: -16 }, ik: cup(540, GROUND + 60, 1.15), hands: { l: 'open', r: 'open' }, fx: faceAt([[0, 'curious'], [0.3, 'shock'], [1.15, 'sheepish']], t), talk: t > 0.3 && t < 1.1 ? 1 : 0, look: [0.2, t > 1.3 ? -0.9 : -0.2], squash: 0.14 * Math.sin(t * 30) * k };
      const bl = 20 * k; ch.Z = { x: 120 - bl, y: GROUND + 40, pose: POS.hands_head, fx: R.FACES.panic, tilt: -bl * 0.8, look: [0.7, t > 1.4 ? -0.9 : 0], hairLag: 60 * k }; ch.M = { x: 270 - bl, y: GROUND + 20, pose: POS.hands_head, fx: R.FACES.panic, tilt: -bl * 0.8, look: [0.7, t > 1.4 ? -0.9 : 0], hairLag: 60 * k };
      ch.G = { x: 910 + bl, y: GROUND + 40, pose: poseLag([[0, 'shock'], [1.2, 'hands_head']], t), fx: R.FACES.panic, tilt: bl * 0.8, look: [0.8, t > 1.4 ? -0.9 : 0], sweat: 1 };
      fx.push(shout(540, 1330, u, -Math.PI / 2, 900, '#7fd8ff', 5, 26), shout(540, 1330, u, 0.1, 700, '#7fd8ff', 4, 20), shout(540, 1330, u, Math.PI - 0.1, 700, '#7fd8ff', 4, 20)); order = ['Z', 'M', 'G', 'E'];
      shake = 0.7 * k; cam = { z: track([[0, 1.34], [0.4, 1.4], [1.15, 1.3], [1.45, 1.06], [1.95, 1.04]], t), c: track([[0, [540, 1290]], [1.15, [540, 1280]], [1.45, [540, 1120]]], t) }; break;
    }
    case 8: { // "Good... morning!" He is a sweetheart. He only needs his coffee
      const up = ease(prog(t, 0, 0.85)), m = talk('B'), w = 60 * m, take = ease(prog(t, 2.95, 3.35)), gx = 540, gy = lerp(1430, 1010, up), sh = t > 0.9 && t < 2.7 ? m : 0;
      const gv = giant(gx, gy, 1.0, { T, lid: track([[0, 0], [0.9, 0.45], [1.9, 0.5], [2.55, 0.12]], t), talk: Math.max(m, 0.9 * bell(t, 0.35, 0.95) * 0.5), look: [t > 2.4 ? 0.5 : 0, 0.8], brow: track([[0, 10], [2.4, 0], [2.7, 34]], t), smile: track([[0, 0.2], [2.5, 0.4], [2.8, 1]], t), rot: 2 * Math.sin(t * 2) });
      back0.push(`<clipPath id="gcl"><path d="M-300 -400 H1400 V1610 Q540 1560 -300 1650Z"/></clipPath><g clip-path="url(#gcl)">${gv}</g>`);
      const blow = v => ({ hairLag: v, tilt: -v * 0.12 });
      ch.M = { x: 290, y: GROUND + 50, pose: poseLag([[0, 'hug'], [2.4, 'explain']], t), fx: faceAt([[0, 'panic'], [2.45, 'happy']], t), look: [0.4, -0.9], ...blow(w) }; ch.Z = { x: 140, y: GROUND + 44, pose: poseLag([[0, 'hug'], [2.4, 'cheer']], t), fx: faceAt([[0, 'panic'], [2.5, 'grin']], t), look: [0.5, -0.9], ...blow(w) };
      ch.E = { x: 420, y: GROUND + 10, s: 0.8, face: -1, front: 1, pose: POS.duck, fx: faceAt([[0, 'panic'], [2.7, 'sheepish']], t), look: [0, -0.8], ...blow(w * 0.7) }; ch.F = { x: 40, y: GROUND + 6, s: 0.8, pose: POS.duck, fx: R.FACES.panic, look: [0.4, -0.8], ...blow(w * 0.7) };
      const mu = back(prog(t, 2.35, 2.75)), mp = [lerp(1240, 846, mu), lerp(1830, 1716, mu)]; // the ranger lifts the mug over his head
      ch.G = { x: 860, y: GROUND + 50, s: 1.05, face: -1, pose: { ...POS.stand, head: -14, crouch: 20 * (1 - mu) }, ik: t > 2.3 ? { l: [mp[0] - 88, mp[1] - 60], r: [mp[0] + 96, mp[1] - 40] } : {}, fx: faceAt([[0, 'panic'], [2.4, 'happy']], t), look: [0.6, -0.9] };
      if (t > 2.3) fx.push(mug(mp[0], mp[1], 0.84, T, 3 * Math.sin(T * 5))); if (take > 0) fx.push(paw(lerp(1330, 1010, take), lerp(1400, 1610, take), 0.62));
      for (let k = 0; k < 7; k++) { const uu = ((t * 1.6 + k / 7) % 1); if (sh > 0.1) fx.push(`<path d="M${200 + k * 110} ${1300 + 420 * uu} q${20 * Math.sin(k)} 40 0 ${90}" stroke="#fff" stroke-width="10" stroke-linecap="round" fill="none" opacity="${(0.7 * Math.sin(uu * Math.PI) * sh).toFixed(2)}"/>`); }
      order = ['F', 'E', 'Z', 'M', 'G']; shake = 0.35 * (bell(t, 0, 0.8) * 0.6 + m); cam = { z: track([[0, 1.04], [0.9, 0.92], [2.3, 0.94], [3.7, 1.04]], t), c: track([[0, [540, 1110]], [0.9, [540, 920]], [2.3, [540, 940]], [3.7, [570, 1080]]], t) }; break;
    }
    case 9: { // "What would YOU shout?" ... and everybody listens. Even him
      const ls = prog(t, 1.35, 1.65), e = back(ls), ear = (x, y, s, f) => ({ [f > 0 ? 'r' : 'l']: [x + f * 140 * s, y - 400 * s] });
      back0.push(`<clipPath id="gcl"><path d="M-300 -400 H1400 V1610 Q540 1560 -300 1650Z"/></clipPath><g clip-path="url(#gcl)">${giant(560 + 10 * e, lerp(1060, 1120, e), lerp(0.94, 1.1, e), { T, lid: track([[0, 0.5], [1.0, 0.12], [1.4, 0]], t), look: [0, 0.75], brow: 30 * e, smile: 0.9 - 0.5 * e, rot: 7 * e })}</g>`);
      const mk = (x, y, s, f, tl, o) => ({ x, y, s, face: f, pose: ls > 0 ? { ...POS.lean, torso: 0, head: 0 } : o.pose, ik: ls > 0 ? ear(x, y, s, f) : {}, hands: { l: 'open', r: 'open' }, tilt: tl * e, fx: ls > 0 ? R.FACES.curious : o.fx, look: ls > 0 ? [0, 0.1] : o.look });
      ch.Z = mk(380, GROUND + 110, 1.2, 1, -9, { pose: gest(poseLag([[0, 'explain']], t), talk('Z'), T, 'ra'), fx: R.FACES.grin, look: [0, 0] });
      ch.M = mk(650, GROUND + 100, 1.16, 1, 9, { pose: POS.explain, fx: R.FACES.happy, look: [0, 0] });
      ch.G = mk(900, GROUND + 40, 1.0, 1, 7, { pose: POS.hips, fx: R.FACES.happy, look: [0, 0] });
      ch.E = mk(520, GROUND - 30, 0.8, -1, -6, { pose: POS.cheer, fx: R.FACES.laugh, look: [0, 0] }); ch.F = mk(150, GROUND - 10, 0.86, -1, -8, { pose: POS.cheer, fx: R.FACES.laugh, look: [0, 0] });
      order = ['F', 'E', 'G', 'M', 'Z']; cam = { z: track([[0, 1.0], [1.3, 1.02], [3.3, 1.14]], t), c: track([[0, [540, 1060]], [1.3, [540, 1080]], [3.3, [540, 1180]]], t) }; break;
    }
  }
  return { cam, bg, ch, back: back0, mid, fx, over, shake, soft, order };
}
module.exports = S.stage({ DUR, OFF, STY, HOME, GROUND, DEFS, defs: DEFS, SEED: { Z: 1.1, M: 2.3, G: 3.7, E: 5.1, F: 6.4 }, COL: { E: '#7fd8ff', F: '#ff9ddc', B: '#ffb36b' }, bg: 'canyon', hi: /ECHO|ANSWERED/i, rows: [3, 4], shot });
