// "What if you fell INSIDE a snow globe?" Christmas Day in the old toy shop. The globe on the table swallows Max and Zoe:
// a tiny village, snow that tastes like sugar, a sleigh ride... that ends flat against the sky, because the sky is glass.
// But then the toymaker picks the globe up: his face fills the sky and he gives it a good SHAKE. They hang on to the clock
// tower, he sees them, opens the bottom and pours them out... while a much bigger eye looks in through the shop window.
const S = require('../../lib/stage.js');
const A = require('../../lib/interact.js');
const { K, clamp, ease, eout, ein, back, lerp, prog, bell, hash, ring, track, arc, POS, poseAt, poseLag, faceAt, gest, R, image, unrot } = S;
const DUR = [2.6, 2.1, 2.5, 2.3, 2.3, 2.7, 3.0, 2.5, 3.3, 3.8];
const OFF = [0.15, 0.7, 0.2, 0.25, 0.6, 0.35, 0.3, 0.55, 0.45, 0.35];
const GROUND = 1740;
// key moments inside the shots, shared with audio.py
const SUCK = 1.75, LAND1 = 0.42, BONK = 0.22, POP = 0.18, OUT = 0.62, EYE = 1.95;
const APRON = (n, h) => `<path d="M${n[0] - 30} ${n[1] + 10} L${n[0] - 46} ${h[1] + 4} Q${n[0]} ${h[1] + 34} ${n[0] + 46} ${h[1] + 4} L${n[0] + 30} ${n[1] + 10}Z" fill="#8a4b2a" stroke="${K}" stroke-width="6" stroke-linejoin="round"/>
  <path d="M${n[0] - 30} ${n[1] + 12} q-4 -14 6 -22 M${n[0] + 30} ${n[1] + 12} q4 -14 -6 -22" stroke="${K}" stroke-width="7" fill="none"/><rect x="${n[0] - 22}" y="${n[1] + 74}" width="44" height="34" rx="6" fill="#a8623a" stroke="${K}" stroke-width="4"/><path d="M${n[0] - 6} ${n[1] + 74} l-4 -26 M${n[0] + 6} ${n[1] + 74} l5 -30" stroke="#ffd23b" stroke-width="7" stroke-linecap="round"/>`;
const STY = { Z: { shirt: '#7c5cff', hair: 'pony', scarf: '#ff4f8b' }, M: { shirt: '#ff8a1f', scarf: '#2fa8e0' }, G: { shirt: '#3f8a6a', hair: 'bald', stache: 1, glasses: 1, chest: APRON } };
const HOME = { M: { x: 420, y: GROUND, s: 0.95, face: 1 }, Z: { x: 210, y: GROUND - 12, s: 0.95, face: 1 }, G: { x: 850, y: GROUND, s: 1.05, face: -1 } };

// ---------- props
// the snow globe: x,y = the middle of the ball; tilt in degrees; stir 0..1 = how wild the snow is inside; open: no base
function globe(x, y, r, T, { tilt = 0, stir = 0.3, open = 0, glow = 0, empty = 0 } = {}) {
  const w = (r * 2.3) / 1000, id = Math.round(x + r);
  const fl = Array.from({ length: 34 }, (_, k) => { const a = hash(k) * 6.28 + T * (0.4 + 5 * stir) * (0.6 + hash(k + 9)), d = r * 0.86 * Math.sqrt(hash(k + 3)), py = stir > 0.5 ? Math.sin(a) * d : ((hash(k + 5) * 2 + T * 0.35) % 2 - 1) * r * 0.86;
    return `<circle cx="${(Math.cos(a) * d).toFixed(1)}" cy="${py.toFixed(1)}" r="${(r * (0.016 + 0.018 * hash(k + 7))).toFixed(1)}" fill="#fff"/>`; }).join('');
  const base = `<path d="M${-r * 0.74} ${r * 0.72} L${-r * 0.9} ${r * 1.22} Q0 ${r * 1.42} ${r * 0.9} ${r * 1.22} L${r * 0.74} ${r * 0.72} Q0 ${r * 0.98} ${-r * 0.74} ${r * 0.72}Z" fill="#8a4b2a" stroke="${K}" stroke-width="8" stroke-linejoin="round"/><path d="M${-r * 0.8} ${r * 0.9} Q0 ${r * 1.14} ${r * 0.8} ${r * 0.9}" stroke="#b9713f" stroke-width="${r * 0.05}" fill="none"/><rect x="${-r * 0.26}" y="${r * 1.06}" width="${r * 0.52}" height="${r * 0.17}" rx="6" fill="#ffd23b" stroke="${K}" stroke-width="5"/>`;
  return `${glow ? `<circle cx="${x}" cy="${y}" r="${r * (1.6 + 0.1 * Math.sin(T * 9))}" fill="url(#halo)" opacity="${glow}"/>` : ''}<g transform="translate(${x},${y}) rotate(${tilt})">${open ? '' : base}<clipPath id="gc${id}"><circle r="${r}"/></clipPath><g clip-path="url(#gc${id})"><image href="${image('snow_village_wide')}" x="${-610 * w}" y="${-1190 * w}" width="${1220 * w}" height="${2168 * w}"/>${empty ? '' : fl}
    <circle r="${r}" fill="none" stroke="#0c3a63" stroke-width="${r * 0.22}" opacity=".18"/></g><circle r="${r}" fill="#bfe6ff" opacity=".14"/><circle r="${r}" fill="none" stroke="${K}" stroke-width="9"/>
    <path d="M${-r * 0.74} ${-r * 0.36} A${r * 0.82} ${r * 0.82} 0 0 1 ${-r * 0.12} ${-r * 0.8}" stroke="#fff" stroke-width="${r * 0.085}" fill="none" stroke-linecap="round" opacity=".9"/><circle cx="${r * 0.62}" cy="${-r * 0.5}" r="${r * 0.06}" fill="#fff" opacity=".85"/><path d="M${r * 0.3} ${r * 0.82} A${r * 0.88} ${r * 0.88} 0 0 0 ${r * 0.8} ${r * 0.36}" stroke="#fff" stroke-width="${r * 0.04}" fill="none" stroke-linecap="round" opacity=".5"/></g>`;
}
const table = (x, y) => `<path d="M${x - 24} ${y} L${x - 40} ${GROUND + 6} M${x + 24} ${y} L${x + 40} ${GROUND + 6}" stroke="${K}" stroke-width="34" stroke-linecap="round"/><path d="M${x - 24} ${y} L${x - 40} ${GROUND + 6} M${x + 24} ${y} L${x + 40} ${GROUND + 6}" stroke="#a8623a" stroke-width="20" stroke-linecap="round"/><ellipse cx="${x}" cy="${y + 12}" rx="236" ry="44" fill="${K}"/><ellipse cx="${x}" cy="${y}" rx="228" ry="38" fill="#c67d48" stroke="${K}" stroke-width="8"/><path d="M${x - 160} ${y - 8} q150 -20 300 -2" stroke="#e2a56c" stroke-width="7" fill="none" stroke-linecap="round"/>`;
const flakes = (T, n, gust = 0, sp = 1, swirl = 0) => Array.from({ length: n }, (_, k) => { const z = 0.45 + hash(k) * 0.95; let x, y;
  if (swirl) { const a = hash(k + 2) * 6.28 + T * 7 * (0.6 + hash(k + 8) * 0.8) * Math.sign(Math.sin(T * 5) + 0.2), d = 120 + 1100 * hash(k + 6); x = 540 + Math.cos(a) * d; y = 960 + Math.sin(a) * d; }
  else { y = (hash(k + 50) * 2000 + T * 150 * z * sp) % 2000 - 40; x = ((hash(k + 90) * 1200 + Math.sin(T * 0.9 + k) * 34 * z + T * gust * z) % 1200 + 1200) % 1200 - 60; }
  return `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${(6.4 * z).toFixed(1)}" fill="#fff" opacity="${(0.5 + 0.45 * hash(k + 7)).toFixed(2)}"/>`; }).join('');
