// "What if your dog could TALK?" At the vet, a new collar translates barks. Max's dog turns out to be a posh gentleman: he
// wants to discuss dinner, he spies on the mailman, he cannot control his own tail... and he tells ALL of Max's secrets.
// Now every pet in the waiting room wants a collar. And then somebody drops a ball.
const S = require('../../lib/stage.js');
const A = require('../../lib/interact.js');
const P = require('../../lib/pets.js');
const O = require('../../lib/outfits.js');
const { K, clamp, ease, eout, ein, back, lerp, prog, bell, hash, ring, track, POS, poseAt, poseLag, faceAt, gest, R } = S;
const DUR = [2.35, 2.55, 2.0, 2.6, 1.85, 2.95, 3.25, 2.95, 2.55, 3.5];
const OFF = [0.15, 0.4, 0.35, 0.5, 0.45, 0.35, 0.35, 0.4, 0.55, 0.4];
const GROUND = 1740, TOP = 1470;
const CLICK = 1.5, BALL = 1.95; // the collar switches on (shot 0); the ball bounces in (shot 9)
const STY = { Z: { shirt: '#7c5cff', hair: 'pony' }, M: { shirt: '#ff8a1f' }, G: O.JOBS.vet.style };
const HOME = { M: { x: 330, y: GROUND, s: 0.95, face: 1 }, Z: { x: 150, y: GROUND - 12, s: 0.95, face: 1 }, G: { x: 905, y: GROUND - 6, s: 1.02, face: -1 } };
const table = (x, w = 300, y = TOP) => `<path d="M${x - w + 60} ${y + 20} V${GROUND + 4} M${x + w - 60} ${y + 20} V${GROUND + 4}" stroke="${K}" stroke-width="38" stroke-linecap="round"/><path d="M${x - w + 60} ${y + 20} V${GROUND + 4} M${x + w - 60} ${y + 20} V${GROUND + 4}" stroke="#c3ccd6" stroke-width="22" stroke-linecap="round"/><path d="M${x - w + 60} ${GROUND - 90} H${x + w - 60}" stroke="${K}" stroke-width="26"/><path d="M${x - w + 60} ${GROUND - 90} H${x + w - 60}" stroke="#aab5c1" stroke-width="12"/><rect x="${x - w}" y="${y - 6}" width="${2 * w}" height="46" rx="20" fill="#5b6472" stroke="${K}" stroke-width="9"/><path d="M${x - w + 26} ${y + 8} H${x + w - 60}" stroke="#8a94a4" stroke-width="9" stroke-linecap="round"/>`;
const bowl = (x, y, r = 0) => `<g transform="translate(${x},${y}) rotate(${r})"><path d="M-66 -34 L-84 22 Q0 40 84 22 L66 -34Z" fill="#e23b4e" stroke="${K}" stroke-width="8" stroke-linejoin="round"/><ellipse cx="0" cy="-34" rx="66" ry="15" fill="#8a1f30" stroke="${K}" stroke-width="7"/><path d="M-14 0 a9 9 0 1 1 6 -8 h18 a9 9 0 1 1 6 8 a9 9 0 1 1 -6 8 h-18 a9 9 0 1 1 -6 -8z" fill="#fff"/></g>`;
const cup = (x, y, T, r = 0) => `<g transform="translate(${x},${y}) rotate(${r})"><path d="M-30 -36 H30 Q30 6 0 8 Q-30 6 -30 -36Z" fill="#fff" stroke="${K}" stroke-width="7" stroke-linejoin="round"/><path d="M28 -28 q24 0 18 18 q-6 12 -24 8" stroke="${K}" stroke-width="7" fill="none"/><path d="M-28 -16 H28" stroke="#ff9ab0" stroke-width="7"/><ellipse cx="0" cy="-36" rx="30" ry="7" fill="#a5643a" stroke="${K}" stroke-width="5"/><path d="M-8 -52 q-10 -14 0 -28 q10 -14 0 -28 M12 -52 q-8 -12 0 -24" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round" opacity="${0.5 + 0.3 * Math.sin(T * 5)}"/></g>`;
const ball = (x, y, r, T) => `<g transform="translate(${x},${y}) rotate(${T * 400})"><circle r="${r}" fill="#ff4f4f" stroke="${K}" stroke-width="8"/><path d="M${-r} 0 Q0 ${-r * 0.7} ${r} 0" stroke="#fff" stroke-width="10" fill="none"/><path d="M${-r * 0.5} ${-r * 0.5} q${r * 0.2} ${-r * 0.24} ${r * 0.5} ${-r * 0.22}" stroke="#ffc0c0" stroke-width="8" fill="none" stroke-linecap="round"/></g>`;
// a mailman passes behind the window (panes: x 300-750, y 195-575 in the picture of the room, bigger here)
function lookout(t, T) {
  const x = lerp(1060, 330, prog(t, 0.2, 2.4)), w = Math.sin(t * 11), y = 1010;
  return `<clipPath id="pane"><rect x="250" y="330" width="600" height="640"/></clipPath><rect x="216" y="296" width="668" height="708" rx="12" fill="#c98f5a" stroke="${K}" stroke-width="10"/><g clip-path="url(#pane)"><rect x="250" y="330" width="600" height="640" fill="#bfe6fb"/><circle cx="740" cy="430" r="52" fill="#fff3b0"/><path d="M250 780 Q380 640 520 760 Q640 650 850 780 V980 H250Z" fill="#8fd07a"/><rect x="250" y="870" width="600" height="110" fill="#e6d9c2"/>
    <g transform="translate(${x},${y - 62 - Math.abs(w) * 10}) scale(0.94)"><path d="M-8 -70 L${-8 + 34 * w} 40 M8 -70 L${8 - 34 * w} 40" stroke="${K}" stroke-width="22" stroke-linecap="round"/><path d="M0 -190 V-70" stroke="${K}" stroke-width="58" stroke-linecap="round"/><path d="M0 -190 V-70" stroke="#3a64b8" stroke-width="42" stroke-linecap="round"/><path d="M-4 -186 L-46 -120 L-92 -150" stroke="${K}" stroke-width="20" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M-118 -172 l42 -10 l8 30 l-42 10z" fill="#fff" stroke="${K}" stroke-width="5"/><rect x="6" y="-140" width="58" height="52" rx="8" fill="#9a5f2e" stroke="${K}" stroke-width="6"/><circle cx="-4" cy="-256" r="50" fill="#fff" stroke="${K}" stroke-width="8"/><path d="M-56 -272 Q-10 -330 44 -276 L-56 -268 L-84 -262Z" fill="#2a4c94" stroke="${K}" stroke-width="7" stroke-linejoin="round"/><circle cx="-24" cy="-250" r="6" fill="${K}"/><path d="M-34 -232 q12 10 24 2" stroke="${K}" stroke-width="5" fill="none"/></g></g>
    <path d="M550 330 V970 M250 640 H850" stroke="${K}" stroke-width="24"/><path d="M550 330 V970 M250 640 H850" stroke="#e8c9a0" stroke-width="12"/><rect x="190" y="986" width="720" height="44" rx="10" fill="#c98f5a" stroke="${K}" stroke-width="9"/>`;
}
const blinds = u => Array.from({ length: 7 }, (_, k) => { const y = 340 + k * 52 * u, b = k === 5 ? 1 : 0; return `<path d="M236 ${y} H440 Q500 ${y + b * 30} 560 ${y + b * 34} Q640 ${y + b * 26} 700 ${y} H866" stroke="${K}" stroke-width="28" fill="none" stroke-linecap="round"/><path d="M236 ${y} H440 Q500 ${y + b * 30} 560 ${y + b * 34} Q640 ${y + b * 26} 700 ${y} H866" stroke="#fff6e0" stroke-width="17" fill="none" stroke-linecap="round"/>`; }).join('');
// the endless list of secrets: comes out of a paw, falls, and rolls over the floor
function list(p, u, T) {
  const L = 1500 * u, P0 = [p[0], p[1]], y1 = GROUND + 30, drop = y1 - P0[1] - 60, w = 150;
  const pts = []; for (let d = 0; d <= L; d += 40) { if (d < drop) pts.push([P0[0] - 10 * Math.sin(d / 90 + T * 3), P0[1] + d]); else { const q = d - drop; pts.push([P0[0] - Math.min(60, q) * 0.5 - Math.max(0, q - 60) * 0.9, y1 - 60 + Math.min(60, q) + 8 * Math.sin(q / 60)]); } }
  if (pts.length < 2) return '';
  const v = pts.filter(q => q[1] < y1 - 50), f = pts.filter(q => q[1] >= y1 - 50); let o = '';
  if (f.length > 1) { const e = f[f.length - 1]; o += `<path d="M${f[0][0] - w / 2} ${f[0][1] - 26} ${f.map(q => `L${q[0] - w / 2} ${q[1] - 26}`).join(' ')} ${[...f].reverse().map(q => `L${q[0] + w / 2} ${q[1] + 34}`).join(' ')}Z" fill="#fffdf2" stroke="${K}" stroke-width="7" stroke-linejoin="round"/>${f.map((q, k) => (k % 2 ? `<path d="M${q[0] - 40} ${q[1] - 6} l70 28" stroke="#c9bda0" stroke-width="7" stroke-linecap="round"/>` : '')).join('')}<ellipse cx="${e[0] - 26}" cy="${e[1] - 6}" rx="${46 - 20 * u}" ry="${52 - 22 * u}" fill="#fffdf2" stroke="${K}" stroke-width="8"/><ellipse cx="${e[0] - 26}" cy="${e[1] - 6}" rx="${20 - 8 * u}" ry="${24 - 10 * u}" fill="none" stroke="#c9bda0" stroke-width="6"/>`; }
  o += `<path d="M${v[0][0] - w / 2} ${v[0][1]} ${v.map(q => `L${q[0] - w / 2} ${q[1]}`).join(' ')} ${[...v].reverse().map(q => `L${q[0] + w / 2} ${q[1]}`).join(' ')}Z" fill="#fffdf2" stroke="${K}" stroke-width="7" stroke-linejoin="round"/>`;
  v.forEach((q, k) => { if (k > 0 && k < v.length - 1 && k % 2) o += `<path d="M${q[0] - 54} ${q[1]} h16 M${q[0] - 26} ${q[1]} h${50 + 34 * hash(k)}" stroke="${k % 4 === 1 ? '#e23b4e' : '#8d8468'}" stroke-width="8" stroke-linecap="round"/>`; });
  return o;
}
// the evidence: a photo of Max with cake all over his face
const photo = (x, y, s, r) => `<g transform="translate(${x},${y}) scale(${s}) rotate(${r})"><rect x="-170" y="-200" width="340" height="400" rx="8" fill="#fff" stroke="${K}" stroke-width="10"/><rect x="-144" y="-174" width="288" height="290" fill="#9ad7f0" stroke="${K}" stroke-width="6"/><circle cx="0" cy="-50" r="92" fill="#fff" stroke="${K}" stroke-width="9"/><path d="M-24 -138 L-44 -190 M4 -142 L2 -200 M30 -136 L52 -186" stroke="${K}" stroke-width="10" stroke-linecap="round"/><circle cx="-30" cy="-60" r="22" fill="#fff" stroke="${K}" stroke-width="6"/><circle cx="34" cy="-60" r="22" fill="#fff" stroke="${K}" stroke-width="6"/><circle cx="-24" cy="-58" r="10" fill="${K}"/><circle cx="40" cy="-58" r="10" fill="${K}"/><path d="M-66 -14 Q0 60 66 -14 Q0 6 -66 -14Z" fill="#6b3a22" stroke="${K}" stroke-width="6"/><path d="M-80 -6 q22 40 50 22 q18 26 44 6 q34 18 64 -26 q10 60 -76 66 q-80 0 -82 -68Z" fill="#6b3a22" stroke="${K}" stroke-width="6" stroke-linejoin="round"/><circle cx="58" cy="-24" r="12" fill="#6b3a22"/><path d="M-144 116 V70 H-60 V52 H70 V70 H144 V116Z" fill="#ff9ab0" stroke="${K}" stroke-width="7" stroke-linejoin="round"/><path d="M-144 78 q18 26 36 0 q18 26 36 0 M72 78 q18 26 36 0 q18 26 36 0" fill="#fff" stroke="${K}" stroke-width="5"/><path d="M-60 150 h120" stroke="#c9c9c9" stroke-width="12" stroke-linecap="round"/><circle cx="0" cy="-186" r="17" fill="#e23b4e" stroke="${K}" stroke-width="6"/></g>`;

