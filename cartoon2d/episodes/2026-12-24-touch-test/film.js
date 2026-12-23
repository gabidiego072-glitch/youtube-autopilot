// Test reel, not an episode: Max and Zoe touching the world with lib/interact.js.
const fs = require('fs'); const R = require('../../lib/rig2.js'), A = require('../../lib/interact.js'); const K = R.K;
const img = n => 'data:image/jpeg;base64,' + fs.readFileSync(`../../backgrounds/${n}_wide.jpg`).toString('base64');
const BG = { park: img('park_golden'), field: img('school_field'), tree: img('firehouse_tree'), beach: img('beach_tower'), party: img('party_stage'), snow: img('snow_park') };
const Z = { shirt: '#7c5cff', hair: 'pony' }, M = { shirt: '#ff8a1f' }, G = 1700;
const F = R.FACES, D = 2.8, clamp = x => Math.max(0, Math.min(1, x)), sm = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const who = (style, t, st) => { const p = (t + (style === Z ? 1.1 : 0.2)) % 2.6; return R.draw({ t, style, fx: F.happy, blink: p < 0.13 ? Math.sin(p / 0.13 * Math.PI) : 0, shadow: 0, ...st }); };
const sh = (x, r) => `<ellipse cx="${x}" cy="${G + 8}" rx="${r}" ry="${r * 0.15}" fill="#2a3a1e" opacity=".25"/>`;
const apple = n => `<path d="M0 -20 C16 -34 36 -22 32 2 C29 24 12 34 0 27 C-12 34 -29 24 -32 2 C-36 -22 -16 -34 0 -20Z" fill="#e23b3b" stroke="${K}" stroke-width="5"/><path d="M0 -20 q2 -14 10 -18" stroke="${K}" stroke-width="5" fill="none"/>${n ? `<circle cx="${-30}" cy="-6" r="15" fill="#fff3d0" stroke="${K}" stroke-width="4"/>` : ''}`;
const ball = (p, a, r = 38) => `<g transform="translate(${p}) rotate(${a})"><circle r="${r}" fill="#ffd23f" stroke="${K}" stroke-width="7"/><path d="M${-r} 0 Q0 ${-r * .7} ${r} 0 M${-r} 0 Q0 ${r * .7} ${r} 0" stroke="#e4572e" stroke-width="7" fill="none"/></g>`;
const shots = [
  ['park', t => { const v = 130, x = 210 + v * t, s = 0.9, bx = x + 116 * s, bw = 310, top = G - 290;
    const lift = Math.max(0, Math.sin(t * 3.2)), mouthUp = sm((lift - 0.2) / 0.6);
    const seat = [bx + bw / 2 + 6, top + 6], z0 = A.sit({ t, seat, s: 0.82, kick: 16 });
    const zo = who(Z, t, { ...z0, fx: mouthUp > 0.6 ? F.laugh : F.happy, ik: { l: [seat[0] - 78, top - 2], r: [seat[0] + 100 - 66 * mouthUp, top - 104 - 62 * mouthUp] }, grip: { r: { ang: 0, svg: apple(t > 0.9) } } });
    return sh(bx + bw / 2, 210) + sh(x, 90) + `<rect x="${bx}" y="${top}" width="${bw}" height="290" rx="8" fill="#c98a4b" stroke="${K}" stroke-width="10"/><path d="M${bx + 10} ${top + 74} h${bw - 20} M${bx + 10} ${top + 216} h${bw - 20} M${bx + 30} ${top + 210} L${bx + bw - 30} ${top + 80}" stroke="#8a5a32" stroke-width="12"/>`
      + zo.svg + who(M, t, { ...A.push({ t, x: 210, y: G, s, v, h: 215 }), fx: F.worry, sweat: 1, look: [0.8, -0.2] }).svg; }],
  ['tree', t => { const u = 0.3 + 2 * t + 0.0, x = 540; return A.ladder({ x, y: G, n: 13 }) + sh(x, 110) + who(M, t, { ...A.climb({ u, x, y: G, s: 0.9 }), fx: F.curious, look: [0.1, -0.9] }).svg; }],
  ['beach', t => { const q = A.swing({ t, top: [540, 640], len: 830, s: 1, amp: 22 }); return sh(q.seat[0], 100) + `<path d="M150 ${G + 10} L240 620 L330 ${G + 10} M750 ${G + 10} L840 620 L930 ${G + 10} M230 632 H850" stroke="${K}" stroke-width="36" stroke-linecap="round" stroke-linejoin="round" fill="none"/><path d="M150 ${G + 10} L240 620 L330 ${G + 10} M750 ${G + 10} L840 620 L930 ${G + 10} M230 632 H850" stroke="#4aa3df" stroke-width="21" stroke-linecap="round" stroke-linejoin="round" fill="none"/>` + q.back + who(Z, t, { ...q.st, fx: F.laugh }).svg; }],
  ['field', t => { const v = 330, x = 130 + v * t * 0.85, b = A.bike({ t, x, y: G, s: 1.02, v }); return sh(x, 220) + b.back + who(M, t, { ...b.st, fx: F.grin, look: [0.7, 0], hairLag: -14 }).svg; }],
  ['snow', t => { const k = Math.sin(t * 2.6) * 46, y = G - 235, L = [[300 + k, y], [390 + k, y]], Rr = [[780 + k, y], [690 + k, y]];
    return sh(200, 90) + sh(880, 90) + `<path d="M170 ${y + 26} Q230 ${y + 10} ${L[0]} L${Rr[0]} Q850 ${y + 10} 910 ${y + 26}" stroke="${K}" stroke-width="22" fill="none" stroke-linecap="round"/><path d="M170 ${y + 26} Q230 ${y + 10} ${L[0]} L${Rr[0]} Q850 ${y + 10} 910 ${y + 26}" stroke="#e8c98a" stroke-width="11" fill="none" stroke-linecap="round" stroke-dasharray="20 7"/><path d="M${540 + k} ${y} l-16 60 l16 -12 l16 12z" fill="#e23b3b" stroke="${K}" stroke-width="6"/>`
      + who(M, t, { ...A.pull({ t, x: 240 + k * 0.5, y: G, s: 0.95, face: 1, hands: L, effort: k < 0 ? 1 : 0.6 }), fx: k < 0 ? F.grin : F.panic, sweat: 1 }).svg + who(Z, t, { ...A.pull({ t, x: 840 + k * 0.5, y: G, s: 0.95, face: -1, hands: Rr, effort: k > 0 ? 1 : 0.6 }), fx: k > 0 ? F.grin : F.panic, sweat: 1 }).svg; }],
  ['party', t => { const a = [372, 1430], b = [708, 1430], q = A.toss({ t: t + 0.15, a, b, height: 330 }), lk = x => [Math.max(-1, Math.min(1, (q.ball[0] - x) / 300)), Math.max(-1, (q.ball[1] - 1330) / 300)];
    const st = { soft: 1, pose: A.base({ torso: 4, crouch: 8, la: [-14, 40], ra: [14, 40] }) }, held = (w, k, h) => ({ ik: { [k]: h }, hands: { [k]: 'open' } });
    return sh(250, 90) + sh(830, 90) + who(M, t, { ...st, x: 250, y: G, s: 0.95, face: 1, look: lk(250), ...held('a', 'r', q.a) }).svg + who(Z, t, { ...st, x: 830, y: G, s: 0.95, face: -1, look: lk(830), ...held('b', 'l', q.b) }).svg + ball([q.ball[0], q.ball[1] - 30], q.spin); }],
  ['park', t => { const p = [540, 1322], h = A.highfive({ t, hit: 1.0, p, restA: [420, 1470], restB: [660, 1470] }), i = h.impact, st = { soft: 1, pose: A.base({ torso: 3, crouch: 10 - 8 * i, la: [-14, 26], ra: [14, 26] }) }, fx = t > 1 ? F.laugh : F.happy;
    const stars = i > 0 ? [...Array(8)].map((_, k) => { const a = k * 0.785, r = 40 + 130 * (1 - i); return `<path d="M${p[0] + Math.cos(a) * r} ${p[1] - 14 + Math.sin(a) * r} l${Math.cos(a) * 46 * i} ${Math.sin(a) * 46 * i}" stroke="#ffe36b" stroke-width="16" stroke-linecap="round"/>`; }).join('') : '';
    return sh(330, 90) + sh(750, 90) + stars + who(M, t, { ...st, x: 330, y: G - Math.sin(clamp((t - 1) / 0.35) * Math.PI) * 40, s: 1, face: 1, fx, ik: { r: h.a }, hands: { r: 'open' } }).svg + who(Z, t, { ...st, x: 750, y: G - Math.sin(clamp((t - 1) / 0.35) * Math.PI) * 40, s: 1, face: -1, fx, ik: { l: h.b }, hands: { l: 'open' } }).svg; }],
];
const TOTAL = shots.length * D;
function frame(T) { const i = Math.min(shots.length - 1, Math.floor(T / D)), t = T - i * D, z = [1.12, 1.25, 1.06, 1.08, 1, 1.02, 1.16][i] * (1 + 0.05 * (t / D));
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><g transform="translate(540,1520) scale(${z}) translate(-540,-1520)"><image href="${BG[shots[i][0]]}" x="-70" y="-124" width="1220" height="2168" preserveAspectRatio="none"/>${shots[i][1](t)}</g></svg>`; }
module.exports = { frame, TOTAL, SH: shots.map((_, i) => ({ start: i * D, vo: i * D, dur: D })), VO: [] };
