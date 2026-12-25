// "What if you could walk on WALLS?" Sticky shoes with batteries. On the wall the camera rolls and the STREET becomes a wall;
// a window cleaner on his ropes gets an ice cream on the helmet... and catches both kids when the batteries die.
// Two frames of reference: the street (as usual) and the wall (x = height over the street, y = 1740 is the wall).
const S = require('../../lib/stage.js');
const A = require('../../lib/interact.js');
const O = require('../../lib/outfits.js');
const P = require('../../lib/pets.js');
const { K, clamp, ease, eout, ein, back, lerp, L2, prog, bell, hash, ring, track, arc, POS, poseLag, poseAt, faceAt, gest, R } = S;
const DUR = [2.6, 2.35, 3.0, 2.45, 2.5, 2.75, 2.6, 2.9, 2.75, 3.3];
const OFF = [0.12, 0.2, 1.0, 0.3, 0.25, 0.25, 0.3, 0.75, 0.3, 0.75];
const GROUND = 1740, WX = 800, PIV = [400, 1340];
const UP = { tilt: -90, pivot: PIV, shadow: false }; // somebody on the wall, seen from the street
const SIDE = { tilt: 90, pivot: PIV, shadow: false }; // somebody upright in the street's world, seen from the wall
const toWall = svg => `<g transform="rotate(90 ${PIV})">${svg}</g>`;
const toStreet = svg => `<g transform="rotate(-90 ${PIV})">${svg}</g>`;
const W2S = p => [p[1] - 940, 1740 - p[0]];
// ---------- the shoes: st.on (light), st.batt (0..1 bars), st.sock (they took them off)
function shoe(f, i, st) {
  if (st.sock) return `<g transform="scale(${f},1)"><path d="M-14 -20 H16 V-8 H30 Q42 -6 42 4 V9 H-14Z" fill="#f2efe4" stroke="${K}" stroke-width="5" stroke-linejoin="round"/><path d="M-13 -12 H15" stroke="${i ? '#ff7f8f' : '#4fb3ff'}" stroke-width="6"/></g>`;
  const on = st.on ?? 1, b = st.batt ?? 1, c = on <= 0 ? '#6d7686' : b > 0.55 ? '#2ff0c8' : b > 0.3 ? '#ffc93b' : '#ff4a4a', n = Math.ceil(b * 4 - 0.01);
  return `<g transform="scale(${f},1)">${on > 0 ? `<ellipse cx="8" cy="12" rx="62" ry="22" fill="${c}" opacity="${0.35 * on}"/>` : ''}
    <path d="M-28 -34 Q-32 -10 -30 2 H48 Q50 -18 28 -22 L10 -36Z" fill="${st.shoec || '#33447a'}" stroke="${K}" stroke-width="6" stroke-linejoin="round"/><path d="M12 -34 L30 -20 M2 -30 L20 -14" stroke="#fff" stroke-width="5" stroke-linecap="round"/>
    <rect x="-35" y="-3" width="88" height="15" rx="7.5" fill="${c}" stroke="${K}" stroke-width="5"/><path d="M-26 1.500 H44" stroke="#fff" stroke-width="3" opacity="${0.75 * on}" stroke-linecap="round"/>
    <rect x="-25" y="-23" width="26" height="14" rx="3" fill="#141a2c" stroke="${K}" stroke-width="2.500"/>${[0, 1, 2, 3].map(k => `<rect x="${-22.5 + k * 5.6}" y="-20" width="4" height="8" fill="${k < n && on > 0 ? c : '#3a4157'}"/>`).join('')}</g>`;
}
const STY = { Z: { shirt: '#7c5cff', hair: 'pony', shoe }, M: { shirt: '#ff8a1f', shoe }, G: { ...O.JOBS.window_cleaner.style, shoe: (f, i, st) => (st.sticky ? shoe(f, i, { ...st, shoec: '#d9442f' }) : `<g transform="scale(${f},1)"><path d="M-22 -34 Q-24 -6 -24 9 H40 Q42 -12 18 -16 L14 -34Z" fill="#7a5230" stroke="${K}" stroke-width="6" stroke-linejoin="round"/><path d="M-26 9 H42" stroke="${K}" stroke-width="9" stroke-linecap="round"/></g>`) } };
const HOME = { M: { x: 560, y: GROUND, s: 0.95, face: 1 }, Z: { x: 260, y: GROUND, s: 0.95, face: 1 }, G: { x: 600, y: GROUND, s: 1.05, face: 1 } };
const DEFS = `<linearGradient id="fac" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#f3cf96"/><stop offset=".5" stop-color="#e9bd83"/><stop offset="1" stop-color="#d9a56f"/></linearGradient>
  <linearGradient id="gls" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#a9e2ff"/><stop offset=".55" stop-color="#5fb0e6"/><stop offset="1" stop-color="#3f86c4"/></linearGradient>
  <linearGradient id="aw" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".28"/></linearGradient>`;
