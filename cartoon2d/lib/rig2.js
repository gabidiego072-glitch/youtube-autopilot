// Jointed 2D cartoon character, v2: mitten hands with thumbs, IK hand targets, shaded volumes,
// viseme mouths with teeth, laughing eyes, accessories, contact shadows.
const K = '#1b1b1b';
let ID = 0;
const rad = d => d * Math.PI / 180, deg = r => r * 180 / Math.PI;
const down = a => [Math.sin(rad(a)), Math.cos(rad(a))];
const up = a => [Math.sin(rad(a)), -Math.cos(rad(a))];
const add = (p, v, l) => [p[0] + v[0] * l, p[1] + v[1] * l];
const rot = (v, a) => [v[0] * Math.cos(rad(a)) - v[1] * Math.sin(rad(a)), v[0] * Math.sin(rad(a)) + v[1] * Math.cos(rad(a))];
const shade = (hex, k) => { const n = parseInt(hex.slice(1), 16); const c = [n >> 16, (n >> 8) & 255, n & 255].map(v => Math.max(0, Math.min(255, Math.round(v * k))));
  return '#' + c.map(v => v.toString(16).padStart(2, '0')).join(''); };

const POSES = {
  stand:    { torso: 0, head: 0, la: [-8, 4], ra: [8, -4], ll: [-4, 2], rl: [4, -2], crouch: 0 },
  talk:     { torso: 2, head: -3, la: [-10, 6], ra: [35, 70], ll: [-4, 2], rl: [4, -2], crouch: 0 },
  point:    { torso: 3, head: 0, la: [-8, 4], ra: [95, 0], ll: [-5, 2], rl: [5, -2], crouch: 0 },
  point_up: { torso: -2, head: -6, la: [-8, 4], ra: [140, 10], ll: [-5, 2], rl: [5, -2], crouch: 0 },
  hands_head: { torso: -3, head: -3, la: [-100, -62], ra: [100, 62], ll: [-6, 3], rl: [6, -3], crouch: 0 },
  shock:    { torso: -4, head: -4, la: [-60, -90], ra: [60, 90], ll: [-8, 4], rl: [8, -4], crouch: 10 },
  explain:  { torso: 0, head: -2, la: [-45, -70], ra: [45, 70], ll: [-5, 2], rl: [5, -2], crouch: 0 },
  think:    { torso: 0, head: 6, la: [10, 100], ra: [25, 140], ll: [-4, 2], rl: [4, -2], crouch: 0 },
  dream:    { torso: -3, head: -10, la: [20, 120], ra: [30, 130], ll: [-4, 2], rl: [4, -2], crouch: 0 },
  belly:    { torso: 8, head: -14, la: [10, 80], ra: [22, 72], ll: [-6, 3], rl: [6, -3], crouch: 6 },
  fists:    { torso: 4, head: 4, la: [-14, -40], ra: [14, 40], ll: [-12, 3], rl: [12, -3], crouch: 6 },
  shout:    { torso: 8, head: -6, la: [-70, -20], ra: [70, 20], ll: [-12, 3], rl: [12, -3], crouch: 8 },
  sheepish: { torso: -2, head: 8, la: [-8, 4], ra: [150, 60], ll: [-4, 2], rl: [6, -2], crouch: 0 },
  cool:     { torso: -4, head: -6, la: [-8, 4], ra: [70, -40], ll: [-4, 2], rl: [10, -2], crouch: 0 },
  lean:     { torso: 9, head: -6, la: [-14, 10], ra: [14, -10], ll: [-6, 3], rl: [8, -3], crouch: 4 },
  offer:    { torso: 6, head: 4, la: [-10, 6], ra: [75, -5], ll: [-4, 2], rl: [4, -2], crouch: 0 },
  shrug:    { torso: 0, head: 8, la: [-40, -100], ra: [40, 100], ll: [-4, 2], rl: [4, -2], crouch: 0 },
  wave:     { torso: -2, head: -4, la: [-8, 4], ra: [150, 25], ll: [-4, 2], rl: [4, -2], crouch: 0 },
  holdc:    { torso: 0, head: -2, la: [-8, 4], ra: [28, 108], ll: [-4, 2], rl: [4, -2], crouch: 0 },
  lick:     { torso: 2, head: -6, la: [-8, 4], ra: [20, 138], ll: [-4, 2], rl: [4, -2], crouch: 0 },
  lickL:    { torso: 2, head: -6, la: [20, 138], ra: [-6, 4], ll: [-4, 2], rl: [4, -2], crouch: 0 },
  point_down: { torso: 8, head: 12, la: [-8, 4], ra: [55, 0], ll: [-4, 2], rl: [4, -2], crouch: 0 },
  stomp:    { torso: 10, head: 6, la: [-30, -50], ra: [30, 50], ll: [30, 40], rl: [-6, 2], crouch: 10 },
  grabcap:  { torso: -2, head: 4, la: [-8, 4], ra: [165, 30], ll: [-4, 2], rl: [4, -2], crouch: 0 },
  cheer:    { torso: 0, head: -5, la: [-118, -12], ra: [118, 12], ll: [-12, 24], rl: [14, 30], crouch: 0 },
  windup:   { torso: -10, head: -2, la: [-70, -30], ra: [205, 25], ll: [-12, 4], rl: [14, -2], crouch: 8 },
  throw:    { torso: 14, head: 6, la: [-50, -20], ra: [85, 5], ll: [-16, 6], rl: [22, 14], crouch: 10 },
  throw_up: { torso: -8, head: -16, la: [-40, -20], ra: [158, 6], ll: [-8, 4], rl: [10, -2], crouch: 2 },
  scoop:    { torso: 26, head: 14, la: [-34, -30], ra: [34, 30], ll: [-14, 6], rl: [14, -6], crouch: 34 },
  pack:     { torso: 4, head: 10, la: [-30, -112], ra: [30, 112], ll: [-6, 3], rl: [6, -3], crouch: 4 },
  duck:     { torso: 14, head: 14, la: [-128, -118], ra: [128, 118], ll: [-12, 8], rl: [12, -8], crouch: 34 },
  look_up:  { torso: -8, head: -18, la: [-16, 8], ra: [16, -8], ll: [-4, 2], rl: [4, -2], crouch: 0 },
  wipe:     { torso: 2, head: 6, la: [-30, -125], ra: [8, -4], ll: [-4, 2], rl: [4, -2], crouch: 0 },
  run:      { torso: 18, head: 4, la: [-70, -60], ra: [70, 60], ll: [-30, 40], rl: [34, 20], crouch: 8 },
  backhand: { torso: -4, head: 8, la: [-8, 4], ra: [-40, -60], ll: [-4, 2], rl: [4, -2], crouch: 0 },
  // sword & shield (sword in the right hand, shield on the left)
  guard:    { torso: 6, head: 4, la: [-50, -70], ra: [35, 75], ll: [-18, 8], rl: [20, -4], crouch: 18 },
  raise:    { torso: -6, head: -4, la: [-50, -70], ra: [185, 30], ll: [-16, 6], rl: [18, -2], crouch: 10 },
  slash:    { torso: 16, head: 8, la: [-40, -50], ra: [75, -15], ll: [-22, 10], rl: [30, 18], crouch: 22 },
  thrust:   { torso: 18, head: 6, la: [-30, -30], ra: [92, 0], ll: [-26, 8], rl: [34, 26], crouch: 24 },
  block:    { torso: -2, head: 6, la: [-70, -60], ra: [128, 72], ll: [-16, 8], rl: [16, -6], crouch: 20 },
  jump:     { torso: 4, head: -4, la: [-70, -40], ra: [150, 30], ll: [-50, 95], rl: [44, 95], crouch: 0 },
  bash:     { torso: 18, head: 6, la: [-92, -10], ra: [20, 40], ll: [-24, 8], rl: [30, 20], crouch: 22 },
  fistbump: { torso: 8, head: 2, la: [-8, 4], ra: [86, 8], ll: [-6, 3], rl: [8, -3], crouch: 0 },
};
const FACES = {
  happy:   { eye: 30, lid: 0.05, brow: [6, 10], mouth: 'smile' },
  smug:    { eye: 30, lid: 0.35, brow: [-6, 14], mouth: 'smirk' },
  dreamy:  { eye: 30, lid: 0.3, brow: [18, 10], mouth: 'smile', star: 1 },
  shock:   { eye: 38, lid: 0, brow: [26, 30], mouth: 'o' },
  worry:   { eye: 30, lid: 0.1, brow: [22, -6], mouth: 'frown' },
  panic:   { eye: 40, lid: 0, brow: [30, 2], mouth: 'wobble' },
  laugh:   { eye: 30, lid: 0, brow: [16, 12], mouth: 'laugh', closed: 1 },
  stern:   { eye: 27, lid: 0.32, brow: [-18, 4], mouth: 'flat' },
  angry:   { eye: 30, lid: 0.2, brow: [-26, 6], mouth: 'flat' },
  sheepish:{ eye: 30, lid: 0.15, brow: [22, -4], mouth: 'wobble' },
  grin:    { eye: 30, lid: 0.25, brow: [8, 12], mouth: 'grin' },
  curious: { eye: 32, lid: 0.05, brow: [24, 6], mouth: 'smallo' },
};
function lerpPose(a, b, x) {
  const o = {};
  for (const k of Object.keys(a)) o[k] = Array.isArray(a[k]) ? a[k].map((v, i) => v + (b[k][i] - v) * x) : a[k] + (b[k] - a[k]) * x;
  return o;
}
function lerpFace(a, b, x) {
  return { eye: a.eye + (b.eye - a.eye) * x, lid: a.lid + (b.lid - a.lid) * x, brow: a.brow.map((v, i) => v + (b.brow[i] - v) * x),
    mouth: x < 0.5 ? a.mouth : b.mouth, closed: (a.closed || 0) + ((b.closed || 0) - (a.closed || 0)) * x, star: x < 0.5 ? a.star : b.star };
}