function shot(i, t, T, X) {
  const ch = {}, back0 = [], mid = [], fx = [], over = []; let cam, bg, shake = 0, soft, order, screen = '';
  const talk = w => X.talkOf(w, T), dt = talk('D'), dogs = o => { const d = P.dog({ t: T, talk: dt, ...o }); return d; };
  const blink = S.blinkAt(T, 3.3);
  switch (i) {
    case 0: { // hook: the vet fits the collar; click; he clears his throat like a lord
      const on = t > CLICK, u = prog(t, CLICK, CLICK + 0.2), sit = P.DOG.sit, d = dogs({ x: 600, y: TOP - 8, s: 1.18, face: -1, pose: sit, nod: on ? -9 * bell(t, CLICK, CLICK + 0.5) : 5 * Math.sin(T * 5), wag: on ? 0.1 : 0.8, wagF: 12, collar: on ? 1 : 0.35, tongue: on ? 0 : 0.8, lid: on ? 0.42 : 0.05, brow: on ? [16, 0] : [8, 0], look: on ? [0.5, 0.1] : [0.7, 0.2], closed: 0, open: on && t < CLICK + 0.12 ? 0.3 : 0 });
      mid.push(S.blob(600, GROUND, 250), table(600, 310), d.svg);
      ch.G = { x: 905, front: 1, pose: POS.stand, ik: { l: t < CLICK + 0.12 ? [d.collar[0] + 40, d.collar[1] + 22] : S.L2([d.collar[0] + 40, d.collar[1] + 22], [820, 1420], back(prog(t, CLICK + 0.12, CLICK + 0.5))), r: [960, 1480] }, hands: { l: t < CLICK ? 'point' : 'open' }, fx: faceAt([[0, 'curious'], [CLICK + 0.1, 'shock']], t), look: [0.6, 0.2] };
      ch.M = { x: 300, pose: poseLag([[0, 'think'], [CLICK + 0.15, 'shock']], t), fx: faceAt([[0, 'grin'], [CLICK + 0.12, 'shock']], t), look: [0.7, -0.1] };
      ch.Z = { x: 110, pose: poseLag([[0, 'cheer'], [0.6, 'explain'], [CLICK + 0.2, 'shock']], t), fx: faceAt([[0, 'grin'], [CLICK + 0.18, 'shock']], t), look: [0.8, -0.1] };
      if (on) fx.push(S.lines(d.collar[0], d.collar[1] + 20, prog(t, CLICK, CLICK + 0.35), 60, 190, 12, '#7dfc9a', 9)); order = ['Z', 'M', 'G'];
      cam = { z: track([[0, 1.02], [CLICK, 1.12], [2.35, 1.34]], t), c: track([[0, [540, 1180]], [CLICK, [570, 1210]], [2.35, [600, 1200]]], t) }; break;
    }
    case 1: { // "Finally! Let's discuss my dinner." He stands up on his hind legs and holds out an empty bowl
      const u = back(prog(t, 0.12, 0.5)), pose = P.mix(P.DOG.sit, P.DOG.up, u), hold = { ...pose, f: [pose.f[0], S.L2(pose.f[1], [134, -240], u)] };
      const d = dogs({ x: 640, y: TOP - 8, s: 1.12, face: -1, pose: hold, bow: back(prog(t, 0.45, 0.7)), wag: 0.12, lid: 0.35 + blink * 0.65, brow: [14 + 10 * dt, 6], look: [0.6, -0.1], nod: -6 * dt + 4 * Math.sin(T * 6) * dt });
      mid.push(S.blob(600, GROUND, 250), table(620, 310), d.svg, bowl(d.paw[0] - 40, d.paw[1] - 14, 8 * Math.sin(T * 10) * dt));
      ch.M = { x: 300, pose: POS.shock, fx: R.FACES.shock, look: [0.7, -0.5], squash: 0.12 * ring(t - 0.35), sweat: 1, hands: { l: 'open', r: 'open' } };
      ch.Z = { x: 105, pose: poseLag([[0, 'shock'], [1.2, 'think']], t), fx: faceAt([[0, 'shock'], [1.2, 'curious']], t), look: [0.8, -0.5] };
      cam = { z: track([[0, 1.16], [2.55, 1.28]], t), c: track([[0, [520, 1190]], [2.55, [500, 1170]]], t) }; break;
    }
    case 2: { // "Zoe... my dog is POSH!" Behind them he is already having tea
      const sip = bell(t, 1.1, 1.8), pose = { ...P.DOG.up, f: [P.DOG.up.f[0], S.L2([96, -250], [100, -330], sip)] }, d = dogs({ x: 790, y: TOP - 40, s: 0.95, face: -1, pose, bow: 1, monocle: 1, wag: 0.1, lid: 0.45, closed: sip > 0.6 ? 1 : 0, brow: [14, 0], look: [0.3, 0.2], nod: 8 * sip });
      back0.push(S.blob(790, GROUND - 60, 230), table(800, 270, TOP - 32), d.svg, cup(d.paw[0] - 26, d.paw[1] - 4, T, -22 * sip));
      ch.M = { x: 430, y: GROUND + 110, s: 1.22, face: -1, pose: gest(poseLag([[0, 'shock'], [0.3, 'explain']], t), talk('M'), T, 'ra'), fx: faceAt([[0, 'shock'], [1.0, 'panic']], t), look: [0.6, 0], sweat: 1, hands: { r: 'open', l: 'open' } };
      ch.Z = { x: 125, y: GROUND + 100, s: 1.18, pose: poseAt([[0, 'think'], [1.2, 'shrug']], t), fx: faceAt([[0, 'curious'], [1.1, 'smug']], t), look: [0.8, 0] };
      cam = { z: track([[0, 1.18], [2.0, 1.3]], t), c: track([[0, [430, 1260]], [2.0, [420, 1230]]], t) }; break;
    }
    case 3: { // the window: he spies on the mailman through the blinds, with binoculars
      soft = 0; const px = lerp(1060, 330, prog(t, 0.2, 2.4)), lk = clamp((px - 550) / 300, -1, 1);
      back0.push(`<rect x="-400" y="-400" width="1900" height="2700" fill="#8fd0b8"/><rect x="-400" y="1380" width="1900" height="1200" fill="#e2bf94"/><path d="M-400 1380 H1500" stroke="#a5643a" stroke-width="34"/>`, lookout(t, T), blinds(1));
      const d = dogs({ x: 560 - 60 * lk, y: GROUND + 30, s: 1.5, face: lk > 0 ? 1 : -1, pose: { ...P.DOG.up, f: [[70, -330], [92, -300]], head: [20 + 10 * Math.abs(lk), -400] }, wag: 0.25, lid: 0.55, brow: [2, -16], look: [0.9, -0.3], nod: -10 + 5 * dt, bow: 1 });
      mid.push(S.blob(560, GROUND + 30, 150), d.svg);
      ch.Z = { x: 170, y: GROUND + 60, s: 1.0, pose: poseAt([[0, 'think'], [1.6, 'shrug']], t), fx: faceAt([[0, 'curious'], [1.5, 'smug']], t), look: [0.5, -0.6] };
      ch.M = { x: 930, y: GROUND + 70, s: 1.0, face: -1, pose: poseAt([[0, 'think'], [1.4, 'shrug']], t), fx: faceAt([[0, 'curious'], [1.4, 'worry']], t), look: [0.5, -0.6] };
      cam = { z: track([[0, 0.98], [2.6, 1.12]], t), c: track([[0, [550, 1040]], [2.6, [550, 1010]]], t) }; break;
    }
    case 4: { // "And who's a good boy?" He tries to stay dignified. His leg does not
      const sc = 0.5 + 0.5 * Math.sin(T * 34), melt = prog(t, 0.95, 1.4), p = { ...P.DOG.sit, b: [[-14, 0], [30 + 20 * sc * melt, -26 * melt - 26 * sc * melt]] }, d = dogs({ x: 760, y: GROUND, s: 1.3, face: -1, pose: p, bow: 1, wag: 0.2 + 0.8 * melt, wagF: 26, lid: lerp(0.5, 0.2, melt), closed: melt > 0.7 ? 1 : 0, brow: [4 + 20 * melt, -10 + 10 * melt], look: [0.7, 0.1], nod: lerp(0, -16, melt), tongue: 0.6 * melt, smile: melt });
      mid.push(S.blob(750, GROUND, 180), d.svg);
      ch.Z = { ...A.sit({ t, seat: [290, GROUND - 92], s: 1.12, face: 1, lean: 4, feet: { l: [40, 74], r: [96, 78] } }), pose: gest(A.base({ torso: 4 }), talk('Z') * 0.4, T, null), ik: { r: [d.collar[0] - 40 + 10 * Math.sin(T * 20), d.collar[1] - 30 + 8 * Math.cos(T * 20)], l: [350, 1500] }, fx: faceAt([[0, 'grin'], [0.5, 'dreamy'], [1.3, 'laugh']], t), look: [0.8, -0.2], shadow: false, hands: { r: 'open' } };
      back0.push(S.blob(290, GROUND, 100));
      cam = { z: track([[0, 1.14], [1.85, 1.22]], t), c: track([[0, [510, 1290]], [1.85, [530, 1300]]], t) }; break;
    }
    case 5: { // "Me, obviously. Do ignore the tail." The camera follows the tail, which is destroying the clinic
      soft = 0.5; const pn = ease(prog(t, 1.0, 1.45)), sh = Math.sin(T * 27) * 5 * (0.3 + pn), d = dogs({ x: 470 + sh, y: GROUND, s: 1.62, face: -1, pose: { ...P.DOG.stand, tail: -30 }, bow: 1, monocle: 1, wag: 1, wagF: 27, lid: 0.45 + 0.55 * blink, brow: [16 + 8 * dt, 0], look: [0.5, -0.05], nod: 5 * Math.sin(T * 5) * dt });
      const shelf = (y, items) => `<path d="M700 ${y} H1200" stroke="${K}" stroke-width="34"/><path d="M700 ${y} H1200" stroke="#c98f5a" stroke-width="19"/>${items}`;
      const jar = (k, x, y, c) => { const s0 = t - (1.35 + k * 0.24), fall = s0 > 0, u = Math.max(0, s0), X = x + (fall ? (k % 2 ? 260 : 190) * u : 0), Y = fall ? Math.min(GROUND + 20, y - 420 * u + 1500 * u * u) : y, r = fall ? u * 460 * (k % 2 ? 1 : -1) : Math.sin(T * 50 + k) * 2 * (t > 0.2); return `<g transform="translate(${X},${Y}) rotate(${r} 0 -46)"><rect x="-40" y="-92" width="80" height="92" rx="14" fill="${c}" stroke="${K}" stroke-width="8"/><rect x="-34" y="-114" width="68" height="26" rx="8" fill="#fff" stroke="${K}" stroke-width="7"/><rect x="-24" y="-66" width="48" height="36" fill="#fff"/></g>${s0 > 0.0 && s0 < 0.3 ? S.lines(x, y - 50, s0 / 0.3, 40, 130, 9, '#fff', 8) : ''}`; };
      back0.push(shelf(1330, [0, 1, 2, 3, 4].map(k => jar(k, 760 + k * 84, 1314, ['#4fb3ff', '#ff8a1f', '#7be07b', '#c78bff', '#ffd23b'][k])).join('')));
      for (let k = 0; k < 5; k++) { const L = 1.35 + k * 0.24 + 0.72; fx.push(S.puff(860 + k * 100, GROUND + 20, prog(t, L, L + 0.5), 70, 7)); }
      mid.push(S.blob(470, GROUND, 230), d.svg); fx.push(`<path d="M${d.tail[0] - 40} ${d.tail[1] - 90} q60 -30 110 20 M${d.tail[0] - 20} ${d.tail[1] + 90} q60 20 100 -20" stroke="#fff" stroke-width="12" fill="none" stroke-linecap="round" opacity=".8"/>`);
      shake = 0.25 * pn; cam = { z: lerp(1.28, 1.16, pn), c: [lerp(420, 740, pn), lerp(1310, 1350, pn)] }; break;
    }
    case 6: { // the list of secrets; Max pulls, the dog does not let go
      const u = eout(prog(t, 0.35, 2.2)), d = dogs({ x: 700, y: TOP - 8, s: 1.12, face: -1, pose: { ...P.DOG.up, f: [[60, -236], [120, -262]] }, bow: 1, monocle: 1, wag: 0.2, lid: 0.4, brow: [18, 4], look: [0.4, 0.5], nod: 8 + 4 * Math.sin(T * 7), open: t > 0.3 ? 0.25 + 0.25 * Math.sin(T * 24) : 0 });
      mid.push(S.blob(660, GROUND, 260), table(700, 300), d.svg);
      const L = list([d.paw[0] - 14, d.paw[1] - 30], u, T), tug = 12 * Math.sin(T * 17) * prog(t, 1.2, 1.4);
      const g = [d.paw[0] - 60 + tug, 1430];
      ch.M = t < 1.15 ? { x: 300, pose: poseLag([[0, 'think'], [0.5, 'shock']], t), fx: faceAt([[0, 'curious'], [0.5, 'panic']], t), look: [0.6, 0.2], sweat: 1 } : { ...A.pull({ t, x: 300, y: GROUND, s: 0.95, face: 1, hands: [[g[0] - 14, g[1] + 16], [g[0] + 10, g[1] - 14]], effort: prog(t, 1.15, 1.4) }), fx: R.FACES.panic, look: [0.7, -0.2], sweat: 1 };
      ch.Z = { x: 110, pose: poseLag([[0, 'think'], [0.9, 'cheer'], [2.3, 'hips']], t), fx: faceAt([[0, 'curious'], [0.9, 'laugh'], [2.3, 'smug']], t), look: [0.7, 0.3] };
      ch.G = { x: 985, pose: poseAt([[0, 'think'], [1.0, 'shock']], t), fx: faceAt([[0, 'curious'], [1.0, 'shock']], t), look: [0.7, 0.3], front: 0 };
      order = ['G', 'Z', 'M']; mid.push(L); cam = { z: track([[0, 1.2], [0.5, 1.12], [3.25, 1.02]], t), c: track([[0, [560, 1200]], [3.25, [540, 1240]]], t) }; break;
    }
    case 7: { // "Max ate the cake. And blamed me!" Exhibit A
      soft = 1; const u = back(prog(t, 0.15, 0.45)), pt = prog(t, 0.45, 0.7), d = dogs({ x: 760, y: GROUND + 20, s: 1.3, face: -1, pose: { ...P.DOG.up, f: [[60, -210], S.L2([78, -214], [150, -372], back(pt))] }, bow: 1, monocle: 1, wag: 0.15, lid: 0.4, brow: [6, -14], look: [0.8, t > 1.6 ? 0.3 : -0.4], nod: -4 + 5 * Math.sin(T * 8) * dt });
      back0.push(photo(500, lerp(400, 900, u), 1.12, -5 + 3 * Math.sin(T * 1.5))); mid.push(S.blob(760, GROUND + 20, 130), d.svg, `<path d="M${d.paw[0]} ${d.paw[1]} L${d.paw[0] - 120} ${d.paw[1] - 120}" stroke="${K}" stroke-width="20" stroke-linecap="round"/><path d="M${d.paw[0]} ${d.paw[1]} L${d.paw[0] - 120} ${d.paw[1] - 120}" stroke="#c98f5a" stroke-width="9" stroke-linecap="round"/>`);
      const slow = ease(prog(t, 1.45, 1.8));
      ch.M = { x: 430, y: GROUND + 40, s: 1.0, face: -1, pose: poseLag([[0, 'shock'], [1.3, 'sheepish']], t), fx: faceAt([[0, 'panic'], [1.2, 'sheepish']], t), look: [0.6, 0], sweat: 1 };
      ch.Z = { x: 180, y: GROUND + 40, s: 1.0, face: 1, pose: poseLag([[0, 'think'], [1.35, 'hips']], t), fx: faceAt([[0, 'shock'], [1.35, 'angry']], t), look: [lerp(0.6, 0.9, slow), lerp(-0.7, 0, slow)] };
      if (t > 1.5) fx.push(`<g transform="translate(262,1140) scale(${1.7 * back(prog(t, 1.5, 1.7))})"><path d="M-16 -20 h12 v-12 M16 -20 h-12 v-12 M-16 0 h12 v12 M16 0 h-12 v12" stroke="#e23b4e" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>`);
      cam = { z: track([[0, 1.0], [1.3, 1.06], [2.95, 1.16]], t), c: track([[0, [540, 1180]], [1.3, [530, 1210]], [2.95, [440, 1290]]], t) }; break;
    }
    case 8: { // the waiting room: a cat, a parrot, a hamster and a goldfish, all very offended
      const hop = (k, a = 34) => Math.abs(Math.sin(t * 9 + k)) * a * prog(t, 0.1 + k * 0.1, 0.3 + k * 0.1), en = k => 700 * (1 - back(prog(t, 0.05 + k * 0.1, 0.45 + k * 0.1))), m = k => (Math.sin(t * 23 + k * 2) > 0 ? 0.8 : 0.15) * (t > 0.25);
      back0.push(S.blob(880, GROUND - 90, 80), P.cat({ x: 880 + en(1), y: GROUND - 90 - hop(1, 10), s: 1.15, face: -1, t: T, talk: m(1), cross: 1, lid: 0.45, look: [0.5, 0] }));
      mid.push(S.blob(640 + en(0), GROUND + 10, 70), P.hamster({ x: 640 + en(0), y: GROUND + 10 - hop(0, 50), s: 1.0, face: -1, t: T, talk: m(0), roll: Math.sin(t * 9) * 40 - en(0) }), S.blob(900 + en(2), GROUND + 50, 100), P.goldfish({ x: 890 + en(2), y: GROUND + 50 - hop(2, 26), s: 1.12, face: -1, t: T, talk: m(2) }), P.parrot({ x: 650 + en(3) * 0.6, y: 1240 + 20 * Math.sin(t * 8) - 300 * (1 - back(prog(t, 0.2, 0.6))), s: 1.05, face: -1, t: T, talk: m(3), flap: 1 }));
      ch.G = { x: 330, y: GROUND + 40, s: 1.2, face: 1, pose: gest(poseLag([[0, 'shock'], [0.6, 'shock']], t), talk('G') * 0.6, T, 'la'), fx: faceAt([[0, 'shock'], [1.1, 'panic']], t), look: [0.8, 0.1], sweat: 1, squash: 0.15 * ring(t - 0.3), hands: { l: 'open', r: 'open' } };
      shake = 0.15; cam = { z: track([[0, 1.06], [2.55, 1.16]], t), c: track([[0, [600, 1300]], [2.55, [590, 1340]]], t) }; break;
    }
    case 9: { // "So... what would YOUR pet say?" He is a gentleman. Then somebody drops a ball
      const b = t - BALL, by = q => GROUND - 40 - Math.abs(Math.sin(q * 5.2)) * 420 * Math.exp(-q * 0.5), bx = 1240 - 960 * b, see = prog(t, BALL + 0.1, BALL + 0.22), go = t > BALL + 0.72, gt = t - BALL - 0.72;
      const crowd = [P.cat({ x: 960, y: GROUND - 110, s: 0.86, face: -1, t: T, talk: t < BALL ? (Math.sin(T * 19) > 0 ? 0.6 : 0) : 0, cross: 1, lid: 0.4, look: [0.4, b > 0 ? 0.4 : 0] }), P.parrot({ x: 150, y: 1270 + 16 * Math.sin(T * 7), s: 0.95, face: 1, t: T, flap: 1, talk: t < BALL ? (Math.sin(T * 27) > 0 ? 0.7 : 0) : 0 })];
      back0.push(S.blob(960, GROUND - 110, 66), ...crowd);
      if (!go) { const pose = P.mix(P.DOG.up, P.DOG.stand, back(prog(t, BALL + 0.3, BALL + 0.55))), d = dogs({ x: 560, y: GROUND + 20, s: 1.6, face: b > 0.1 && b < 0.56 ? 1 : -1, pose: b > 0.3 ? pose : { ...P.DOG.up, f: [P.DOG.up.f[0], [96, -262 - 40 * bell(t, 1.5, 1.95)]] }, bow: 1, monocle: b > 0.16 ? 0 : 1, wag: b > 0.1 ? 1 : 0.12, wagF: b > 0.1 ? 34 : 9, lid: b > 0.1 ? 0 : 0.4 + 0.6 * blink, brow: b > 0.1 ? [34, 0] : [14 + 8 * dt, 2], look: b > 0.1 ? [0.9, 0.2] : [0.25, 0], tongue: see, open: see * 0.5, nod: b > 0.1 ? -8 : 4 * Math.sin(T * 6) * dt, ear: b > 0 ? 40 * ring(b, 20, 5) : 0 });
        mid.push(S.blob(560, GROUND + 20, 200), d.svg); if (b < 0.1) mid.push(cup(d.paw[0] - 34, d.paw[1] - 6, T)); else fx.push(cup(400 - 200 * (b - 0.1), 1300 - 500 * (b - 0.1) + 2600 * (b - 0.1) ** 2, T, -400 * (b - 0.1)));
        if (b > 0.16) fx.push(`<g transform="translate(${470 - 120 * (b - 0.16)},${1080 - 700 * (b - 0.16) + 2400 * (b - 0.16) ** 2}) rotate(${b * 500})"><circle r="44" fill="#cfeaff" fill-opacity=".4" stroke="${K}" stroke-width="13"/><circle r="44" fill="none" stroke="#ffd23b" stroke-width="6"/></g>`); }
      else { const X0 = 560 - 1150 * ein(gt / 0.75) - 100 * gt, d = dogs({ x: X0, y: GROUND + 20 - Math.abs(Math.sin(gt * 14)) * 60, s: 1.6, face: -1, pose: P.walk(gt, 900, 60, 60), bow: 1, wag: 1, wagF: 34, lid: 0, tongue: 1, open: 0.6, brow: [34, 0], look: [0.9, 0.2], ear: -60, rot: 4 * Math.sin(gt * 20) }); mid.push(d.svg); for (let k = 0; k < 5; k++) fx.push(S.puff(560 - k * 110, GROUND + 30, prog(gt, k * 0.07, k * 0.07 + 0.45), 70, 7)); }
      if (b > 0) fx.push(`<ellipse cx="${bx}" cy="${GROUND + 34}" rx="50" ry="10" fill="#1a2140" opacity=".25"/>`, ball(bx, by(b), 54, -b));
      if (b > 0.2) { ch.M = { x: 260, y: GROUND - 60, pose: poseLag([[0, 'cheer'], [2.0, 'explain']], t), fx: R.FACES.laugh, look: [0.5, 0.1], front: 0 }; ch.Z = { x: 830, y: GROUND - 70, face: -1, pose: poseLag([[0, 'cheer']], t), fx: R.FACES.laugh, look: [0.5, 0.1], front: 0 }; const e = 500 * (1 - back(prog(b, 0.2, 0.55))); ch.M.x -= e; ch.Z.x += e; }
      cam = { z: track([[0, 1.3], [1.7, 1.42], [BALL + 0.15, 1.42], [BALL + 0.45, 1.04], [3.5, 1.0]], t), c: track([[0, [520, 1230]], [1.7, [500, 1200]], [BALL + 0.15, [500, 1200]], [BALL + 0.45, [540, 1240]]], t) }; shake = go ? 0.3 * Math.exp(-gt * 3) : 0; break;
    }
  }
  return { cam, bg, ch, back: back0, mid, fx, over, shake, soft, order, screen };
}
module.exports = S.stage({ DUR, OFF, STY, HOME, GROUND, SEED: { Z: 1.1, M: 2.3, G: 3.7 }, COL: { D: '#7dfc9a' }, bg: 'vet_clinic', hi: /DOG|TALK/, rows: [3, 5], shot });