// ---------- the street and the house on the right (street frame)
const FL = Array.from({ length: 9 }, (_, k) => 1740 - 470 - k * 430); // floor lines
function win(x, y, k, open) {
  const w = 200, h = 262, cur = ['#ff9d7a', '#ffe08a', '#b7e3a1', '#e6b3ff'][k % 4];
  return `<rect x="${x - 16}" y="${y - 16}" width="${w + 32}" height="${h + 32}" rx="6" fill="#fff6e2"/><rect x="${x}" y="${y}" width="${w}" height="${h}" fill="url(#gls)"/>
    <path d="M${x} ${y} h70 q-8 130 -50 ${h} h-20z M${x + w} ${y} h-70 q8 130 50 ${h} h20z" fill="${cur}" opacity=".85"/><path d="M${x + 34} ${y + h} L${x + 124} ${y} h34 L${x + 68} ${y + h}Z" fill="#fff" opacity=".22"/>
    <path d="M${x + w / 2} ${y} v${h} M${x} ${y + h * 0.42} h${w}" stroke="#fff6e2" stroke-width="10"/><rect x="${x - 26}" y="${y + h + 12}" width="${w + 52}" height="20" rx="4" fill="#fffaf0"/><rect x="${x - 26}" y="${y + h + 32}" width="${w + 52}" height="9" fill="#a9764a" opacity=".5"/>
    ${k % 3 === 0 ? `<rect x="${x + 4}" y="${y + h - 22}" width="${w - 8}" height="38" rx="6" fill="#c8603c"/>${[0, 1, 2, 3, 4, 5].map(q => `<circle cx="${x + 20 + q * 32}" cy="${y + h - 34 - 12 * hash(q + k)}" r="${20 + 5 * hash(q)}" fill="${q % 2 ? '#5fae4a' : '#7cc75c'}"/><circle cx="${x + 24 + q * 32}" cy="${y + h - 44 - 12 * hash(q + k)}" r="8" fill="${['#ff6b8a', '#fff', '#ffd23b'][q % 3]}"/>`).join('')}` : ''}`;
}
const HOUSE = (() => {
  let o = `<rect x="846" y="-2600" width="1900" height="4340" fill="url(#fac)"/>`;
  for (let k = 0; k < 46; k++) { const x = 880 + hash(k) * 1100, y = 1700 - hash(k + 60) * 3300; o += `<path d="M${x} ${y} h46 M${x + 24} ${y + 16} h46 M${x - 6} ${y + 32} h42" stroke="#c98f5a" stroke-width="7" stroke-linecap="round" opacity=".45"/>`; }
  for (let y = 1740, k = 0; y > -2200; y -= 72, k++) o += `<rect x="846" y="${y - 66}" width="${k % 2 ? 54 : 84}" height="62" rx="5" fill="#fbe3b8"/><path d="M846 ${y - 4} h${k % 2 ? 54 : 84}" stroke="#c98f5a" stroke-width="5" opacity=".5"/>`;
  // the side they walk on, seen a little from its edge
  o += `<path d="M762 -2600 H848 V1740 H762Z" fill="#ffeec8"/><path d="M762 -2600 H774 V1740 H762Z" fill="#e8c48e"/>`;
  for (let y = 1740, k = 0; y > -2200; y -= 58, k++) o += `<path d="M774 ${y + 8} L848 ${y}" stroke="#dcb27a" stroke-width="5"/><path d="M${k % 2 ? 800 : 822} ${y + 4} L${k % 2 ? 800 : 822} ${y - 54}" stroke="#dcb27a" stroke-width="4"/>`;
  o += `<path d="M848 -2600 V1740" stroke="#b9824c" stroke-width="7" opacity=".7"/><path d="M762 -2600 V1740" stroke="${K}" stroke-width="6" opacity=".55"/>`;
  FL.forEach((y, k) => { o += `<rect x="762" y="${y - 14}" width="2000" height="30" fill="#fff6e2"/><rect x="762" y="${y + 16}" width="2000" height="12" fill="#a9764a" opacity=".45"/>`; if (k < 8) for (let q = 0; q < 3; q++) o += win(960 + q * 330, y - 366, k * 3 + q); });
  o += `<path d="M912 1740 V-2600" stroke="#8d9aa8" stroke-width="20"/><path d="M906 1740 V-2600" stroke="#c4ced8" stroke-width="6"/>${FL.map(y => `<rect x="894" y="${y + 60}" width="36" height="16" rx="4" fill="#74808e"/>`).join('')}`;
  // the bakery
  o += `<rect x="960" y="1330" width="420" height="330" rx="8" fill="#7a4a34"/><rect x="980" y="1350" width="380" height="250" fill="url(#gls)"/><rect x="980" y="1560" width="380" height="40" fill="#c78a55"/>${[0, 1, 2, 3, 4].map(q => `<path d="M${1000 + q * 74} 1562 q30 -${44 + 16 * (q % 2)} 60 0z" fill="#d98a3d" stroke="#8a4c1c" stroke-width="5"/>`).join('')}<path d="M1010 1600 L1130 1350 h50 L1060 1600Z" fill="#fff" opacity=".22"/>`;
  for (let q = 0; q < 8; q++) o += `<path d="M${930 + q * 60} 1300 h60 v84 q-30 26 -60 0z" fill="${q % 2 ? '#fff6e8' : '#e5533f'}"/>`;
  return o + `<rect x="930" y="1300" width="480" height="100" fill="url(#aw)"/>`;
})();
const PAVE = `<rect x="-1400" y="1712" width="4200" height="126" fill="#cfd3d8"/><rect x="-1400" y="1712" width="4200" height="10" fill="#aab2bb"/>${Array.from({ length: 34 }, (_, k) => `<path d="M${-1400 + k * 124} 1722 l-22 116" stroke="#aab2bb" stroke-width="5"/>`).join('')}<rect x="-1400" y="1838" width="4200" height="26" fill="#8f99a5"/><path d="M700 1740 H2600 V1756 H690Z" fill="#6d7686" opacity=".45"/>`;
const STREET = `<image href="${S.image('tall_street_wide')}" x="-850" y="-1779" width="2484" height="4416" preserveAspectRatio="none"/><rect x="-1400" y="1864" width="4200" height="1500" fill="#6f7a92"/>${Array.from({ length: 14 }, (_, k) => `<rect x="${-1400 + k * 300}" y="2110" width="160" height="22" rx="6" fill="#f4f1e2" opacity=".8"/>`).join('')}`;
const car = (x, col = '#ff5a4e') => `<g transform="translate(${x},2060)"><ellipse cx="0" cy="8" rx="240" ry="20" fill="#1a2140" opacity=".3"/><path d="M-226 -20 V-78 Q-222 -104 -180 -108 L-130 -116 L-84 -182 Q-74 -194 -56 -194 H64 Q84 -194 96 -180 L142 -116 L200 -102 Q226 -96 226 -66 V-20Z" fill="${col}" stroke="${K}" stroke-width="9" stroke-linejoin="round"/><path d="M-106 -118 L-66 -174 H-4 V-118Z M14 -118 V-174 H66 L112 -118Z" fill="#bfeaff" stroke="${K}" stroke-width="7" stroke-linejoin="round"/><path d="M-218 -64 H218" stroke="#fff" stroke-width="7" opacity=".5"/>${[-126, 126].map(q => `<circle cx="${q}" cy="-20" r="44" fill="#2a2f45" stroke="${K}" stroke-width="8"/><g transform="rotate(${x * 1.3} ${q} -20)"><circle cx="${q}" cy="-20" r="20" fill="#dfe6ee"/><path d="M${q - 18} -20 h36 M${q} -38 v36" stroke="#8f99a5" stroke-width="5"/></g>`).join('')}<circle cx="212" cy="-74" r="12" fill="#fff6b0" stroke="${K}" stroke-width="5"/></g>`;
const town = (extra = '') => STREET + PAVE + HOUSE + extra;
const wallBg = (extra = '') => toWall(town(extra));
const wblob = (h, o = 0.26) => `<ellipse cx="${h}" cy="1746" rx="92" ry="15" fill="#5a3a18" opacity="${o}"/>`;
// ---------- small things
const cone = (scoop = 1, lean = 0) => `<g transform="translate(4,-8)"><path d="M-24 -30 L4 46 L30 -30Z" fill="#e3a355" stroke="${K}" stroke-width="6" stroke-linejoin="round"/><path d="M-14 -22 L12 18 M4 -26 L20 0 M22 -24 L-4 18" stroke="#b9752c" stroke-width="4"/>${scoop ? `<g transform="rotate(${lean} 3 -30)"><circle cx="3" cy="-56" r="36" fill="#ff9ec4" stroke="${K}" stroke-width="6"/><path d="M-32 -40 q8 16 18 4 q8 16 18 2 q10 14 32 -6" fill="#ff9ec4" stroke="${K}" stroke-width="6" stroke-linejoin="round"/><circle cx="-10" cy="-68" r="8" fill="#fff" opacity=".8"/></g>` : ''}</g>`;
const scoopAt = (x, y, sq = 0) => `<g transform="translate(${x},${y}) scale(${1 + sq * 0.5},${1 - sq * 0.4})"><circle r="37" fill="#ff9ec4" stroke="${K}" stroke-width="6"/><circle cx="-12" cy="-12" r="8" fill="#fff" opacity=".8"/></g>`;
const splat = (x, y, u) => `<g transform="translate(${x},${y})"><path d="M-62 6 Q-70 -30 -30 -38 Q0 -58 34 -36 Q72 -28 60 8 Q58 ${40 + 26 * u} 44 ${36 + 20 * u} Q34 12 22 14 Q14 ${50 + 44 * u} -2 ${46 + 36 * u} Q-14 14 -28 14 Q-34 ${34 + 20 * u} -46 ${30 + 14 * u} Q-60 24 -62 6Z" fill="#ff9ec4" stroke="${K}" stroke-width="7" stroke-linejoin="round"/><circle cx="-24" cy="-18" r="9" fill="#fff" opacity=".8"/></g>`;
const squeegee = `<path d="M0 26 V-52" stroke="${K}" stroke-width="16" stroke-linecap="round"/><path d="M0 24 V-50" stroke="#ffd23b" stroke-width="7" stroke-linecap="round"/><rect x="-56" y="-72" width="112" height="22" rx="8" fill="#e5533f" stroke="${K}" stroke-width="6"/><rect x="-56" y="-80" width="112" height="9" rx="4" fill="#33323a"/>`;
const ropes = (x, y, bend = 0) => [-26, 26].map(q => S.curve([[x + q * 0.4, -2600], [x + q * 0.5 + bend, (y - 2600) / 2], [x + q, y]], 9, '#ff7a3c', '22 12')).join('');
const bucket = (x, y, a = 0) => `<g transform="translate(${x},${y}) rotate(${a})"><path d="M-30 20 Q0 -46 30 20" stroke="${K}" stroke-width="6" fill="none"/><path d="M-40 18 H40 L30 88 H-30Z" fill="#4fb3ff" stroke="${K}" stroke-width="7" stroke-linejoin="round"/>${[[-20, 12, 14], [4, 6, 18], [24, 13, 12]].map(c => `<circle cx="${c[0]}" cy="${c[1]}" r="${c[2]}" fill="#fff" stroke="${K}" stroke-width="4"/>`).join('')}</g>`;
const battery = (x, y, s, b, blink) => `<g transform="translate(${x},${y}) scale(${s})"><rect x="-150" y="-76" width="300" height="152" rx="26" fill="#fff" stroke="${K}" stroke-width="16"/><rect x="150" y="-32" width="30" height="64" rx="10" fill="#fff" stroke="${K}" stroke-width="14"/><rect x="-128" y="-54" width="256" height="108" rx="12" fill="#26304c"/>${[0, 1, 2, 3].map(k => (k < Math.ceil(b * 4 - 0.01) ? `<rect x="${-116 + k * 60}" y="-42" width="50" height="84" rx="8" fill="${b > 0.55 ? '#2ff0c8' : b > 0.3 ? '#ffc93b' : '#ff4a4a'}"/>` : '')).join('')}${b <= 0.01 && blink ? `<path d="M-40 -34 L40 34 M40 -34 L-40 34" stroke="#ff4a4a" stroke-width="22" stroke-linecap="round"/>` : ''}</g>`;
const schlup = (x, y, u, col = '#2ff0c8') => (u <= 0 || u >= 1 ? '' : [0, 0.25].map(q => { const v = clamp(u * 1.25 - q); return v > 0 && v < 1 ? `<ellipse cx="${x}" cy="${y}" rx="${60 + 130 * eout(v)}" ry="${12 + 24 * eout(v)}" fill="none" stroke="${col}" stroke-width="${12 * (1 - v)}"/>` : ''; }).join(''));
// a cat with four sticky boots; upright frame, y = the ground
function kitty({ x, y, s = 1, t, v = 120, look = [0.5, -0.2] }) {
  const c = '#8f94b8', w = t * v / 44, leg = (q, ph, far) => { const a = Math.sin(w + ph) * 26, up = Math.max(0, Math.cos(w + ph)) * 20, fx = q + a, fy = -10 - up;
    return `<path d="M${q} -74 Q${q + a * 0.3 + 8} -40 ${fx} ${fy}" stroke="${K}" stroke-width="32" fill="none" stroke-linecap="round"/><path d="M${q} -74 Q${q + a * 0.3 + 8} -40 ${fx} ${fy}" stroke="${far ? '#7a7fa5' : c}" stroke-width="18" fill="none" stroke-linecap="round"/><path d="M${fx - 20} ${fy - 10} H${fx + 16} Q${fx + 28} ${fy - 4} ${fx + 26} ${fy + 6} H${fx - 20}Z" fill="#33447a" stroke="${K}" stroke-width="5" stroke-linejoin="round"/><rect x="${fx - 23}" y="${fy + 3}" width="52" height="9" rx="4.500" fill="#2ff0c8" stroke="${K}" stroke-width="3"/>`; };
  const b = Math.abs(Math.sin(w)) * 5;
  return `<g transform="translate(${x},${y - b}) scale(${s})">${leg(-58, 0.6, 1)}${leg(62, 3.7, 1)}<path d="M-88 -104 Q-150 -120 -140 -190 Q-134 -226 ${-112 + Math.sin(t * 6) * 14} -232" stroke="${K}" stroke-width="34" fill="none" stroke-linecap="round"/><path d="M-88 -104 Q-150 -120 -140 -190 Q-134 -226 ${-112 + Math.sin(t * 6) * 14} -232" stroke="${c}" stroke-width="20" fill="none" stroke-linecap="round"/>
    <path d="M-100 -96 Q-104 -142 -40 -140 L56 -146 Q104 -140 96 -92 Q86 -48 0 -52 Q-94 -50 -100 -96Z" fill="${c}" stroke="${K}" stroke-width="8"/><path d="M-40 -138 v24 M-10 -140 v26 M20 -142 v24" stroke="#5d6288" stroke-width="9" stroke-linecap="round"/>${leg(-76, 3.7)}${leg(44, 0.6)}
    <g transform="translate(98,-176) rotate(${Math.sin(w * 2) * 3})"><path d="M-62 -14 L-60 -78 L-24 -54 Q0 -60 24 -54 L60 -78 L62 -14 Q62 48 0 50 Q-62 48 -62 -14Z" fill="${c}" stroke="${K}" stroke-width="8" stroke-linejoin="round"/><path d="M-50 -60 L-48 -38 L-34 -46Z M50 -60 L48 -38 L34 -46Z" fill="#ffb3c0"/>${[-24, 24].map(q => `<circle cx="${q}" cy="-8" r="18" fill="#e9ff9a" stroke="${K}" stroke-width="5"/><ellipse cx="${q + look[0] * 8}" cy="${-8 + look[1] * 8}" rx="6" ry="12" fill="${K}"/>`).join('')}<path d="M-6 14 h12 l-6 8z" fill="#ff8fa3" stroke="${K}" stroke-width="3"/><path d="M-14 28 Q-6 36 0 26 Q6 36 14 28" stroke="${K}" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M-40 14 h-34 M-40 22 l-30 8 M40 14 h34 M40 22 l30 8" stroke="${K}" stroke-width="4" stroke-linecap="round"/></g></g>`;
}
const hangHair = { hairLag: -34 }; // on the wall the hair falls towards the street
const wind = (T, n = 5) => Array.from({ length: n }, (_, k) => { const u = (T * 0.5 + hash(k)) % 1, x = lerp(-300, 1500, u), y = 200 + hash(k + 5) * 1000; return `<path d="M${x} ${y} q60 -16 130 0 t120 0" stroke="#fff" stroke-width="7" fill="none" opacity="${0.5 * Math.sin(u * Math.PI)}" stroke-linecap="round"/>`; }).join('');
// the window cleaner in his harness: feet against the wall
const roped = (t, o = {}) => ({ x: 600, y: 1180, face: 1, legIk: { l: [764, 1066], r: [768, 1146] }, toe: { l: -72, r: -72 }, shadow: false, ...o });