// soft (0..1) rounds the elbow or knee into a bend instead of a sharp corner (Dec 24)
function limb(p, a1, a2, l1, l2, w, soft = 0) {
  const j = add(p, down(a1), l1), e = add(j, down(a1 + a2), l2);
  const ja = add(j, down(a1), -38 * soft), jb = add(j, down(a1 + a2), 38 * soft);
  const mid = soft ? `L${ja[0]} ${ja[1]} Q${j[0]} ${j[1]} ${jb[0]} ${jb[1]}` : `L${j[0]} ${j[1]}`;
  return { j, e, A: a1 + a2, svg: `<path d="M${p[0]} ${p[1]} ${mid} L${e[0]} ${e[1]}" stroke="${K}" stroke-width="${w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>` };
}
// two-bone IK: absolute angles (down-based) that put the hand on target, elbow bent downwards
// (kneeDir +1/-1, for legs: the knee bends towards that side instead)
function ik(sh, tg, l1, l2, kneeDir = 0) {
  const dx = tg[0] - sh[0], dy = tg[1] - sh[1];
  const d = Math.min(l1 + l2 - 0.5, Math.max(20, Math.hypot(dx, dy)));
  const A = deg(Math.atan2(dx, dy));
  const al = deg(Math.acos((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)));
  const be = deg(Math.acos((l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2)));
  let best = null;
  for (const sg of [1, -1]) {
    const a1 = A + sg * al, a2 = -sg * (180 - be);
    const j = add(sh, down(a1), l1);
    const score = kneeDir ? j[0] * kneeDir : j[1];
    if (!best || score > best.j) best = { a1, a2, j: score };
  }
  return best;
}
// a hand closed around something (Dec 24): palm, then the object, then four fingers on top, so it is really IN the hand.
// ang: the object's angle in degrees (0 = upright, 90 = a horizontal bar); held: svg centred on the grip, local units.
function gripHand(e, ang, f, held) {
  const fill = '#fbfbf7';
  return `<g transform="translate(${e[0]},${e[1]}) rotate(${ang})"><rect x="-20" y="-23" width="38" height="46" rx="16" fill="${fill}" stroke="${K}" stroke-width="6"/>${held || ''}
    ${[-15, -5, 5, 15].map((y, k) => `<rect x="${f > 0 ? -13 : -18}" y="${y - 6}" width="${k === 3 ? 27 : 31}" height="12" rx="6" fill="${fill}" stroke="${K}" stroke-width="4"/>`).join('')}
    <ellipse cx="${-14 * f}" cy="-19" rx="7" ry="11" transform="rotate(${50 * f} ${-14 * f} -19)" fill="${fill}" stroke="${K}" stroke-width="4.5"/></g>`;
}
function hand(e, A, shape, f) {
  const r = `translate(${e[0]},${e[1]}) rotate(${-A})`;
  const fill = '#fbfbf7';
  // Dec 18: thumbs-up and peace sign, drawn upright in world space whatever the arm angle (a fist with the thumb
  // or two fingers pointing at the sky), turned to the side the character faces.
  if (shape === 'thumb' || shape === 'peace') {
    const fing = shape === 'thumb'
      ? `<rect x="${-6 + 4 * f}" y="-40" width="13" height="34" rx="6.5" fill="${fill}" stroke="${K}" stroke-width="5"/>`
      : `<rect x="-14" y="-46" width="12" height="38" rx="6" transform="rotate(-12 -8 -10)" fill="${fill}" stroke="${K}" stroke-width="5"/>
        <rect x="2" y="-46" width="12" height="38" rx="6" transform="rotate(12 8 -10)" fill="${fill}" stroke="${K}" stroke-width="5"/>`;
    const tuck = shape === 'thumb' ? `<path d="M${-12 * f} 0 h${16 * f} M${-12 * f} 9 h${16 * f} M${-12 * f} 18 h${14 * f}" stroke="${K}" stroke-width="3.5" stroke-linecap="round"/>`
      : `<ellipse cx="${10 * f}" cy="6" rx="7" ry="9" fill="${fill}" stroke="${K}" stroke-width="4.5"/>`;
    return `<g transform="translate(${e[0]},${e[1]})">${fing}<rect x="-18" y="-12" width="36" height="36" rx="13" fill="${fill}" stroke="${K}" stroke-width="6"/>${tuck}</g>`;
  }
  if (shape === 'fist') return `<g transform="${r}"><circle cx="0" cy="8" r="17" fill="${fill}" stroke="${K}" stroke-width="6"/><path d="M${-8 * f} 4 q${8 * f} 8 ${14 * f} 2" stroke="${K}" stroke-width="4" fill="none"/></g>`;
  const thumb = shape === 'open' ? `<ellipse cx="${17 * f}" cy="2" rx="7" ry="11" transform="rotate(${-35 * f} ${17 * f} 2)" fill="${fill}" stroke="${K}" stroke-width="5"/>`
    : `<ellipse cx="${13 * f}" cy="4" rx="6.5" ry="10" transform="rotate(${-20 * f} ${13 * f} 4)" fill="${fill}" stroke="${K}" stroke-width="5"/>`;
  const finger = shape === 'point' ? `<rect x="-6" y="14" width="12" height="30" rx="6" fill="${fill}" stroke="${K}" stroke-width="5"/>` : '';
  const rx = shape === 'open' ? 17 : 15, ry = shape === 'open' ? 21 : 18;
  return `<g transform="${r}">${finger}${thumb}<ellipse cx="0" cy="10" rx="${rx}" ry="${ry}" fill="${fill}" stroke="${K}" stroke-width="6"/>
    ${shape === 'open' ? `<path d="M-6 22 v8 M2 23 v9 M10 21 v7" stroke="${K}" stroke-width="3" stroke-linecap="round"/>` : ''}</g>`;
}