// inside the globe the sky is glass: the warm shop shows through it, far away and enormous, and the glass shines
const DOME = `<linearGradient id="skyM" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".62" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient><mask id="sky"><rect x="-400" y="-400" width="1900" height="1330" fill="url(#skyM)"/></mask>`;
const dome = (o = 0.5) => `<g mask="url(#sky)" opacity="${o}"><image href="${image('toy_shop_close')}" x="-420" y="-900" width="1920" height="3412" preserveAspectRatio="none"/></g><path d="M-150 1000 A760 900 0 0 1 340 40" stroke="#fff" stroke-width="46" fill="none" stroke-linecap="round" opacity=".5"/><path d="M-110 1130 A800 940 0 0 1 -96 1060" stroke="#fff" stroke-width="40" fill="none" stroke-linecap="round" opacity=".5"/><path d="M900 120 q110 110 150 250" stroke="#fff" stroke-width="22" fill="none" stroke-linecap="round" opacity=".4"/>`;
function sled(x, y, s, rot) { // x,y = the middle of the seat
  return `<g transform="translate(${x},${y}) rotate(${rot}) scale(${s})"><path d="M-170 74 H150 Q214 74 214 6 Q214 -24 188 -24" stroke="${K}" stroke-width="24" fill="none" stroke-linecap="round"/><path d="M-170 74 H150 Q214 74 214 6 Q214 -24 188 -24" stroke="#ffd23b" stroke-width="11" fill="none" stroke-linecap="round"/><path d="M-120 70 V20 M110 70 V20" stroke="${K}" stroke-width="20"/><rect x="-176" y="0" width="336" height="34" rx="14" fill="#e23b4e" stroke="${K}" stroke-width="8"/><path d="M-156 10 H140" stroke="#ff8a96" stroke-width="7" stroke-linecap="round"/></g>`;
}
const pine = (x, y, s) => `<g transform="translate(${x},${y}) scale(${s})"><rect x="-16" y="-50" width="32" height="60" fill="#7a4a24" stroke="${K}" stroke-width="7"/>${[[0, 130, 150], [90, 108, 140], [176, 82, 130]].map(([dy, w, h]) => `<path d="M0 ${-60 - dy - h} L${w} ${-40 - dy} Q0 ${-14 - dy} ${-w} ${-40 - dy}Z" fill="#2f7a68" stroke="${K}" stroke-width="8" stroke-linejoin="round"/><path d="M0 ${-60 - dy - h} L${w * 0.45} ${-60 - dy - h * 0.42} Q${w * 0.2} ${-70 - dy - h * 0.3} 0 ${-66 - dy - h * 0.42} Q${-w * 0.2} ${-56 - dy - h * 0.3} ${-w * 0.45} ${-60 - dy - h * 0.42}Z" fill="#fff" stroke="${K}" stroke-width="6" stroke-linejoin="round"/>`).join('')}</g>`;
const snowman = (x, y, s, T) => `<g transform="translate(${x},${y}) scale(${s}) rotate(${Math.sin(T * 2) * 1.5})"><circle cx="0" cy="-90" r="94" fill="#fff" stroke="${K}" stroke-width="8"/><circle cx="0" cy="-226" r="68" fill="#fff" stroke="${K}" stroke-width="8"/><path d="M40 -120 a94 94 0 0 1 -30 118" stroke="#cfe0f2" stroke-width="16" fill="none" stroke-linecap="round"/><circle cx="-22" cy="-240" r="8" fill="${K}"/><circle cx="24" cy="-240" r="8" fill="${K}"/><path d="M0 -224 l58 12 l-56 10z" fill="#ff8a1f" stroke="${K}" stroke-width="5" stroke-linejoin="round"/><path d="M-22 -200 q20 16 40 2" stroke="${K}" stroke-width="6" fill="none" stroke-linecap="round"/><rect x="-62" y="-296" width="124" height="16" rx="8" fill="#222" stroke="${K}" stroke-width="4"/><rect x="-42" y="-366" width="84" height="74" rx="8" fill="#222" stroke="${K}" stroke-width="5"/><rect x="-42" y="-316" width="84" height="16" fill="#e23b4e"/>${[-120, -86, -52].map(v => `<circle cx="4" cy="${v}" r="8" fill="${K}"/>`).join('')}</g>`;
// the top of the clock tower, big: the middle of the clock is x,y; hand = the angle of the minute hand
function tower(x, y, s, ang, T) {
  const tip = [x + Math.sin(ang) * 176 * s, y - Math.cos(ang) * 176 * s];
  return { tip, spire: [x, y - 640 * s], svg: `<g transform="translate(${x},${y}) scale(${s})"><rect x="-196" y="200" width="392" height="1500" fill="#ffe2a0" stroke="${K}" stroke-width="10"/><path d="M110 200 h86 v1500 h-86z" fill="#000" opacity=".08"/><path d="M-232 206 H232 l-24 50 H-208Z" fill="#fff" stroke="${K}" stroke-width="9" stroke-linejoin="round"/><rect x="-58" y="330" width="116" height="170" rx="58" fill="#7fc4e8" stroke="${K}" stroke-width="9"/>
    <rect x="-216" y="-216" width="432" height="424" rx="10" fill="#fff3cf" stroke="${K}" stroke-width="10"/><path d="M140 -210 h70 v412 h-70z" fill="#000" opacity=".07"/><circle r="178" fill="#fffdf4" stroke="#c8603a" stroke-width="26"/><circle r="192" fill="none" stroke="${K}" stroke-width="8"/><circle r="164" fill="none" stroke="${K}" stroke-width="6"/>${Array.from({ length: 12 }, (_, k) => `<path d="M0 -150 v${k % 3 ? 14 : 30}" transform="rotate(${k * 30})" stroke="${K}" stroke-width="${k % 3 ? 8 : 13}" stroke-linecap="round"/>`).join('')}
    <path d="M0 0 L${Math.sin(ang * 0.083 + 2) * 88} ${-Math.cos(ang * 0.083 + 2) * 88}" stroke="${K}" stroke-width="20" stroke-linecap="round"/><path d="M${-Math.sin(ang) * 34} ${Math.cos(ang) * 34} L${Math.sin(ang) * 196} ${-Math.cos(ang) * 196}" stroke="${K}" stroke-width="22" stroke-linecap="round"/><path d="M0 0 L${Math.sin(ang) * 186} ${-Math.cos(ang) * 186}" stroke="#e23b4e" stroke-width="10" stroke-linecap="round"/><circle r="17" fill="#e23b4e" stroke="${K}" stroke-width="7"/>
    <path d="M-250 -206 L0 -560 L250 -206 Q0 -160 -250 -206Z" fill="#c8603a" stroke="${K}" stroke-width="10" stroke-linejoin="round"/><path d="M-196 -284 L0 -560 L196 -284 Q150 -300 110 -268 Q60 -300 10 -262 Q-50 -300 -96 -262 Q-140 -300 -196 -284Z" fill="#fff" stroke="${K}" stroke-width="9" stroke-linejoin="round"/><path d="M0 -556 V-690" stroke="${K}" stroke-width="22" stroke-linecap="round"/><path d="M0 -556 V-690" stroke="#ffd23b" stroke-width="9" stroke-linecap="round"/><circle cx="0" cy="-704" r="22" fill="#ffd23b" stroke="${K}" stroke-width="8"/></g>` };
}
// a giant cartoon hand that holds the globe from outside: four fingertips flat against the glass
const fingers = (x, y, f, T, k = 1) => `<g transform="translate(${x},${y}) scale(${f * k},${k})">${[0, 1, 2, 3].map(q => { const len = [230, 290, 280, 210][q], yy = -330 + q * 190; return `<g transform="translate(0,${yy}) rotate(${-8 + q * 6})"><rect x="-420" y="-82" width="${420 + len}" height="164" rx="82" fill="#fbfbf7" stroke="${K}" stroke-width="16"/><ellipse cx="${len - 86}" cy="4" rx="70" ry="60" fill="#ffd9cc" opacity=".9"/><path d="M${len - 250} -40 q14 40 0 80" stroke="${K}" stroke-width="7" fill="none" opacity=".35"/></g>`; }).join('')}</g>`;
const SKYLINE = 'M-300 -700 H1400 V1010 L1080 990 L960 1035 L860 1000 L760 1060 L640 1070 L628 990 L622 905 L566 800 L512 905 L506 990 L500 1080 L330 1080 L170 1000 L60 960 L-300 940Z';
const heap = (x, y, w, h) => `<path d="M${x - w} ${y + 26} Q${x - w * 0.86} ${y - h * 0.5} ${x - w * 0.45} ${y - h * 0.62} Q${x - w * 0.2} ${y - h * 1.12} ${x + w * 0.12} ${y - h * 0.9} Q${x + w * 0.5} ${y - h * 0.9} ${x + w * 0.62} ${y - h * 0.4} Q${x + w * 0.96} ${y - h * 0.3} ${x + w} ${y + 26}Z" fill="#fff" stroke="${K}" stroke-width="9" stroke-linejoin="round"/><path d="M${x - w * 0.7} ${y} Q${x} ${y - h * 0.3} ${x + w * 0.8} ${y + 4}" stroke="#cfe0f2" stroke-width="16" fill="none" stroke-linecap="round"/>`;
const cap = (d, n = 1) => { const [x, y] = d.head, r = d.hr; return `<path d="M${x - r * 0.72} ${y - r * 0.62} Q${x - r * 0.6} ${y - r * 1.2 * n} ${x} ${y - r * 1.22 * n} Q${x + r * 0.62} ${y - r * 1.2 * n} ${x + r * 0.74} ${y - r * 0.6} Q${x + r * 0.4} ${y - r * 0.82} ${x + r * 0.2} ${y - r * 0.66} Q${x} ${y - r * 0.9} ${x - r * 0.24} ${y - r * 0.68} Q${x - r * 0.46} ${y - r * 0.86} ${x - r * 0.72} ${y - r * 0.62}Z" fill="#fff" stroke="${K}" stroke-width="7" stroke-linejoin="round"/>`; };
// the enormous eye at the shop window (panes: x 338-698, y 325-870)
const WINDOW = 'M338 470 A180 150 0 0 1 698 470 V872 H338Z';
function bigEye(t, T) {
  const u = back(prog(t, 0, 0.45)), lid = t < 0.3 ? 0 : Math.max(0, Math.sin(prog((t + 0.2) % 1.6, 0.6, 0.85) * Math.PI)), lx = track([[0.3, 0], [0.6, -34], [1.1, 40], [1.6, 0]], t), y = lerp(1160, 640, u);
  return `<clipPath id="win"><path d="${WINDOW}"/></clipPath><g clip-path="url(#win)"><rect x="330" y="300" width="380" height="580" fill="#f6ece0"/><path d="M300 ${y - 250} Q518 ${y - 420} 740 ${y - 250}" stroke="#d9b9a4" stroke-width="16" fill="none"/><ellipse cx="518" cy="${y}" rx="236" ry="208" fill="#fff" stroke="${K}" stroke-width="12"/><circle cx="${518 + lx}" cy="${y}" r="120" fill="#4f9d6a" stroke="${K}" stroke-width="9"/>${Array.from({ length: 14 }, (_, k) => `<path d="M0 -68 V-108" transform="translate(${518 + lx},${y}) rotate(${k * 25.7})" stroke="#2f6e48" stroke-width="7"/>`).join('')}<circle cx="${518 + lx}" cy="${y}" r="62" fill="${K}"/><circle cx="${540 + lx}" cy="${y - 28}" r="20" fill="#fff"/><circle cx="${496 + lx}" cy="${y + 26}" r="9" fill="#fff"/>
    <path d="M280 ${y - 240} H760 V${y - 214 + 400 * lid} Q518 ${y - 150 + 400 * lid} 280 ${y - 214 + 400 * lid}Z" fill="#f6ece0" stroke="${K}" stroke-width="9"/></g><path d="${WINDOW}" fill="none" stroke="#7a4a2c" stroke-width="16"/><path d="M518 322 V872 M338 484 H698" stroke="#7a4a2c" stroke-width="20"/><path d="M518 470 L390 356 M518 470 L646 356" stroke="#7a4a2c" stroke-width="13"/>`;
}