function shot(i, t, T, X) {
  if (i === 0) { // up the wall with an ice cream
    const h = 610 + 165 * t, w = A.walk({ t, x: 610, y: 1740, s: 0.95, v: 165 }), lick = bell(t, 1.0, 1.9);
    return { bg: town(`<g transform="translate(-10,0)">${P.cat({ x: 1066, y: 1258 - 430 - 104 + 2, s: 0.62, face: -1, t, lid: 0, look: [0.6, lerp(0.7, -0.6, prog(t, 0.4, 2.2))] })}</g>`),
      cam: { z: lerp(1.0, 0.92, ease(t / 2.6)), c: [470, lerp(1130, 900, ease(t / 2.6))], free: true }, shadow: 0,
      ch: { M: { ...w, ...UP, ...hangHair, pose: { ...w.pose, ra: [58, 88], head: lick * 12 }, fx: R.lerpFace(R.FACES.happy, R.FACES.smug, lick), look: [0.5, 0], tongue: lick, grip: { r: { ang: 0, svg: cone(1, -26) } } },
        Z: { x: 150, face: 1, pose: poseLag([[-1, 'shock'], [0.75, 'point_up']], t), fx: faceAt([[0, 'shock'], [1.4, 'curious']], t), look: [0.5, -0.8], squash: 0.3 * ring(t, 16, 6) } },
      order: ['M', 'Z'], back: [toStreet(wblob(h, 0.22))] };
  }
  if (i === 1) { // one foot on the wall... SCHLUP
    const u = prog(t, 0.0, 0.95), x = lerp(330, 640, u), wk = A.walk({ t, x: 330, y: 1740, s: 0.95, v: 326 }), on = t > 1.32, go = prog(t, 2.0, 2.35);
    const foot = L2([700, 1724], [778, 1580], ease(prog(t, 0.98, 1.3))), lean = -14 * ease(prog(t, 1.0, 1.3));
    const Z = u < 1 ? { ...wk, x, fx: R.FACES.curious, look: [0.6, -0.6], pose: { ...wk.pose, head: -8 } } : { x, y: 1740 - 90 * ein(go), pose: { ...POS.stand, torso: lean - 10 * go, head: 6, la: [-60 - 60 * ring(t - 1.32, 14, 5), -30], ra: [70, 30], crouch: 10 + 26 * bell(t, 1.8, 2.05) }, legIk: { l: [622, 1738 - 90 * ein(go)], r: foot }, toe: { l: 0, r: -90 * ease(prog(t, 0.98, 1.3)) }, fx: faceAt([[0, 'worry'], [1.34, 'shock'], [1.7, 'grin']], t), look: on ? [0.7, 0.8] : [0.8, 0.3] };
    const talk = X.talkOf('M', T);
    return { bg: town(), cam: { z: lerp(1.0, 1.1, ease(t / 2.35)), c: [520, lerp(1130, 1190, ease(t / 2.35))], free: true },
      ch: { M: { x: 960, y: 1740, face: -1, ...UP, ...hangHair, pose: gest({ ...POS.stand, torso: 16, head: 6, la: [70, 30], ra: [30, 96] }, talk, T, 'la'), fx: faceAt([[0, 'happy'], [1.4, 'grin']], t), look: [0.8, 0.2], grip: { r: { ang: 0, svg: cone(1, 20) } } }, Z: { ...Z, on: 1 } },
      order: ['M', 'Z'], back: [toStreet(wblob(960))], fx: [toStreet(schlup(160, 1742, prog(t, 1.3, 1.85)))], shake: 0.12 * bell(t, 1.3, 1.45) };
  }
  if (i === 2) { // the camera rolls: the street is a wall now
    const r = ease(prog(t, 0.2, 1.1)), h0 = 170, tw = Math.min(t, 1.35), wk = A.walk({ t: tw, x: h0, y: 1740, s: 0.95, v: 150 }), turn = t > 1.45;
    const hop = 60 * bell(t, 0, 0.22), carX = lerp(760, -1300, prog(t, 0.7, 2.7));
    return { bg: wallBg(car(carX, '#ffcf3b')), cam: { z: lerp(1.04, 0.92, r), c: L2([560, 1430], [330, 1330], r), rot: -90 * (1 - r), free: true },
      ch: { M: { x: 700, y: 1740, face: -1, ...hangHair, shadow: false, pose: poseLag([[-1, 'stand'], [1.0, 'explain'], [2.1, 'hips']], t), fx: R.FACES.grin, look: [0.7, 0], squash: 0.2 * ring(t - 1.0, 16, 6), grip: t > 1.0 && t < 2.1 ? undefined : { r: { ang: 0, svg: cone(1, 24) } } },
        Z: turn ? { x: h0 + 150 * 1.35, y: 1740, face: -1, ...hangHair, shadow: false, pose: poseLag([[-1, 'stand'], [1.5, 'point'], [2.3, 'shock']], t), fx: faceAt([[0, 'shock'], [2.3, 'happy']], t), look: [0.9, -0.2], squash: 0.25 * ring(t - 1.45, 16, 6) } : { ...wk, y: 1740 - hop, ...hangHair, shadow: false, pose: { ...wk.pose, la: [-70 + 20 * Math.sin(t * 9), -30], ra: [80 + 20 * Math.cos(t * 8), 30] }, fx: R.FACES.shock, look: [0.4, 0.5] } },
      order: ['M', 'Z'], back: [wblob(700), wblob(turn ? h0 + 202 : wk.x)], fx: [schlup(h0, 1742, prog(t, 0.2, 0.7))], screen: '' };
  }
  if (i === 3) { // the man on the ropes
    const fall = prog(t, 1.62, 1.98), hit = t > 1.98, wipe = t < 0.5 ? Math.sin(t * 16) * 40 : 0, sw = 10 * ring(t - 1.98, 9, 3);
    const G = roped(t, { pose: { ...POS.stand, torso: -4, head: hit ? 10 * ring(t - 1.98, 16, 5) : -14 * ease(prog(t, 0.05, 0.3)) }, ik: { r: t < 0.35 ? [748, 900 + wipe] : L2([748, 900], [716, 1010], ease(prog(t, 0.35, 0.6))), l: L2([520, 960], [440, 800 + 14 * Math.sin(t * 14)], ease(prog(t, 0.15, 0.4))) }, grip: { r: { ang: 8, svg: squeegee } }, fx: faceAt([[0, 'happy'], [0.16, 'shock'], [1.98, 'stern']], t), look: hit ? [0, -0.9] : [-0.3, -0.9], squash: 0.25 * ring(t - 1.98, 18, 6) });
    const mx = 1300, zx = 1650, look = { look: [0.9, 0.3] };
    const cone0 = [548, 548];
    return { bg: town(), cam: { z: lerp(0.9, 0.95, ease(t / 2.4)), c: [530, 750], free: true },
      ch: { G, M: { x: mx, y: 1740, face: -1, ...UP, ...hangHair, ...look, pose: poseLag([[-1, 'stand'], [0.5, 'cool'], [1.7, 'shock']], t), ik: { r: [1192, 1484] }, fx: faceAt([[0, 'happy'], [1.7, 'worry'], [2.1, 'sheepish']], t), grip: { r: { ang: 0, svg: cone(t < 1.62, lerp(24, 70, prog(t, 0.9, 1.62))) } } },
        Z: { x: zx, y: 1740, face: -1, ...UP, ...hangHair, ...look, pose: poseLag([[-1, 'wave'], [1.75, 'hands_head']], t), fx: faceAt([[0, 'happy'], [1.7, 'shock']], t) } },
      order: ['Z', 'M', 'G'], back: [ropes(600, 990, sw), toStreet(wblob(mx) + wblob(zx)), bucket(520, 1050, sw)],
      fx: [fall > 0 && !hit ? scoopAt(lerp(cone0[0], 600, fall), lerp(cone0[1], 590, fall * fall)) : '', hit ? splat(600 + 3 * sw * 0.2, 594 + 6 * ring(t - 1.98, 18, 6), prog(t, 1.98, 2.4)) : '', S.sparkles(600, 570, prog(t, 1.98, 2.35), 7, 170, ['#ff9ec4', '#fff'])], near: [], shake: 0.14 * bell(t, 1.98, 2.1) };
  }
  if (i === 4) { // look at my soles
    const st1 = 1.35, st2 = 1.75, lift = ease(prog(t, 0.2, 0.42)) * (1 - ein(prog(t, 1.2, st1))), talk = X.talkOf('M', T), zl = bell(t, 1.5, st2), dance = t > 1.8 ? Math.sin((t - 1.8) * 18) * 12 : 0;
    const foot = L2([1318, 1738], [1424, 1592], lift);
    return { bg: wallBg(), cam: { z: lerp(0.96, 1.04, ease(t / 2.5)), c: [1370, 1345], free: true },
      ch: { G: { ...roped(t, { pose: { ...POS.stand, head: 4 }, ik: { r: [700, 1010], l: L2([470, 900], [540, 700], ease(prog(t, 0.4, 0.7))) }, fx: R.FACES.stern, look: [0.9, -0.5], grip: { r: { ang: 8, svg: squeegee } } }), ...SIDE },
        M: { x: 1300, y: 1740, face: 1, ...hangHair, shadow: false, legIk: { l: [1282, 1738], r: foot }, toe: { l: 0, r: -64 * lift }, pose: gest({ ...POS.stand, torso: -8 * lift + dance * 0.3, head: 4, crouch: 6 + 10 * ring(t - st1, 14, 7) }, talk, T, null), ik: { r: L2([1440, 1500], [1408, 1530], lift), l: [1180, 1520 + dance] }, hands: { r: 'point' }, fx: faceAt([[0, 'smug'], [1.35, 'grin']], t), look: [0.4, lerp(0, 0.6, lift)], squash: 0.3 * ring(t - st1, 17, 7) },
        Z: { x: 1650, y: 1740, face: -1, ...hangHair, shadow: false, legIk: { l: [1668, 1738 - 90 * zl], r: [1630, 1738] }, toe: { l: 14 * zl, r: 0 }, pose: { ...poseLag([[-1, 'hips'], [1.9, 'cheer']], t), crouch: 4 + 10 * ring(t - st2, 14, 7) }, fx: faceAt([[0, 'smug'], [1.9, 'laugh']], t), look: [0.6, 0], squash: 0.3 * ring(t - st2, 17, 7) } },
      order: ['G', 'Z', 'M'], back: [toWall(ropes(600, 990)), wblob(1300), wblob(1650)], mid: [], over: [toWall(splat(600, 594, 1))],
      fx: [schlup(1318, 1744, prog(t, st1, st1 + 0.5)), schlup(1668, 1744, prog(t, st2, st2 + 0.5)), lift > 0.6 ? S.sparkles(1440, 1600, (t * 1.6) % 1, 5, 80) : ''], shake: 0.10 * bell(t, st1, st1 + 0.1) + 0.10 * bell(t, st2, st2 + 0.1) };
  }
  if (i === 5) { // four bars, three, two...
    const beeps = [0.55, 0.95, 1.35, 1.75], n = beeps.filter(q => t > q).length, batt = 1 - n / 4, off = t > 1.75, bl = Math.floor(t * 9) % 2, peel = ease(prog(t, 2.0, 2.6)), last = beeps[n - 1] ?? -9;
    const heel = [1352 - 26 * peel, 1738 - 46 * peel];
    const goo = peel > 0.05 ? [-30, 0, 30].map(q => `<path d="M${heel[0] + 6 + q} ${heel[1] + 10} Q${heel[0] + 8 + q * 0.8} ${lerp(heel[1], 1752, 0.6)} ${1356 + q} 1752" stroke="${K}" stroke-width="11" fill="none"/><path d="M${heel[0] + 6 + q} ${heel[1] + 10} Q${heel[0] + 8 + q * 0.8} ${lerp(heel[1], 1752, 0.6)} ${1356 + q} 1752" stroke="#8ff5df" stroke-width="6" fill="none"/>`).join('') : '';
    return { bg: wallBg(), cam: { z: lerp(1.9, 3.0, ease(prog(t, 0, 1.6))), c: [1316, lerp(1650, 1716, ease(prog(t, 0, 1.6)))], rot: -34 * ease(prog(t, 1.7, 2.75)), free: true },
      ch: { M: { x: 1310, y: 1740, face: 1, shadow: false, batt: Math.max(batt, 0.02), on: off ? 0 : bl || t < 0.5 ? 1 : 0.4, legIk: { l: [1272, 1738], r: heel }, toe: { l: 0, r: 26 * peel }, pose: POS.stand, fx: R.FACES.worry } },
      back: [wblob(1310)], fx: [goo], light: `<rect x="200" y="0" width="2400" height="2800" fill="#ff2a3c" opacity="${t < 0.5 ? 0 : 0.20 * Math.max(0, 1 - (t - last) / 0.3)}"/>`,
      screen: battery(540, 1330, 1.0 * back(prog(t, 0.2, 0.45)) * (1 + 0.14 * Math.max(0, 1 - (t - last) / 0.14)), batt, bl), shake: 0.05 * peel };
  }
  if (i === 6) { // the look at the lens... and down
    const drop = 1.95, u = Math.max(0, t - drop), d = 0.5 * 5200 * u * u, trem = t > 1.2 && t < drop ? Math.sin(t * 70) * 5 : 0, lens = t > 1.55;
    const off = { on: 0, batt: 0.02 };
    const F = (h, k) => ({ tilt: -90 + 62 * eout(u / 0.5) * k, pivot: [400, 1340] });
    const put = (h, a, st, dx) => { if (u <= 0) return { ...st, x: h + trem, y: 1740, ...UP }; const c0 = [610, 1740 - h]; return { ...st, x: 500, y: c0[1] + 200 + d, tilt: a, pivot: [500, c0[1] + d], shadow: false }; };
    const e = eout(u / 0.45), red = 0.16 * (Math.floor(t * 9) % 2) * (t < drop);
    return { bg: town(), cam: { z: 1.0, c: [500, lerp(520, 560, ease(t / 2.6)) + Math.min(120, d * 0.2)], free: true },
      ch: { G: roped(t, { x: 600, pose: { ...POS.stand, head: -14 }, ik: u > 0 ? { l: [450, 800], r: [748, 830] } : { r: [716, 1010], l: [520, 960] }, fx: faceAt([[0, 'curious'], [1.5, 'shock']], t), look: [-0.2, -0.95] }),
        M: put(1300, lerp(-90, -24, e), { face: -1, ...hangHair, ...off, pose: u > 0 ? { ...POS.fall } : poseLag([[-1, 'stand'], [0.9, 'think'], [1.5, 'stand']], t), fx: faceAt([[0, 'curious'], [1.2, 'worry'], [1.95, 'panic']], t), look: lens ? [0, 0] : [0.2, 0.9], sweat: t > 1.2 }),
        Z: put(1650, lerp(-90, 28, e), { face: -1, ...hangHair, ...off, pose: u > 0 ? { ...POS.fall } : gest(POS.point_down, X.talkOf('Z', T), T, 'ra'), fx: faceAt([[0, 'worry'], [1.95, 'panic']], t), look: lens ? [0, 0] : [0.7, 0.6] }) },
      order: ['G', 'Z', 'M'], back: [ropes(600, 990), u > 0 ? '' : toStreet(wblob(1300) + wblob(1650))], over: [splat(600, 594, 1), `<rect x="-900" y="-1700" width="3000" height="4000" fill="#ff2a3c" opacity="${red}"/>`], fx: [u > 0 ? S.lines(700, 260, prog(t, drop, drop + 0.4), 60, 260, 10, '#fff', 10) : ''], shake: 0.1 * (u > 0) };
  }
  if (i === 7) { // gotcha!
    const c = 0.36, s = t - c, y0 = 1180, yb = y0 + (s < 0 ? 0 : 130 * (1 - Math.exp(-s * 4) * Math.cos(s * 9))), sway = s < 0 ? 0 : 26 * Math.sin(s * 2.6) * Math.exp(-s * 0.35), gx = 440 + sway;
    const L = [gx - 150, yb - 330], Rr = [gx + 150, yb - 330], fallY = s < 0 ? -1500 * (1 - ein(prog(t, 0, c))) : 0, kick = q => Math.sin(t * 9 + q) * (s < 0 ? 1 : 0.35 + 0.65 * Math.exp(-s));
    const kid = (hand, side, face, q, fx) => { const x = hand[0] + side * 122, y = hand[1] + 408 + fallY, a = side * -1; return { x, y, face, shadow: false, on: 0, batt: 0.02, ik: { [side < 0 ? 'r' : 'l']: [hand[0], hand[1] + fallY], [side < 0 ? 'l' : 'r']: [x + side * 120, y - 250 - 90 * kick(q)] }, pose: { ...POS.stand, torso: side * 4 * kick(q + 1), head: 0 }, legIk: { l: [x - 30 + 34 * kick(q), y - 8 - 20 * Math.abs(kick(q))], r: [x + 30 + 34 * kick(q + 1.6), y - 6 - 20 * Math.abs(kick(q + 1.6))] }, toe: { l: 30, r: 30 }, fx, look: [-side * face * 0.5, -0.5], hairLag: s < 0 ? 26 : 10 * Math.sin(s * 2.6) }; };
    const talk = X.talkOf('G', T);
    return { bg: town(), cam: { z: lerp(0.98, 0.9, ease(t / 1.2)), c: [500, 1010 + 60 * ease(prog(t, 0.3, 1.0))], free: true },
      ch: { G: { x: gx, y: yb, face: 1, shadow: false, ik: { l: L, r: Rr }, pose: { ...POS.stand, head: 4 * Math.sin(T * 6) * talk, crouch: 4 }, legIk: { l: [gx - 40, yb - 20 + 8 * Math.sin(t * 5)], r: [gx + 56, yb - 40 + 8 * Math.sin(t * 5 + 2)] }, toe: { l: 24, r: 20 }, fx: faceAt([[0, 'panic'], [0.6, 'stern'], [1.6, 'smug']], t), look: s < 0 ? [0, -0.9] : [0.3 * Math.sin(t * 2.4), 0], squash: 0.25 * ring(s, 13, 5) },
        M: kid(L, -1, 1, 0, faceAt([[0, 'panic'], [0.9, 'sheepish']], t)), Z: kid(Rr, 1, -1, 2, faceAt([[0, 'panic'], [1.1, 'happy']], t)) },
      order: ['M', 'Z', 'G'], back: [wind(T), ropes(gx, yb - 200, -sway * 0.6), bucket(gx - 80, yb - 130, -sway * 0.8)], over: [splat(gx + 1, yb - 586, 1)], fx: [car(lerp(-1300, 1500, prog(t, 0.2, 2.9)), '#4fb3ff'), S.lines(gx, yb - 330, prog(t, c, c + 0.35), 150, 330, 12, '#ffe36b', 14)], shake: 0.35 * bell(t, c, c + 0.2) };
  }
  if (i === 8) { // can I try them?
    const click = 2.15, on = t > click, talk = X.talkOf('G', T), hug = ease(prog(t, 0.1, 0.4)), push = ease(prog(t, 1.72, click));
    const c = [470 + 6 * Math.sin(t * 3), 1470 - 14 * hug + 6 * ring(t - click, 18, 7)];
    const pair = `<g transform="translate(${c[0]},${c[1]}) scale(1.75)">${[[-32, -4], [26, 6]].map((q, k) => `<g transform="translate(${q[0]},${q[1]}) rotate(${k ? 6 : -8})">${shoe(1, k, { on: on ? 1 : 0, batt: on ? 1 : 0.02 })}</g>`).join('')}</g>`;
    const bat = L2([690, 1560], [c[0] + 66, c[1] - 16], push);
    return { bg: town(), cam: { z: lerp(1.0, 1.16, ease(t / 2.75)), c: [500, lerp(1190, 1260, ease(t / 2.75))], free: true },
      ch: { Z: { x: 130, sock: 1, face: 1, pose: poseLag([[-1, 'hips'], [1.3, 'shrug'], [2.2, 'cheer']], t), fx: faceAt([[0, 'smug'], [1.3, 'happy']], t), look: [0.7, 0] },
        G: { x: 440, y: 1740, face: 1, ik: { l: [c[0] - 74, c[1] + 26], r: [c[0] + 66, c[1] + 34] }, pose: { ...POS.stand, torso: 6 * Math.sin(T * 5) * talk, head: -4 + 5 * Math.sin(T * 7) * talk }, mid: pair, fx: faceAt([[0, 'sheepish'], [1.1, 'dreamy'], [click, 'grin']], t), look: on ? [0.2, 0.8] : [0.6, -0.1], squash: 0.2 * ring(t - 0.1, 14, 6) + 0.25 * ring(t - click, 16, 6) },
        M: { x: 800, sock: 1, face: -1, ik: { l: bat, r: [890, 1540] }, pose: { ...POS.stand, torso: 6 * push }, fx: faceAt([[0, 'curious'], [1.6, 'grin']], t), look: [0.7, 0.3], after: d => (on ? '' : `<g transform="translate(${bat[0]},${bat[1] - 8}) rotate(-90)"><rect x="-17" y="-40" width="34" height="66" rx="7" fill="#2ff0c8" stroke="${K}" stroke-width="6"/><rect x="-9" y="-52" width="18" height="13" rx="3" fill="#dfe6ee" stroke="${K}" stroke-width="5"/><path d="M4 -28 L-8 -4 H2 L-4 14 L10 -12 H0Z" fill="#fff"/></g>`) } },
      order: ['Z', 'M', 'G'], back: [], over: [splat(441, 1154 + 6 * ring(t - click, 16, 6), 1)], fx: [S.lines(c[0], c[1], prog(t, click, click + 0.4), 110, 230, 14, '#2ff0c8', 13), S.sparkles(c[0], c[1], prog(t, click, click + 0.6), 8, 230)] };
  }
  // everybody wants to walk up there
  const v = 140, h = 640 + v * t, w = A.walk({ t, x: 640, y: 1740, s: 0.95, v }), wipe = Math.sin(t * 7) * 60, talk = X.talkOf('Z', T);
  return { bg: town(), cam: { z: lerp(0.98, 0.93, ease(t / 3.3)), c: [500, lerp(1100, 1020, ease(t / 3.3))], free: true },
    ch: { G: { ...w, ...UP, s: 1, sticky: 1, pose: { ...w.pose, head: -4 + 5 * Math.sin(t * 7) }, grip: { r: { ang: 40 + wipe * 0.4, svg: squeegee } }, ik: { r: [h + 128, 1560 + wipe * 0.7] }, fx: faceAt([[0, 'happy'], [1.2, 'laugh']], t), look: [0.6, 0], hairLag: -20 },
      Z: { x: 150, sock: 1, face: 1, pose: gest(poseLag([[-1, 'point_up'], [0.7, 'offer'], [1.9, 'shrug']], t), talk, T, null), fx: faceAt([[0, 'happy'], [0.7, 'curious'], [1.8, 'grin']], t), look: t > 0.65 ? [0, 0] : [0.7, -0.7], squash: 0.22 * ring(t - 0.65, 16, 6) },
      M: { x: 430, sock: 1, face: 1, s: 0.9, pose: poseLag([[-1, 'shock'], [1.0, 'cheer'], [1.9, 'point_up']], t), fx: faceAt([[0, 'shock'], [1.0, 'laugh']], t), look: [0.6, -0.8] } },
    order: ['G', 'M', 'Z'], back: [toStreet(wblob(h))], mid: [toStreet(kitty({ x: 60 + 176 * t, y: 1738, s: 1.0, t, v: 176 }))] };
}
module.exports = S.stage({ DUR, OFF, STY, HOME, GROUND, defs: DEFS, SEED: { Z: 1.1, M: 2.3, G: 3.7 }, COL: { G: '#8fd8ff' }, bg: 'tall_street', hi: /WALLS|WALK/i, rows: [4, 7], hookY: 260, shot });