// style.hat(f,t): svg in head coords (centre 0,0, radius ~125), drawn over the face; style.chest(neck,hip,f,t): svg on the torso.
// st: {x,y,s,face,sx,pose,fx,look,talk,vis,blink,t,squash,style,hands:{l,r},ik:{l,r},hold:{l,r} (svg fn), sweat,blush,shades,drool,shadow,hairLag}
// Touching the world (Dec 24, all optional; helpers in interact.js):
//   legIk:{l,r:[x,y]}  world targets for the ankles: feet stay planted, sit, climb or pedal (knees bend forwards)
//   grip:{l,r:{ang,svg}}  that hand closes around an object (svg, local units) or a bar at angle `ang`
//   mid: world svg drawn between the body and the arms (a box or a pet carried in the arms, a steering wheel)
//   far:{l,r:1}  that arm goes behind the body;  soft: 0..1 rounded elbows and knees;  toe:{l,r} shoe angle in degrees
function draw(st) {
  const f = st.face || 1, P = st.pose, s = st.s, SY = st.style || {}, SHIRT = SY.shirt || '#ff8a1f';
  const sq = st.squash || 0, kx = s * (1 + sq * 0.25) * (st.sx ?? 1), ky = s * (1 - sq * 0.25);
  const toL = p => [(p[0] - st.x) / kx * (st.sx < 0 ? 1 : 1), (p[1] - st.y) / ky];
  const W = p => [st.x + p[0] * kx, st.y + p[1] * ky];
  const breath = Math.sin(st.t * 2.2) * 2.5;
  const hip = [0, -165 + P.crouch];
  const legs = [-1, 1].map(side => { const g = side < 0 ? P.ll : P.rl; const h = [hip[0] + side * 20, hip[1]], T = st.legIk && st.legIk[side < 0 ? 'l' : 'r'];
    if (T) { const q = ik(h, toL(T), 84, 84, f); return limb(h, q.a1, q.a2, 84, 84, 24, st.soft); }
    return limb(h, g[0] * f, g[1] * f, 84, 84, 24, st.soft); });
  const neck = add(hip, up(P.torso * f), 150 + breath);
  const shoulder = side => { const v = rot([side * 44, 16], P.torso * f); return [neck[0] + v[0], neck[1] + v[1]]; };
  const arms = [-1, 1].map(side => {
    const key = side < 0 ? 'l' : 'r', g = side < 0 ? P.la : P.ra, sh = shoulder(side);
    if (st.ik && st.ik[key]) { const q = ik(sh, toL(st.ik[key]), 86, 82); return limb(sh, q.a1, q.a2, 86, 82, 22, st.soft); }
    return limb(sh, g[0] * f, g[1] * f, 86, 82, 22, st.soft);
  });
  const hc = add(neck, up((P.torso + P.head) * f), 118);
  const sl = shoulder(-1), sr = shoulder(1);
  const hl = [hip[0] - 34, hip[1] + 12], hr = [hip[0] + 34, hip[1] + 12];
  const id = ++ID;
  const shirtPath = `M${sl[0] - 10} ${sl[1] - 8} Q${neck[0]} ${neck[1] - 14} ${sr[0] + 10} ${sr[1] - 8} L${hr[0] + 6} ${hr[1]} Q${hip[0]} ${hip[1] + 22} ${hl[0] - 6} ${hl[1]} Z`;
  const backX = -f; // the side away from the facing direction is in shadow
  const shirt = `<clipPath id="sc${id}"><path d="${shirtPath}"/></clipPath>
    <path d="${shirtPath}" fill="${SHIRT}"/>
    <g clip-path="url(#sc${id})"><path d="M${neck[0] + backX * 8} ${neck[1] - 30} L${neck[0] + backX * 90} ${neck[1] - 30} L${hip[0] + backX * 90} ${hip[1] + 40} L${hip[0] + backX * 4} ${hip[1] + 40}Z" fill="#000" opacity=".14"/>
      <ellipse cx="${hc[0] - f * 6}" cy="${neck[1] + 4}" rx="62" ry="20" fill="#000" opacity=".18"/></g>
    <path d="${shirtPath}" fill="none" stroke="${K}" stroke-width="8" stroke-linejoin="round"/>
    <path d="M${neck[0] - 20} ${neck[1] - 4} q20 18 40 0" stroke="${K}" stroke-width="6" fill="none"/>`;
  const scarf = SY.scarf ? `<g transform="translate(${neck[0]},${neck[1] + 2}) rotate(${P.torso * f * 0.6})"><path d="M${-8 * f} 6 q${12 * f} 40 ${6 * f + Math.sin(st.t * 4) * 5} 86 l${26 * f} -4 q${-2 * f} -44 ${-8 * f} -84z" fill="${SY.scarf}" stroke="${K}" stroke-width="6" stroke-linejoin="round"/>
    <path d="M${-4 * f} 78 l${28 * f} -4" stroke="${shade(SY.scarf, 0.75)}" stroke-width="6"/><rect x="-62" y="-18" width="124" height="36" rx="18" fill="${SY.scarf}" stroke="${K}" stroke-width="7"/>
    <path d="M-30 -16 v32 M0 -17 v34 M30 -16 v32" stroke="${shade(SY.scarf, 0.75)}" stroke-width="7"/></g>` : '';
  const tie = SY.tie ? `<path d="M${neck[0]} ${neck[1] + 2} l-12 14 l8 60 l4 10 l4 -10 l8 -60z" fill="${SY.tie}" stroke="${K}" stroke-width="5" stroke-linejoin="round"/>` : '';
  const sleeves = arms.map((a, i) => { const sh = shoulder(i ? 1 : -1); const m = [sh[0] + (a.j[0] - sh[0]) * 0.45, sh[1] + (a.j[1] - sh[1]) * 0.45];
    const c = (i ? 1 : -1) === backX ? shade(SHIRT, 0.86) : SHIRT;
    return `<path d="M${sh[0]} ${sh[1]} L${m[0]} ${m[1]}" stroke="${K}" stroke-width="40" stroke-linecap="round"/><path d="M${sh[0]} ${sh[1]} L${m[0]} ${m[1]}" stroke="${c}" stroke-width="28" stroke-linecap="round"/>`; });
  // st.bare = 0 | 1: that foot has lost its shoe (a sock);  style.shoe(f, i, st) → svg: other footwear, 0,0 = the ankle, the ground at y 10 (Dec 29)
  const shoes = legs.map((l, i) => `<g transform="translate(${l.e[0]},${l.e[1]})${st.toe ? ` rotate(${(st.toe[i ? 'r' : 'l'] || 0) * f})` : ''}">${SY.shoe ? SY.shoe(f, i, st) : st.bare === i
    ? `<path d="M${-12 * f} -8 h${30 * f} q${12 * f} 0 ${12 * f} 9 v3 h${-44 * f} q0 -12 2 -12z" fill="#f2efe4" stroke="${K}" stroke-width="5" stroke-linejoin="round"/><path d="M${-12 * f} -2 h${8 * f}" stroke="#ff7f8f" stroke-width="5"/>`
    : `<path d="M${-18 * f} -6 h${44 * f} q${10 * f} 0 ${10 * f} 10 v4 h${-56 * f} q0 -14 2 -14z" fill="#fff" stroke="${K}" stroke-width="6" stroke-linejoin="round"/>`}</g>`).join('');
  const H = st.hands || {};
  const handsSvg = arms.map((a, i) => { const k = i ? 'r' : 'l', g = st.grip && st.grip[k];
    return g ? gripHand(a.e, g.ang || 0, f, g.svg) : hand(a.e, a.A, H[k] || 'mitt', f); });
  const far = [0, 1].map(i => !!(st.far && st.far[i ? 'r' : 'l']));
  const near = list => list.filter((_, i) => !far[i]).join('');
  const farArms = [0, 1].map(i => far[i] ? arms[i].svg + sleeves[i] + handsSvg[i] : '').join('');
  const mid = st.mid ? `<g transform="scale(${1 / kx},${1 / ky}) translate(${-st.x},${-st.y})">${st.mid}</g>` : '';
  const head = face(hc, (P.torso + P.head) * f, st, f, id);
  const shadow = st.shadow ? `<ellipse cx="0" cy="4" rx="${95 + (st.lift || 0) * -0.2}" ry="16" fill="#000" opacity="${0.16 * Math.max(0.2, 1 - (st.lift || 0) / 300)}"/>` : '';
  const body = shadow + farArms + legs.map(l => l.svg).join('') + shoes + shirt + tie + (SY.chest ? SY.chest(neck, hip, f, st.t) : '') + head + scarf + mid + near(arms.map(a => a.svg)) + near(sleeves) + near(handsSvg);
  const tr = `translate(${st.x},${st.y}) scale(${kx},${ky})`;
  return { svg: `<g transform="${tr}">${body}</g>`, lhand: W(arms[0].e), rhand: W(arms[1].e), lelbow: W(arms[0].j), relbow: W(arms[1].j), head: W(hc), hr: 120 * s, mouth: W(add(hc, down((P.torso + P.head) * f), 55)),
    eyes: W([hc[0] + f * 0, hc[1] - 22]) };
}