// ---------- shots
function shot(i, t, T, X) {
  const ch = {}, back0 = [], mid = [], fx = [], over = [], near = []; let cam, bg, screen = '', light = '', shake = 0, soft, order;
  const talk = w => X.talkOf(w, T);
  switch (i) {
    case 0: { // hook: the globe on the table is already swallowing Max; Zoe pulls him back... and it swallows them both
      const g = [770, 1330], r = 215, sh = Math.sin(T * 40) * 3 * prog(t, 0, 1.6);
      back0.push(S.blob(780, GROUND, 190), table(780, 1604), globe(g[0] + sh, g[1], r, T, { stir: 1, glow: 1 }));
      const z = prog(t, SUCK, SUCK + 0.3), z2 = prog(t, SUCK + 0.14, SUCK + 0.44), tug = Math.sin(t * 13) * 7, dx = 40 * ease(prog(t, 0.2, SUCK));
      if (z < 1) ch.M = z > 0 ? { x: lerp(410, g[0], ein(z)), y: lerp(GROUND - 40, g[1] + 20, eout(z)), s: lerp(0.95, 0.05, ease(z)), tilt: 90 + z * 420, pivot: [lerp(410, g[0], ein(z)), lerp(GROUND - 200, g[1], eout(z))], pose: POS.fall, fx: R.FACES.panic, talk: 0 }
        : { x: 372 + dx + tug, pose: { ...POS.shock, torso: 26, head: -14, crouch: 22 }, ik: { l: [g[0] - r + 34, g[1] + 118], r: [g[0] - r + 8, g[1] + 44] }, legIk: { l: [300 + dx * 0.7 + 8 * Math.sin(t * 30), GROUND], r: [400 + dx * 0.7 + 8 * Math.sin(t * 30 + 2), GROUND] }, toe: { l: -14, r: -14 }, fx: faceAt([[0, 'shock'], [0.9, 'panic']], t), look: [0.9, -0.3], hairLag: 34, sweat: 1 };
      if (z2 < 1) ch.Z = z2 > 0 ? { x: lerp(190, g[0], ein(z2)), y: lerp(GROUND - 50, g[1] + 20, eout(z2)), s: lerp(0.95, 0.05, ease(z2)), tilt: 80 + z2 * 500, pivot: [lerp(190, g[0], ein(z2)), lerp(GROUND - 200, g[1], eout(z2))], pose: POS.fall, fx: R.FACES.shock, talk: 0 }
        : { ...A.pull({ t, x: 150 + dx, y: GROUND - 10, s: 0.95, face: 1, hands: [[318 + dx + tug, GROUND - 226], [346 + dx + tug, GROUND - 196]], effort: 1 }), fx: faceAt([[0, 'worry'], [0.8, 'angry'], [1.5, 'panic']], t), look: [0.8, -0.2], hairLag: 20, tears: 0 };
      order = ['M', 'Z']; // spiral wind of snow going in
      for (let k = 0; k < 26; k++) { const u = (t * 0.9 + hash(k)) % 1, a = hash(k + 4) * 6.28 + u * 7, d = 620 * (1 - u) + 30; fx.push(`<circle cx="${(g[0] - 40 + Math.cos(a) * d).toFixed(1)}" cy="${(g[1] + 40 + Math.sin(a) * d * 0.6).toFixed(1)}" r="${(11 * (1 - u) + 3).toFixed(1)}" fill="#fff" stroke="${K}" stroke-width="2.5" opacity="${clamp(u * 5)}"/>`); }
      for (let k = 0; k < 4; k++) { const u = (t * 1.1 + k / 4) % 1, d = 560 * (1 - u) + 200, a = k * 1.4 + t * 2; fx.push(`<path d="M${g[0] + Math.cos(a) * d} ${g[1] + Math.sin(a) * d * 0.6} A${d} ${d * 0.6} 0 0 1 ${g[0] + Math.cos(a + 0.9) * d} ${g[1] + Math.sin(a + 0.9) * d * 0.6}" stroke="#e8f6ff" stroke-width="12" fill="none" stroke-linecap="round" opacity="${0.7 * Math.sin(u * Math.PI)}"/>`); }
      fx.push(S.lines(g[0], g[1], prog(t, SUCK + 0.42, SUCK + 0.75), 220, 420, 14, '#fff'));
      cam = { z: track([[0, 1.02], [SUCK, 1.12], [2.6, 1.5]], t), c: track([[0, [540, 1170]], [SUCK, [580, 1190]], [2.6, [740, 1330]]], t) }; break;
    }
    case 1: { // they land in the snow of the village: two puffs, two heads
      bg = 'snow_village'; back0.push(dome(0.55)); soft = 0;
      const mk = (x, y, t0, f, r0) => { const u = prog(t, t0 - 0.42, t0), s = t - t0, up = back(prog(s, 0.22, 0.6)), hid = s > 0 && s < 0.22;
        if (s < 0) return { x: x + (1 - u) * 60 * f, y: lerp(-300, y, ein(u)), pose: POS.fall, fx: R.FACES.panic, tilt: (1 - u) * r0, pivot: [x, lerp(-300, y, ein(u)) - 200], look: [0, 0.8] };
        return hid ? null : { x, clipY: GROUND + 40, y: lerp(y + 330, y + 26, up), pose: poseAt([[0, 'cheer'], [0.55, 'stand'], [0.9, 'explain']], s), fx: faceAt([[0, 'shock'], [1.05, 'grin']], s), look: [track([[0.4, -0.9], [0.8, 0.9], [1.2, 0.2]], s), -0.5], hands: { l: 'open', r: 'open' }, shadow: false, after: d => cap(d, 1 - 0.25 * prog(s, 0.8, 1.1)) }; };
      const m = mk(690, GROUND, LAND1, 1, 260), z = mk(330, GROUND - 10, LAND1 + 0.16, -1, -300); if (m) ch.M = { ...m, face: -1 }; if (z) ch.Z = z;
      for (const [x, t0, q] of [[690, LAND1, 0], [330, LAND1 + 0.16, 7]]) if (t > t0) { fx.push(`<path d="M${x - 170} ${GROUND + 56} Q${x - 150} ${GROUND - 20 - 30 * ring(t - t0)} ${x - 60} ${GROUND - 14} Q${x} ${GROUND - 60 - 50 * ring(t - t0)} ${x + 70} ${GROUND - 14} Q${x + 150} ${GROUND - 20} ${x + 170} ${GROUND + 56} Q${x} ${GROUND + 84} ${x - 170} ${GROUND + 56}Z" fill="#fff"/><path d="M${x - 170} ${GROUND + 56} Q${x - 150} ${GROUND - 20 - 30 * ring(t - t0)} ${x - 60} ${GROUND - 14} Q${x} ${GROUND - 60 - 50 * ring(t - t0)} ${x + 70} ${GROUND - 14} Q${x + 150} ${GROUND - 20} ${x + 170} ${GROUND + 56}" fill="none" stroke="${K}" stroke-width="8" stroke-linecap="round"/>`, S.puff(x, GROUND, prog(t, t0, t0 + 0.8), 170, 12)); }
      screen = flakes(T, 60); shake = 0.7 * Math.exp(-Math.max(0, t - LAND1) * 6) * (t > LAND1);
      cam = { z: track([[0, 0.92], [LAND1, 1.0], [2.1, 1.12]], t), c: track([[0, [540, 900]], [LAND1, [530, 1180]], [2.1, [520, 1290]]], t) }; break;
    }
    case 2: { // sugar snow: Zoe catches flakes with her tongue, Max bites a snowball
      bg = 'snow_village'; back0.push(dome(0.4)); soft = 0.3; mid.push(snowman(880, GROUND - 40, 1.05, T), S.blob(880, GROUND - 40, 110));
      const say = talk('Z') > 0.02, tg = say || t < 0.12 ? 0 : clamp(eout(prog(t, 1.62, 1.85)));
      ch.Z = { x: 300, s: 1.02, pose: gest(poseAt([[0, 'explain'], [1.55, 'look_up']], t), talk('Z') * 0.5, T, 'la'), fx: faceAt([[0, 'grin'], [1.55, 'laugh']], t), look: [0.1, tg ? -1 : 0], tongue: tg, sparkle: 1, hands: { l: 'open', r: 'open' }, after: d => cap(d, 0.72) };
      const bite = prog(t, 1.15, 1.3) - prog(t, 1.32, 1.5), hx = lerp(700, 640, bite), hy = lerp(GROUND - 235, GROUND - 330, bite);
      ch.M = { x: 610, s: 1.0, face: 1, pose: POS.stand, ik: { r: [hx + 22, hy], l: [hx - 34, hy + 12] }, fx: faceAt([[0, 'curious'], [1.1, 'grin'], [1.45, 'dreamy']], t), look: [0.3, 0.6 - 0.6 * prog(t, 1.4, 1.6)], puff: prog(t, 1.3, 1.4) - prog(t, 2.0, 2.2), hands: { l: 'open', r: 'open' }, sparkle: t > 1.5 ? 1 : 0,
        after: d => `<g transform="translate(${(d.lhand[0] + d.rhand[0]) / 2},${(d.lhand[1] + d.rhand[1]) / 2 - 22})"><circle r="44" fill="#fff" stroke="${K}" stroke-width="7"/>${t > 1.28 ? `<path d="M-46 -14 a18 18 0 0 0 26 8 a18 18 0 0 0 18 -18 a18 18 0 0 0 10 -24 L-20 -60 L-60 -40Z" fill="#dfeefc" stroke="${K}" stroke-width="6" stroke-linejoin="round"/>` : ''}${S.sparkles(0, 0, (T * 0.9) % 1, 5, 80)}</g>` };
      for (let k = 0; k < 11; k++) { const u = (t * 0.5 + hash(k)) % 1, x = 90 + 520 * hash(k * 3 + 1) + Math.sin(t * 3 + k) * 20, y = lerp(800, 1290, u); over.push(`<g transform="translate(${x},${y}) rotate(${t * 60 + k * 40}) scale(${0.9 + 0.5 * hash(k)})"><path d="M0 -20 V20 M-17 -10 L17 10 M-17 10 L17 -10" stroke="${K}" stroke-width="11" stroke-linecap="round"/><path d="M0 -20 V20 M-17 -10 L17 10 M-17 10 L17 -10" stroke="#fff" stroke-width="5.5" stroke-linecap="round"/></g>`); }
      screen = flakes(T, 50); cam = { z: track([[0, 1.14], [2.5, 1.24]], t), c: track([[0, [520, 1330]], [2.5, [500, 1330]]], t) }; break;
    }
    case 3: { // the sleigh: down the hill, over a bump, scarves flying
      const v = 900, h = x => GROUND - 60 + 46 * Math.sin(x / 330) + 0.10 * (x % 1), wx = v * t + 300, sx = 500, slope = (h(wx + 60) - h(wx - 60)) / 120;
      const jmp = Math.sin(prog(t, 0.95, 1.6) * Math.PI) * 190, y = h(wx) - jmp - 74, rot = (Math.atan(slope) * 180) / Math.PI * (jmp > 4 ? 0.3 : 1) + (t < 1.28 ? -1 : 1) * 14 * Math.sin(prog(t, 0.95, 1.6) * Math.PI), sq = ring(t - 1.6);
      const w = 1.45, bx = -70 - 260 - t * 120; bg = `<image href="${image('snow_village_wide')}" x="${bx}" y="-700" width="${1220 * w}" height="${2168 * w}" preserveAspectRatio="none"/>`;
      const P = [...Array(28)].map((_, k) => [k * 60 - 260, h(wx + k * 60 - 260 - sx)]); const hill = `M-300 2300 L${P.map(p => p.map(q => q.toFixed(1)).join(' ')).join(' L')} L1500 2300Z`;
      for (let k = 0; k < 7; k++) { const x = ((k * 330 + 200 - v * 0.75 * t) % 2310 + 2310) % 2310 - 400; back0.push(pine(x, h(wx + x - sx) - 10, 1.0 + 0.3 * hash(k))); }
      back0.push(`<path d="${hill}" fill="#f3f8ff" stroke="${K}" stroke-width="9"/>`, ...[...Array(12)].map((_, k) => { const x = ((k * 170 - v * t) % 2040 + 2040) % 2040 - 400; return `<path d="M${x} ${h(wx + x - sx) + 60 + 60 * hash(k)} h${90 + 60 * hash(k + 2)}" stroke="#cfe0f2" stroke-width="14" stroke-linecap="round"/>`; }));
      const seat = (d, up) => { const a = (rot * Math.PI) / 180; return [sx + d * Math.cos(a) + up * Math.sin(a), y + d * Math.sin(a) - up * Math.cos(a)]; };
      const cm = { shadow: false, wind: 1, hairLag: 30 + 10 * Math.sin(T * 20) };
      ch.Z = { ...A.sit({ t, seat: seat(-96, 22 + 40 * jmp / 190), s: 0.86, face: 1, lean: -10 - rot * 0.3, feet: { l: [110, 40], r: [128, 30] } }), ...cm, pose: A.base({ torso: -8, la: [-140, -20], ra: [140, 20] }), hands: { l: 'open', r: 'open' }, fx: R.FACES.laugh, look: [0.7, -0.2] };
      ch.M = { ...A.sit({ t, seat: seat(66, 22 + 24 * jmp / 190), s: 0.86, face: 1, lean: -8, feet: { l: [108, 34], r: [130, 26] } }), ...cm, ik: { l: seat(196, 60), r: seat(206, 70) }, grip: { l: { ang: 20 }, r: { ang: 20 } }, fx: faceAt([[0, 'grin'], [0.95, 'shock'], [1.62, 'laugh']], t), look: [0.8, 0] };
      back0.push(S.curve([seat(188, -20), seat(210, 40), seat(204, 66)], 8, '#e8c98a')); mid.push(sled(sx, y, 1, rot)); order = ['Z', 'M'];
      if (jmp < 6) for (let k = 0; k < 8; k++) { const u = (t * 3 + hash(k)) % 1; fx.push(`<circle cx="${sx - 170 - 260 * u}" cy="${h(wx - 170 - 260 * u) - 90 * Math.sin(u * 2.6) * (0.5 + hash(k + 3))}" r="${26 * (1 - u) + 8}" fill="#fff" stroke="${K}" stroke-width="4"/>`); }
      fx.push(S.puff(sx, h(wx), prog(t, 1.6, 2.2), 230, 12)); screen = flakes(T, 55, -900, 1.4);
      shake = 0.5 * Math.exp(-Math.max(0, t - 1.6) * 7) * (t > 1.6); cam = { z: track([[0, 0.98], [1.0, 1.02], [2.3, 1.08]], t), c: [540, 1130 - 0.35 * jmp] }; break;
    }
    case 4: { // BONK: flat against the glass, seen from outside; then a slow squeaky slide down
      bg = 'snow_village'; soft = 1; const s = t - BONK, slip = 120 * ein(prog(t, 1.35, 2.3)), hit = s > 0, z = hit ? 1 : lerp(0.5, 1, ein(prog(t, 0, BONK))), q = ring(s, 24, 7);
      ch.Z = { x: 270, y: lerp(1830, 1900, z) + (hit ? slip * 0.5 : 0), s: 1.72 * z, shadow: false, face: 1, pose: POS.stand, ik: hit ? { l: [100, 1180 + slip * 0.5], r: [430, 1210 + slip * 0.5] } : undefined, hands: { l: 'open', r: 'open' }, fx: faceAt([[0, 'panic'], [BONK, 'shock'], [0.9, 'curious']], t), look: [track([[0.5, 0], [0.9, 0.8]], t), track([[0.5, 0], [1.0, -0.6]], t)], squash: 0.35 * q, front: 0 };
      ch.M = { x: 720, y: lerp(1830, 1960, z) + slip, s: 1.98 * z, shadow: false, face: -1, pose: { ...POS.stand, head: hit ? 9 : 0 }, ik: hit ? { l: [470, 1120 + slip], r: [975, 1080 + slip * 1.1] } : { l: [470, 1100], r: [975, 1060] }, hands: { l: 'open', r: 'open' }, fx: faceAt([[0, 'panic'], [BONK, 'sheepish']], t), look: [0, 0.1], squash: 0.45 * q, dizzy: s > 0.05 && s < 0.42 ? 1 : 0,
        after: d => hit ? `<ellipse cx="${d.head[0] + 70}" cy="${d.head[1] + 60}" rx="92" ry="70" fill="#ffe9dd" stroke="${K}" stroke-width="7" opacity=".96"/><path d="M${d.head[0] + 30} ${d.head[1] + 22} q46 -22 92 6" stroke="#fff" stroke-width="9" fill="none" stroke-linecap="round"/>` : '' };
      if (hit) { fx.push(S.lines(690, 1010, prog(t, BONK, BONK + 0.4), 260, 620, 14, '#fff', 16)); // breath on the glass
        const f = bell(t, 0.7, 2.2) * 0.8; fx.push(`<ellipse cx="640" cy="${1210 + slip}" rx="${190 * prog(t, 0.6, 1.2)}" ry="${90 * prog(t, 0.6, 1.2)}" fill="#fff" opacity="${0.45 * f}"/>`); }
      over.push(`<g opacity=".55"><path d="M-40 1500 A900 1100 0 0 1 330 160" stroke="#fff" stroke-width="58" fill="none" stroke-linecap="round"/><path d="M420 90 q40 -26 80 -38" stroke="#fff" stroke-width="50" fill="none" stroke-linecap="round"/><path d="M1010 1700 q90 -160 110 -420" stroke="#fff" stroke-width="26" fill="none" stroke-linecap="round"/></g>`);
      screen = flakes(T, 40); shake = hit ? Math.exp(-s * 8) : 0; cam = { z: hit ? lerp(1.06, 1.0, eout(s * 2)) : 1.0, c: [540, 1010] }; break;
    }
    case 5: { // the whole world tips over: fingers as big as houses close round the sky
      bg = 'snow_village'; soft = 0; const g = back(prog(t, 0.35, 0.8)), up = ease(prog(t, 0.8, 2.6)), rot = 9 * Math.sin(up * 5) * prog(t, 0.8, 1.2);
      back0.push(dome(0.5)); const sl = Math.sin(up * 5 - 0.5) * 120 * prog(t, 0.8, 1.2);
      ch.M = { x: 600 + sl, pose: poseLag([[0, 'think'], [0.5, 'shock'], [1.1, 'fall']], t), fx: faceAt([[0, 'curious'], [0.5, 'shock'], [1.2, 'panic']], t), look: [0.3, -0.9], hands: { l: 'open', r: 'open' }, legIk: { l: [555 + sl, GROUND], r: [650 + sl, GROUND] }, toe: { l: rot * 2, r: rot * 2 }, sweat: 1 };
      ch.Z = { x: 390 + sl * 0.9, pose: poseLag([[0, 'think'], [0.6, 'point_up'], [1.25, 'fall']], t), fx: faceAt([[0, 'curious'], [0.55, 'shock'], [1.2, 'panic']], t), look: [-0.2, -0.9], hands: { r: t < 1.25 ? 'point' : 'open', l: 'open' }, legIk: { l: [345 + sl * 0.9, GROUND - 12], r: [440 + sl * 0.9, GROUND - 12] } };
      over.push(fingers(lerp(-760, -110, g), 700, 1, T, 1.12), fingers(lerp(1840, 1190, g), 760, -1, T, 1.12)); light = `<rect x="-400" y="-500" width="2000" height="2900" fill="#2a3566" opacity="${0.34 * g}" style="mix-blend-mode:multiply"/>`;
      screen = flakes(T, 70, 260 * Math.sin(up * 5)); cam = { z: track([[0, 1.0], [0.5, 0.94], [2.7, 0.96]], t), c: [540, 1000 + 60 * Math.sin(up * 4)], rot, free: 1 }; cam.z = Math.max(cam.z, 1.06); shake = 0.5 * bell(t, 0.35, 0.8); break;
    }
    case 6: { // his face fills the sky
      bg = 'snow_village'; soft = 0; const u = back(prog(t, 0.0, 0.5)), sk = prog(t, 2.35, 2.9), tk = talk('G');
      const gy = lerp(2200, 1768, u) + 30 * Math.sin(T * 2.2), big = X.actor('G', { x: 545 + 40 * Math.sin(T * 1.3), y: gy, s: 2.95, sx: 1.08, face: -1, shadow: 0, pose: gest({ ...POS.stand, head: Math.sin(T * 2) * 4 }, tk * 0.4, T, null), fx: faceAt([[0, 'curious'], [0.7, 'grin'], [2.2, 'laugh']], t), look: [Math.sin(T * 1.6) * 0.3, 0.75], sparkle: 0.4 }, T);
      back0.push(dome(0.62), `<clipPath id="skyl"><path d="${SKYLINE}"/></clipPath><g clip-path="url(#skyl)">${big.svg}<path d="${SKYLINE}" fill="#8fd0ff" opacity=".16"/></g>`, `<path d="M-150 1000 A760 900 0 0 1 340 40" stroke="#fff" stroke-width="46" fill="none" stroke-linecap="round" opacity=".5"/><path d="M900 120 q110 110 150 250" stroke="#fff" stroke-width="22" fill="none" stroke-linecap="round" opacity=".4"/>`);
      const sl = sk * 90 * Math.sin(t * 26);
      ch.M = { x: 640 + sl, face: -1, s: 0.8, pose: poseLag([[0, 'shock'], [1.2, 'explain'], [2.35, 'fall']], t), fx: faceAt([[0, 'shock'], [1.1, 'panic']], t), look: [0, -1], hands: { l: 'open', r: 'open' }, sweat: 1 };
      ch.Z = { x: 440 + sl, s: 0.8, pose: poseLag([[0, 'shock'], [0.9, 'cheer'], [2.35, 'fall']], t), fx: faceAt([[0, 'shock'], [0.9, 'worry'], [2.2, 'panic']], t), look: [0.1, -1], hands: { l: 'open', r: 'open' } };
      over.push(fingers(-150, 760, 1, T, 1.0), fingers(1230, 800, -1, T, 1.0)); screen = flakes(T, 60, 500 * sk);
      cam = { z: track([[0, 1.02], [3.0, 1.1]], t), c: [540 + sl * 0.5, 1010], rot: 7 * sk * Math.sin(t * 26), free: 1 }; cam.z += 0.12 * sk; shake = sk; break;
    }
    case 7: { // SHAKE: they hang on to the clock like two flags
      const a = Math.sin(t * 11), rot = 20 * a, ang = 1.35 + 0.55 * Math.sin(t * 11 - 0.6), tw = tower(560, 1010, 0.92, ang, T);
      bg = `<image href="${image('snow_village_close')}" x="-400" y="-1150" width="2000" height="3560" preserveAspectRatio="none"/>`; mid.push(tw.svg);
      const swing = -rot * 2.2 + 40 * Math.sin(t * 11 - 1), hang = (p, s, tl, side, o) => ({ x: p[0] - side * 150 * s, y: p[1] + 400 * s, s, shadow: false, tilt: tl, pivot: p, ik: { [side > 0 ? 'r' : 'l']: p }, grip: { [side > 0 ? 'r' : 'l']: { ang: 90 } }, hands: { l: 'open', r: 'open' }, hairLag: tl * 0.4, ...o });
      ch.M = hang(tw.tip, 0.86, swing - 30, -1, { pose: { ...POS.fall, ll: [-20 + 24 * a, 30], rl: [24 + 24 * a, 20] }, fx: faceAt([[0, 'panic'], [1.6, 'shock']], t), look: [0, -0.6], front: 1 });
      ch.Z = hang([560, tw.spire[1] + 40], 0.86, 58 - rot * 1.6 + 16 * Math.sin(t * 22), 1, { pose: { ...POS.fall, ll: [-20 - 24 * a, 30], rl: [24 - 24 * a, 20] }, fx: faceAt([[0, 'shock'], [0.5, 'angry'], [1.6, 'panic']], t), look: [0.3, 0.4], front: 1 });
      screen = flakes(T, 150, 0, 1, 1); cam = { z: 1.02, c: [560 + 80 * a, 880 + 50 * Math.cos(t * 22)], rot, free: 1 }; cam.z = 1.12; shake = 0.8; break;
    }
    case 8: { // the bottom of the globe comes off: POP, and out they come with all the snow
      bg = 'toy_shop'; const gx = 672, gy = 1262, u = (t0) => prog(t, POP + t0, OUT + t0), fall = (to, t0, f, r0) => { const q = u(t0), s = t - OUT - t0; if (t < POP + t0) return null;
        if (s < 0) { const p = arc([gx - 20, gy + 170], to, 150, q); return { x: p[0], y: p[1], s: lerp(0.12, 0.95, ease(q)), tilt: f * (1 - q) * 420, pivot: [p[0], p[1] - 200], pose: POS.fall, fx: R.FACES.panic, shadow: false }; }
        return { x: to[0], y: to[1], squash: 0.5 * ring(s), pose: poseAt([[0, 'sitfall'], [1.35, 'sheepish']], s), fx: faceAt([[0, 'shock'], [0.75, 'grin']], s), look: [0.7, -0.7], hands: { l: 'open', r: 'open' }, dizzy: s < 0.7 ? 1 : 0, shadow: false, after: d => cap(d, 0.75) }; };
      const h = eout(prog(t, OUT - 0.05, OUT + 0.4)); if (h > 0) back0.push(S.blob(330, GROUND + 10, 330), heap(330, GROUND + 26, 330 * h, 190 * h));
      const m = fall([430, GROUND - 40], 0, 1), z = fall([210, GROUND - 60], 0.12, -1); if (m) ch.M = m; if (z) ch.Z = z;
      if (h > 0) fx.push(`<path d="M${30} ${GROUND + 80} Q60 ${GROUND - 20} 190 ${GROUND + 4} Q330 ${GROUND - 40} 440 ${GROUND + 6} Q600 ${GROUND - 10} 650 ${GROUND + 80} Q330 ${GROUND + 136} 30 ${GROUND + 80}Z" fill="#fff" stroke="${K}" stroke-width="8" stroke-linejoin="round" opacity="${h}"/><path d="M110 ${GROUND + 84} Q330 ${GROUND + 112} 570 ${GROUND + 82}" stroke="#cfe0f2" stroke-width="14" fill="none" stroke-linecap="round" opacity="${h}"/>`, S.puff(330, GROUND, prog(t, OUT, OUT + 0.9), 300, 14));
      ch.G = { x: 890, front: 0, pose: { ...poseLag([[0, 'stand'], [0.35, 'shock'], [1.6, 'stand']], t), torso: 6 }, fx: faceAt([[0, 'curious'], [0.3, 'shock'], [1.7, 'sheepish']], t), look: [-0.8, 0.5], ik: { l: [gx + 16, gy + 142], r: [gx + 128, gy + 62] }, hands: { l: 'open', r: 'open' },
        mid: globe(gx, gy, 138, T, { tilt: 180 + 8 * Math.sin(T * 9) * Math.exp(-t * 2), stir: 0.2, open: 1 }) };
      if (t > POP) for (let k = 0; k < 30; k++) { const q = prog(t, POP + k * 0.02, POP + 0.5 + k * 0.03); if (q > 0 && q < 1) { const p = arc([gx - 10, gy + 130], [330 + 300 * (hash(k) - 0.5), GROUND], 160 * hash(k + 3), q); fx.push(`<circle cx="${p[0]}" cy="${p[1]}" r="${10 + 22 * hash(k + 6)}" fill="#fff" stroke="${K}" stroke-width="4"/>`); } }
      cam = { z: track([[0, 1.12], [0.55, 1.0], [3.3, 1.1]], t), c: track([[0, [640, 1200]], [0.6, [540, 1260]], [3.3, [560, 1270]]], t) }; shake = 0.7 * Math.exp(-Math.max(0, t - OUT) * 7) * (t > OUT); break;
    }
    case 9: { // everybody laughs... and somebody much bigger looks in at the window
      bg = 'toy_shop'; const e = t - EYE; if (e > 0) back0.push(bigEye(e, T)); back0.push(S.blob(780, GROUND, 170));
      const turn = t > EYE + 0.3;
      ch.M = { x: 430, pose: turn ? poseAt([[0, 'talk'], [EYE + 0.3, 'shock']], t) : gest(poseLag([[0, 'cheer'], [0.4, 'talk']], t), talk('M'), T, 'la'), fx: faceAt([[0, 'laugh'], [EYE + 0.3, 'shock'], [EYE + 0.9, 'panic']], t), look: turn ? [0.2, -0.95] : [0, 0], hands: { l: 'open', r: turn ? 'open' : 'mitt' }, sweat: turn };
      ch.Z = { x: 200, pose: turn ? poseAt([[0, 'cheer'], [EYE + 0.38, 'hands_head']], t) : poseLag([[0, 'laugh' in POS ? 'laugh' : 'cheer'], [0.5, 'hips']], t), fx: faceAt([[0, 'laugh'], [EYE + 0.35, 'shock']], t), look: turn ? [0.4, -0.95] : [0.6, -0.1] };
      ch.G = { x: 850, pose: turn ? poseAt([[0, 'belly'], [EYE + 0.42, 'shock']], t) : poseAt([[0, 'belly']], t), fx: faceAt([[0, 'laugh'], [EYE + 0.42, 'panic']], t), look: turn ? [-0.5, -0.95] : [-0.6, 0.1], hands: { l: 'open', r: 'open' } };
      const sn = prog(t, EYE - 0.3, EYE + 0.6); screen = `<g opacity="${sn}">${flakes(T, 80, 300 * prog(t, 3.2, 3.8), 1.3)}</g>`; const sk = prog(t, 3.25, 3.8);
      light = e > 0 ? `<rect x="-300" y="-300" width="1700" height="2600" fill="#33407a" opacity="${0.26 * prog(e, 0, 0.3)}" style="mix-blend-mode:multiply"/>` : '';
      cam = { z: track([[0, 1.12], [EYE, 1.08], [EYE + 0.55, 1.0], [3.8, 1.04]], t) + 0.16 * sk, c: track([[0, [520, 1187]], [EYE, [520, 1155]], [EYE + 0.55, [530, 1020]], [3.8, [530, 1010]]], t), rot: 9 * sk * Math.sin(t * 30), free: sk > 0 }; shake = sk; break;
    }
  }
  return { cam, bg, ch, back: back0, mid, fx, over, near, screen, light, shake, soft, order };
}
module.exports = S.stage({ DUR, OFF, STY, HOME, GROUND, SEED: { M: 1.3, Z: 2.1, G: 0.4 }, bg: 'toy_shop', hi: /INSIDE|globe/, rows: [3, 5], hookY: 230, shot,
  defs: DOME + `<radialGradient id="halo"><stop offset=".45" stop-color="#dff3ff" stop-opacity=".85"/><stop offset=".7" stop-color="#bfe6ff" stop-opacity=".3"/><stop offset="1" stop-color="#bfe6ff" stop-opacity="0"/></radialGradient>` });