function face(c, tilt, st, f, id) {
  const F = st.fx, t = st.t, L = st.look || [0.3 * f, 0];
  const blink = st.blink || 0, SY = st.style || {}, hs = SY.hair || 'spikes', lag = st.hairLag || 0;
  let hair = '', front = '';
  if (hs === 'spikes') hair = [-1, 0, 1].map(k => { const w = Math.sin(t * 7 + k) * (st.wind ? 10 : 2.5) + lag * 0.8;
    return `<path d="M${k * 22} -112 q${k * 14 + w} -36 ${k * 26 + w * 1.6} -58" stroke="${K}" stroke-width="8" fill="none" stroke-linecap="round"/>`; }).join('');
  if (hs === 'pony') { const w = Math.sin(t * 3) * 6 + lag;
    hair = `<path d="M${-92 * f} -70 q${-80 * f} 10 ${-70 * f + w} 110 q${-40 * f} -30 ${-20 * f} -110z" fill="${SY.hairc || '#3a2418'}" stroke="${K}" stroke-width="7" stroke-linejoin="round"/>`;
    front = `<path d="M-121 -40 Q-110 -126 0 -125 Q110 -126 121 -40 Q60 -100 -10 -78 Q-70 -100 -121 -40z" fill="${SY.hairc || '#3a2418'}" stroke="${K}" stroke-width="7" stroke-linejoin="round"/>
      <path d="M-40 -110 q30 -10 60 -4" stroke="#6b4a36" stroke-width="6" fill="none" stroke-linecap="round"/>
      ${st.nobow ? '' : `<path d="M${-70 * f} -112 l-26 -22 l4 36z M${-70 * f} -112 l26 -22 l-4 36z" fill="#ff4f8b" stroke="${K}" stroke-width="5" stroke-linejoin="round"/>`}`; }
  // Dec 20: volume hair styles for guests (afro, bun, curly, bob) and a beard. They follow through: `hairBob`
  // (-1..1, e.g. from a jump or a jog) squashes and stretches the volume, `hairLag` sways it, and it breathes a little.
  if (hs === 'afro' || hs === 'bun' || hs === 'curly' || hs === 'bob') {
    const HC = SY.hairc || '#2b1d14', HL = shade(HC, 2.2), bob = (st.hairBob || 0) + Math.sin(t * 3.1) * 0.02;
    const vol = (svg, ay = 40) => `<g transform="translate(0,${ay}) skewX(${lag * 0.35}) scale(${1 - bob * 0.07},${1 + bob * 0.1}) translate(0,${-ay})">${svg}</g>`;
    // a cloud of bumps along an elliptic arc: thick dark circles first, the fills on top, so it reads as one outlined mass
    const cloud = (cx, cy, rx, ry, n, r, a0, a1, fillMid = true) => {
      const P = [...Array(n)].map((_, k) => { const a = rad(a0 + (a1 - a0) * k / (n - 1)); return [cx + Math.cos(a) * rx, cy + Math.sin(a) * ry, r * (0.88 + 0.12 * ((k * 5) % 3))]; });
      return `<g stroke="${K}" stroke-width="16">${P.map(p => `<circle cx="${p[0]}" cy="${p[1]}" r="${p[2]}" fill="${K}"/>`).join('')}</g>
        ${P.map(p => `<circle cx="${p[0]}" cy="${p[1]}" r="${p[2]}" fill="${HC}"/>`).join('')}${fillMid ? `<ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" fill="${HC}"/>` : ''}`; };
    const curlMarks = pts => pts.map(([x, y, a]) => `<path transform="translate(${x},${y}) rotate(${a})" d="M-9 4 q0 -12 10 -11 q9 2 6 10" stroke="${HL}" stroke-width="5" fill="none" stroke-linecap="round" opacity=".8"/>`).join('');
    // the fringe over the forehead: a scalloped lower edge (curls hanging down) or a straight cut
    const fringe = (y0, bumps, depth) => { let d = `M-125 -26 Q-122 -134 0 -136 Q122 -134 125 -26 Q116 ${y0 + 20} 100 ${y0}`; const step = 200 / bumps;
      for (let k = 0; k < bumps; k++) { const xa = 100 - k * step; d += ` Q${xa - step / 2} ${y0 + depth} ${xa - step} ${y0}`; }
      return `<path d="${d} Q-116 ${y0 + 20} -125 -26Z" fill="${HC}" stroke="${K}" stroke-width="7" stroke-linejoin="round"/>`; };
    if (hs === 'afro') {
      hair = vol(cloud(0, -46, 150, 136, 13, 50, -205, 25) + curlMarks([[-120, -40, -30], [-80, -150, 10], [10, -178, 0], [96, -150, 30], [140, -46, 70], [-40, -120, 0], [60, -110, 20]]));
      front = vol(fringe(-98, 6, 16));
    }
    if (hs === 'bun') {
      const sway = Math.sin(t * 2.6) * 3 + lag * 0.6;
      hair = vol(`<circle cx="${sway}" cy="-158" r="50" fill="${HC}" stroke="${K}" stroke-width="8"/><path d="M${sway - 30} -170 q24 -18 50 -2" stroke="${HL}" stroke-width="6" fill="none" stroke-linecap="round"/>`, -110);
      front = `<path d="M-121 -40 Q-110 -128 0 -128 Q110 -128 121 -40 Q70 -110 0 -104 Q-70 -110 -121 -40z" fill="${HC}" stroke="${K}" stroke-width="7" stroke-linejoin="round"/>
        <path d="M-30 -122 q30 -8 64 0" stroke="${HL}" stroke-width="6" fill="none" stroke-linecap="round" opacity=".8"/>
        <ellipse cx="${sway * 0.5}" cy="-118" rx="30" ry="10" fill="${SY.band || '#ff4f8b'}" stroke="${K}" stroke-width="5"/>`;
    }
    if (hs === 'curly') {
      hair = vol(cloud(0, -10, 128, 112, 7, 34, -210, 30, false));
      front = vol(cloud(0, -24, 112, 104, 9, 30, -168, -12, false) + curlMarks([[-90, -82, -20], [-40, -122, 0], [20, -128, 10], [78, -96, 30]]));
    }
    if (hs === 'bob') {
      hair = vol(`<path d="M-142 -30 Q-152 -156 0 -158 Q152 -156 142 -30 L150 72 Q128 92 100 76 L-100 76 Q-128 92 -150 72Z" fill="${HC}" stroke="${K}" stroke-width="8" stroke-linejoin="round"/>`);
      front = `<path d="M-127 -20 Q-124 -140 0 -142 Q124 -140 127 -20 Q120 -84 102 -96 Q50 -88 0 -96 Q-50 -88 -102 -96 Q-120 -84 -127 -20Z" fill="${HC}" stroke="${K}" stroke-width="7" stroke-linejoin="round"/>
        <path d="M-50 -128 q40 -12 90 -2" stroke="${HL}" stroke-width="7" fill="none" stroke-linecap="round" opacity=".8"/>`;
    }
  }
  if (hs === 'bald') front = `<path d="M-127 -6 q-8 -52 22 -74 q-6 32 4 66z M127 -6 q8 -52 -22 -74 q6 32 -4 66z" fill="#8f8f8f" stroke="${K}" stroke-width="6" stroke-linejoin="round"/>
      <path d="M-50 -98 q24 -14 52 -10" stroke="#fff" stroke-width="10" fill="none" stroke-linecap="round" opacity=".9"/>`;
  if (SY.beard) front += `<path d="M-126 -6 Q-128 112 0 140 Q128 112 126 -6 Q116 40 92 52 Q70 104 0 106 Q-70 104 -92 52 Q-116 40 -126 -6Z" fill="${SY.beard}" stroke="${K}" stroke-width="7" stroke-linejoin="round"/>
      <path d="M-60 118 q16 8 30 6 M30 124 q18 -2 32 -10" stroke="${shade(SY.beard, 1.8)}" stroke-width="5" fill="none" stroke-linecap="round"/>`;
  const closed = F.closed || 0;
  const sn = st.sneeze || 0; // 0..1: the build-up (ah... ah...), above 1: the CHOO
  const eye = (cx, side) => {
    const r = F.eye, ry = r * 1.12;
    const b = F.brow, bx1 = cx - side * r * 0.9, bx2 = cx + side * r * 0.9;
    const boost = st.browUp || 0;
    const by1 = -22 - ry - 14 - b[0] - boost, by2 = -22 - ry - 14 - b[1] - boost;
    const brow = `<path d="M${bx1} ${by1} Q${cx} ${Math.min(by1, by2) - 6} ${bx2} ${by2}" stroke="${K}" stroke-width="9" fill="none" stroke-linecap="round"/>`;
    if (sn > 1) { // the CHOO: eyes squeezed shut into chevrons, brows scrunched down
      const tip = cx - side * r * 0.55;
      return `<path d="M${cx + side * r} -46 L${tip} -24 L${cx + side * r} -2" stroke="${K}" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`
        + `<path d="M${cx - side * r * 0.9} -78 Q${cx} -66 ${cx + side * r * 0.9} -58" stroke="${K}" stroke-width="9" fill="none" stroke-linecap="round"/>`;
    }
    if (st.dizzy > 0.5) { // dizzy (Dec 23): spiral eyes that keep turning (after a spin, a fall, a pop)
      const rot = ((t || 0) * 420 * side) % 360, sp = Array.from({ length: 22 }, (_, k) => { const a = k * 0.62, rr = 3 + k * (r * 0.9 / 22); return `${k ? 'L' : 'M'}${(Math.cos(a) * rr).toFixed(1)} ${(Math.sin(a) * rr).toFixed(1)}`; }).join(' ');
      return `<ellipse cx="${cx}" cy="-22" rx="${r}" ry="${ry}" fill="#fff" stroke="${K}" stroke-width="7"/><path transform="translate(${cx},-22) rotate(${rot})" d="${sp}" stroke="${K}" stroke-width="6" fill="none" stroke-linecap="round"/>` + brow;
    }
    if (closed > 0.5 || (st.wink && st.wink * f === side)) return `<path d="M${cx - r} -14 Q${cx} -52 ${cx + r} -14" stroke="${K}" stroke-width="8" fill="none" stroke-linecap="round"/>` + brow;
    const lid = Math.max(F.lid, blink, Math.min(0.62, sn * 0.62));
    const px = cx + L[0] * r * 0.45, py = -22 + L[1] * r * 0.45;
    const clip = `e${id}_${side + 1}`;
    const lidY = -22 - ry + lid * 2 * ry;
    const pupil = F.star ? `<path transform="translate(${px},${py})" d="M0 -16 L4 -4 L16 0 L4 4 L0 16 L-4 4 L-16 0 L-4 -4Z" fill="${K}"/><circle cx="${px}" cy="${py}" r="${r * 0.3}" fill="${K}"/><path transform="translate(${px + 5},${py - 6})" d="M0 -7 L2 -2 L7 0 L2 2 L0 7 L-2 2 L-7 0 L-2 -2Z" fill="#fff"/>`
      : st.sparkle > 0 ? (() => { const sp = Math.min(1, st.sparkle), pr = r * (0.45 + 0.17 * sp); // sparkle eyes (Dec 21): big glossy pupils, two highlights
          return `<circle cx="${px}" cy="${py}" r="${pr}" fill="${K}"/><circle cx="${px}" cy="${py + pr * 0.35}" r="${pr * 0.55}" fill="#3a5a8c" opacity="${0.7 * sp}"/>`
            + `<circle cx="${px + pr * 0.32}" cy="${py - pr * 0.38}" r="${5 + 5 * sp}" fill="#fff"/><circle cx="${px - pr * 0.36}" cy="${py + pr * 0.3}" r="${2.2 + 2.5 * sp}" fill="#fff"/>`; })()
      : `<circle cx="${px}" cy="${py}" r="${r * 0.45}" fill="${K}"/><circle cx="${px + 5}" cy="${py - 6}" r="5" fill="#fff"/><circle cx="${px - 6}" cy="${py + 6}" r="2.2" fill="#fff"/>`;
    return `<clipPath id="${clip}"><ellipse cx="${cx}" cy="-22" rx="${r}" ry="${ry}"/></clipPath>
      <ellipse cx="${cx}" cy="-22" rx="${r}" ry="${ry}" fill="#fff"/>
      <g clip-path="url(#${clip})">${pupil}<rect x="${cx - r - 2}" y="${-22 - ry - 2}" width="${2 * r + 4}" height="${Math.max(0, lidY + ry + 22 + 2)}" fill="#f1efe6"/></g>
      <ellipse cx="${cx}" cy="-22" rx="${r}" ry="${ry}" fill="none" stroke="${K}" stroke-width="7"/>
      ${lid > 0.08 ? `<path d="M${cx - r} ${lidY} Q${cx} ${lidY - 4} ${cx + r} ${lidY}" stroke="${K}" stroke-width="7" fill="none" stroke-linecap="round"/>` : ''}`
      + (st.sparkle > 0.3 ? [0, 1].map(k => { const tw = 0.6 + 0.4 * Math.sin((t || 0) * 9 + k * 2 + side), sx = cx + side * (r + 8 + k * 14), sy = -22 - ry - 4 + k * 22, sz = (k ? 0.55 : 0.9) * tw * Math.min(1, st.sparkle);
          return `<path transform="translate(${sx},${sy}) scale(${sz})" d="M0 -16 L4 -4 L16 0 L4 4 L0 16 L-4 4 L-16 0 L-4 -4Z" fill="#fff6b0" stroke="${K}" stroke-width="3"/>`; }).join('') : '')
      + (st.tears > 0 ? (() => { const u = Math.min(1, st.tears), y0 = -22 + ry * 0.7, len = 40 + 70 * u, w = 9 + 5 * u, wob = Math.sin((t || 0) * 12 + side) * 3; // tears (Dec 21): two little streams
          return `<path d="M${cx - w / 2} ${y0} Q${cx - w + wob} ${y0 + len * 0.6} ${cx - w / 2 + wob} ${y0 + len} Q${cx + wob} ${y0 + len + 10} ${cx + w / 2 + wob} ${y0 + len} Q${cx + w + wob} ${y0 + len * 0.6} ${cx + w / 2} ${y0}Z" fill="#9fdcff" stroke="${K}" stroke-width="4" opacity="${0.4 + 0.6 * u}"/>`; })() : '') + brow;
  };
  const talk = st.talk || 0, vis = st.vis ?? 0.5;
  let m;
  const base = F.mouth;
  if (talk > 0.06) {
    const w = (base === 'o' || base === 'smallo' ? 24 : 34) * (0.75 + 0.5 * vis), h = 8 + talk * 42;
    const mc = `m${id}`;
    const shape = `M${-w} 50 Q0 ${50 + h * 2} ${w} 50 Q0 ${50 + h * 0.3 - (base === 'smile' || base === 'grin' || base === 'laugh' ? 6 : 0)} ${-w} 50Z`;
    m = `<clipPath id="${mc}"><path d="${shape}"/></clipPath><path d="${shape}" fill="#6e1a1f"/>
      <g clip-path="url(#${mc})"><rect x="${-w}" y="${44}" width="${2 * w}" height="${Math.min(14, h * 0.4)}" fill="#fff"/><ellipse cx="0" cy="${50 + h * 1.3}" rx="${w * 0.55}" ry="${h * 0.45}" fill="#e2626b"/></g>
      <path d="${shape}" fill="none" stroke="${K}" stroke-width="7" stroke-linejoin="round"/>`;
  } else m = {
    smile: `<path d="M-36 52 q36 30 72 0" stroke="${K}" stroke-width="8" fill="none" stroke-linecap="round"/>`,
    grin: `<path d="M-42 46 q42 46 84 0 q-42 12 -84 0z" fill="#6e1a1f" stroke="${K}" stroke-width="7" stroke-linejoin="round"/><path d="M-36 49 q36 9 72 0 v6 q-36 8 -72 0z" fill="#fff"/>`,
    laugh: `<path d="M-46 44 q46 62 92 0 q-46 10 -92 0z" fill="#6e1a1f" stroke="${K}" stroke-width="7" stroke-linejoin="round"/><path d="M-40 47 q40 9 80 0 v7 q-40 8 -80 0z" fill="#fff"/><ellipse cx="0" cy="76" rx="20" ry="9" fill="#e2626b"/>`,
    o: `<ellipse cx="0" cy="66" rx="20" ry="26" fill="#6e1a1f" stroke="${K}" stroke-width="7"/>`,
    smallo: `<ellipse cx="4" cy="62" rx="11" ry="13" fill="#6e1a1f" stroke="${K}" stroke-width="6"/>`,
    frown: `<path d="M-30 74 q30 -22 60 0" stroke="${K}" stroke-width="8" fill="none" stroke-linecap="round"/>`,
    flat: `<path d="M-28 64 h56" stroke="${K}" stroke-width="8" fill="none" stroke-linecap="round"/>`,
    smirk: `<path d="M-26 62 q34 16 54 -16" stroke="${K}" stroke-width="8" fill="none" stroke-linecap="round"/>`,
    wobble: `<path d="M-34 68 q11 -12 22 0 q12 12 24 0 q10 -10 20 0" stroke="${K}" stroke-width="8" fill="none" stroke-linecap="round"/>`,
  }[base];
  if (sn > 0) { // sneeze mouth and a wrinkled nose
    const nose = `<path d="M-16 18 q8 -8 16 0 q8 -8 16 0" stroke="${K}" stroke-width="5" fill="none" stroke-linecap="round" opacity="${Math.min(1, sn * 1.5)}"/>`;
    m = nose + (sn <= 1 ? `<ellipse cx="0" cy="${62 + 4 * sn}" rx="${12 + 10 * sn}" ry="${12 + 20 * sn}" fill="#6e1a1f" stroke="${K}" stroke-width="7"/>`
      : `<path d="M-62 46 Q0 34 62 46 Q50 104 0 106 Q-50 104 -62 46Z" fill="#6e1a1f" stroke="${K}" stroke-width="7" stroke-linejoin="round"/><path d="M-50 47 Q0 38 50 47 v8 Q0 47 -50 55z" fill="#fff"/><ellipse cx="0" cy="88" rx="26" ry="11" fill="#e2626b"/>`);
  }
  const acc = (SY.glasses && !(st.shades > 0.99) ? `<g fill="none" stroke="${K}" stroke-width="8"><circle cx="-44" cy="-22" r="${F.eye + 12}"/><circle cx="44" cy="-22" r="${F.eye + 12}"/><path d="M-${32 - F.eye} -26 H${32 - F.eye}"/></g>` : '')
    + (SY.stache ? `<path d="M-48 40 q24 -22 48 -6 q24 -16 48 6 q-24 13 -48 0 q-24 13 -48 0z" fill="#707070" stroke="${K}" stroke-width="6" stroke-linejoin="round"/>` : '')
    + (st.shades > 0 ? `<g opacity="${Math.min(1, st.shades)}"><path d="M-96 -44 H96 L90 -32 Q84 6 52 8 Q16 8 10 -26 H-10 Q-16 8 -52 8 Q-84 6 -90 -32Z" fill="#111" stroke="${K}" stroke-width="6" stroke-linejoin="round"/>
        <path d="M-78 -32 l24 -6 M34 -32 l24 -6" stroke="#9fd3ff" stroke-width="7" stroke-linecap="round"/></g>` : '')
    // tongue out (Dec 22): st.tongue 0..1 pokes a pink tongue out of the mouth, wagging side to side (a raspberry, a
    // silly face); pair it with a 'laugh' or 'grin' mouth. Its length grows with the value.
    + (st.tongue > 0 ? (() => { const u = Math.min(1, st.tongue), len = 22 + 46 * u, w = 26 + 6 * u, wag = Math.sin((t || 0) * 14) * 12 * u, y0 = 58;
        return `<g transform="rotate(${wag} 0 ${y0})"><path d="M${-w} ${y0} Q${-w} ${y0 + len} 0 ${y0 + len + 6} Q${w} ${y0 + len} ${w} ${y0}Z" fill="#ff6f86" stroke="${K}" stroke-width="7" stroke-linejoin="round"/>
          <path d="M0 ${y0 + 6} V${y0 + len - 8}" stroke="#d94a64" stroke-width="5" stroke-linecap="round"/><ellipse cx="${-w * 0.4}" cy="${y0 + len * 0.45}" rx="6" ry="9" fill="#fff" opacity=".45"/></g>`; })() : '')
    + (st.drool ?`<path d="M${22 * f} 66 q4 ${18 + st.drool * 20} 0 ${26 + st.drool * 26} q-8 -4 -4 -12z" fill="#bfe8ff" stroke="${K}" stroke-width="4"/>` : '')
    + (st.blush ? `<ellipse cx="-80" cy="28" rx="24" ry="12" fill="#ff7f8f" opacity="${0.65 * st.blush}"/><ellipse cx="80" cy="28" rx="24" ry="12" fill="#ff7f8f" opacity="${0.65 * st.blush}"/>` : '');
  const cap = SY.cap && !st.nocap ? capSvg(SY.cap, f) : '';
  const sweat = st.sweat ? `<path d="M${104 * f} ${-70 + (t * 60 % 40)} q16 26 0 36 q-16 -10 0 -36z" fill="#7fd0ff" stroke="${K}" stroke-width="5"/>` : '';
  const hg = `hg${id}`;
  return `<g transform="translate(${c[0]},${c[1]}) rotate(${tilt})">
    <radialGradient id="${hg}" cx="${50 + 14 * f}%" cy="34%" r="70%"><stop offset="0.55" stop-color="#fdfdf8"/><stop offset="1" stop-color="#dcd8cb"/></radialGradient>
    ${hair}${st.puff > 0 ? [-1, 1].map(sd => `<ellipse cx="${sd * (92 + 20 * st.puff)}" cy="34" rx="${16 + 26 * st.puff}" ry="${14 + 22 * st.puff}" fill="#ebe7dc" stroke="${K}" stroke-width="9"/>`).join('') : ''}<ellipse cx="0" cy="0" rx="128" ry="120" fill="url(#${hg})" stroke="${K}" stroke-width="9"/>${st.puff > 0 ? [-1, 1].map(sd => `<ellipse cx="${sd * (92 + 20 * st.puff)}" cy="34" rx="${16 + 26 * st.puff}" ry="${14 + 22 * st.puff}" fill="#ebe7dc"/><ellipse cx="${sd * (96 + 20 * st.puff)}" cy="42" rx="${12 + 10 * st.puff}" ry="${6 + 5 * st.puff}" fill="#ff7f8f" opacity="${0.55 * st.puff}"/>`).join('') : ''}${front}${cap}
    <g transform="translate(${L[0] * 10},${L[1] * 6})">${eye(-44, -1)}${eye(44, 1)}${st.puff > 0.5 ? `<ellipse cx="0" cy="60" rx="12" ry="9" fill="#6e1a1f" stroke="${K}" stroke-width="6"/>` : m}${acc}</g>${SY.hat && !st.nocap ? SY.hat(f, t) : ''}${sweat}${st.dizzy > 0 ? (() => { const u = Math.min(1, st.dizzy); // three stars circle the head (Dec 23)
      return [0, 1, 2].map(k => { const a = (t || 0) * 5 + k * 2.094, x = Math.cos(a) * 150, y = -150 + Math.sin(a) * 34, sz = (0.8 + 0.25 * Math.sin(a)) * u;
        return `<path transform="translate(${x.toFixed(1)},${y.toFixed(1)}) scale(${(sz * 1.6).toFixed(2)}) rotate(${(t || 0) * 200 + k * 40})" d="M0 -16 L4 -4 L16 0 L4 4 L0 16 L-4 4 L-16 0 L-4 -4Z" fill="#ffe36b" stroke="${K}" stroke-width="3" opacity="${Math.sin(a) < -0.2 ? 0.75 : 1}"/>`; }).join(''); })() : ''}</g>`;
}

function capSvg(col, f = 1) {
  return `<g><path d="M-122 -44 Q-118 -136 0 -136 Q118 -136 122 -44 Z" fill="${col}" stroke="${K}" stroke-width="8" stroke-linejoin="round"/>
    <path d="M-60 -126 Q-20 -138 30 -132" stroke="#fff" stroke-width="8" fill="none" opacity=".5" stroke-linecap="round"/>
    <path d="M${40 * f} -44 Q${150 * f} -52 ${176 * f} -34 Q${120 * f} -22 ${40 * f} -34Z" fill="${col}" stroke="${K}" stroke-width="7" stroke-linejoin="round"/>
    <circle cx="0" cy="-136" r="9" fill="${col}" stroke="${K}" stroke-width="5"/><path d="M-122 -50 H122" stroke="${K}" stroke-width="5" opacity=".35"/></g>`;
}
module.exports = { capSvg, POSES, FACES, lerpPose, lerpFace, draw, K };
