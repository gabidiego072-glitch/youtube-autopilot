// Actions that really touch the world (Dec 24): feet that stay planted, hands that close around things.
// Every helper is a pure function of time and returns state for rig2 `draw()`; spread it over the actor:
//   R.draw({ t, style, fx, look, ...A.push({ t, x: 300, y: GROUND, s: 0.9, v: 160 }) })
// All positions are world pixels. s = the character's scale, face = 1 (right) or -1 (left).
const R = require('./rig2.js');
const TAU = Math.PI * 2;
const clamp = x => (x < 0 ? 0 : x > 1 ? 1 : x);
const smooth = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const lerp = (a, b, u) => a + (b - a) * u;
const mod1 = x => ((x % 1) + 1) % 1;
const base = (o = {}) => ({ ...R.POSES.stand, ...o });
const HIP = 165, SHOULDER = 300; // heights over the ground, before scale

// Feet for a body moving at v px/s (signed): each foot is planted while it carries the weight, so nothing slides.
function steps({ t, x, y, s, v, stride = 62, lift = 34, phase = 0 }) {
  const dir = Math.sign(v) || 1, a = stride * s, P = (2 * a) / (0.58 * Math.max(1, Math.abs(v)));
  const foot = off => {
    const p = mod1(t / P + off + phase);
    if (p < 0.58) return [x + dir * lerp(a, -a, p / 0.58), y, 0];
    const u = (p - 0.58) / 0.42;
    return [x + dir * lerp(-a, a, smooth(u)), y - Math.sin(u * Math.PI) * lift * s, Math.sin(u * Math.PI) * 24];
  };
  const l = foot(0), r = foot(0.5);
  return { legIk: { l: l.slice(0, 2), r: r.slice(0, 2) }, toe: { l: l[2], r: r[2] }, bob: Math.abs(Math.sin(t / P * TAU)) * 5 };
}

// walk: x is the position at t = 0; speed v
function walk({ t, x, y, s, v, pose = {} }) {
  const X = x + v * t, f = steps({ t, x: X, y, s, v });
  const sw = Math.sin(t * Math.abs(v) / (62 * s) * 1.82);
  return { x: X, y, s, face: Math.sign(v) || 1, soft: 1, legIk: f.legIk, toe: f.toe,
    pose: base({ torso: 5, la: [-24 * sw, 22], ra: [24 * sw, 22], crouch: 12 + f.bob, ...pose }) };
}

// push something heavy: `front` is how far in front of the body its near side is, `h` the height of the hands
function push({ t, x, y, s, v, front = 120, h = 250 }) {
  const X = x + v * t, d = Math.sign(v) || 1, f = steps({ t, x: X, y, s, v, stride: 58, lift: 24 });
  const near = [X + d * front * s, y - h * s], other = [near[0] + d * 4, near[1] - 46 * s];
  return { x: X, y, s, face: d, soft: 1, legIk: f.legIk, toe: f.toe, hands: { l: 'open', r: 'open' }, far: d > 0 ? { r: 1 } : { l: 1 },
    ik: d > 0 ? { l: near, r: other } : { r: near, l: other }, pose: base({ torso: 20, head: -10, crouch: 24 + f.bob }) };
}

// sit on anything: seat = the point under the hips; feet = ankle positions relative to the seat, before scale
function sit({ t = 0, seat, s, face = 1, feet, kick = 0, lean = 0 }) {
  const F = feet || { l: [74, 84], r: [96, 80] }, k = q => Math.sin(t * 5 + q) * kick;
  const at = (p, q) => [seat[0] + face * (p[0] + k(q)) * s, seat[1] + (p[1] - Math.abs(k(q)) * 0.4) * s];
  return { x: seat[0], y: seat[1] + (HIP - 14) * s, s, face, soft: 1, legIk: { l: at(F.l, 0), r: at(F.r, 2.4) }, toe: { l: -6, r: -10 },
    pose: base({ torso: lean }) };
}

// a swing hanging from `top` ([x,y], the middle of the bar) with ropes of length `len`; amp in degrees
function swing({ t, top, len, s, face = 1, amp = 24, period = 2.2 }) {
  const w = (t / period) * TAU, a = (amp * Math.PI) / 180 * Math.sin(w), gap = 78 * s;
  const seat = [top[0] + Math.sin(a) * len, top[1] + Math.cos(a) * len], pump = Math.cos(w) * face; // legs out going forward
  const along = (dx, d) => [top[0] + dx + Math.sin(a) * d, top[1] + Math.cos(a) * d];
  const hand = len - 176 * s, ang = (-a * 180) / Math.PI;
  const st = { ...sit({ seat, s, face, lean: -pump * 12, feet: { l: [66 + pump * 50, 96 - pump * 40], r: [80 + pump * 54, 90 - pump * 42] } }),
    ik: { l: along(-gap, hand), r: along(gap, hand) }, grip: { l: { ang }, r: { ang } }, hairLag: -Math.cos(w) * 16 };
  const rope = dx => { const p = along(dx, 0), q = along(dx, len); return `M${p[0]} ${p[1]} L${q[0]} ${q[1]}`; };
  const L = along(-gap - 16 * s, len), Rr = along(gap + 16 * s, len);
  return { st, seat, a, back: `<path d="${rope(-gap)} ${rope(gap)}" stroke="${R.K}" stroke-width="13"/><path d="${rope(-gap)} ${rope(gap)}" stroke="#d9b36c" stroke-width="6"/>
    <path d="M${L} L${Rr}" stroke="${R.K}" stroke-width="${30 * s}" stroke-linecap="round"/><path d="M${L} L${Rr}" stroke="#c0392b" stroke-width="${17 * s}" stroke-linecap="round"/>` };
}

// climb a ladder (wide, so the hands hold it beside the head and never cover the face): rungs every `gap` px going up from y; `u` = rungs climbed so far (not whole numbers while moving)
function climb({ u, x, y, s, gap = 74, half = 134 }) {
  const reach = (side, h) => { // each limb moves two rungs while the other one holds
    const n = u + side, k = Math.floor(n / 2), p = smooth(clamp((n / 2 - k) * 2));
    return { r: 2 * (k + p) - side + h, up: Math.sin(p * Math.PI) }; };
  const hl = reach(0, 3), hr = reach(1, 3), fl = reach(1, 0), fr = reach(0, -1);
  const at = (sd, q, pull) => [x + sd * half * s + sd * q.up * pull * s, y - q.r * gap];
  const bodyY = y - (u - 0.4) * gap + 26 * s, sway = Math.sin((u * TAU) / 2);
  return { x: x + sway * 6 * s, y: bodyY, s, face: 1, soft: 1, legIk: { l: at(-0.24, fl, 14), r: at(0.24, fr, 14) }, ik: { l: at(-1, hl, 16), r: at(1, hr, 16) },
    grip: { l: { ang: 90 }, r: { ang: 90 } }, pose: base({ torso: sway * 5, head: -8, crouch: 16 }) };
}
function ladder({ x, y, n, gap = 74, w = 300, col = '#c98a4b' }) {
  const H = y - n * gap - 30, p = `M${x - w / 2} ${y + 6} V${H} M${x + w / 2} ${y + 6} V${H}`, q = Array.from({ length: n }, (_, k) => `M${x - w / 2} ${y - (k + 1) * gap} h${w}`).join(' ');
  return `<path d="${p}" stroke="${R.K}" stroke-width="28" stroke-linecap="round"/><path d="${q}" stroke="${R.K}" stroke-width="22"/><path d="${q}" stroke="#e0aa6a" stroke-width="11"/><path d="${p}" stroke="${col}" stroke-width="16" stroke-linecap="round"/>`;
}

// ride a bike to the right: x,y = the ground under the pedals; v turns the wheels and the pedals
function bike({ t, x, y, s, v, col = '#e4572e' }) {
  const wr = 74 * s, turn = (v * t) / wr, ped = turn * 0.55, bob = Math.sin(ped * 2) * 2 * s;
  const C = [x, y - 66 * s], seat = [x - 52 * s, y - 178 * s + bob], bar = [x + 66 * s, y - 222 * s], back = [x - 118 * s, y - wr], front = [x + 134 * s, y - wr];
  const pd = q => [C[0] + Math.cos(ped + q) * 34 * s, C[1] + Math.sin(ped + q) * 34 * s];
  const wheel = c => `<circle cx="${c[0]}" cy="${c[1]}" r="${wr - 7 * s}" fill="none" stroke="${R.K}" stroke-width="${15 * s}"/>${[0, 1, 2, 3].map(k => { const a = turn + (k * Math.PI) / 4, q = wr - 12 * s; return `<path d="M${c[0] - Math.cos(a) * q} ${c[1] - Math.sin(a) * q} L${c[0] + Math.cos(a) * q} ${c[1] + Math.sin(a) * q}" stroke="#8d8d8d" stroke-width="${3.5 * s}"/>`; }).join('')}<circle cx="${c[0]}" cy="${c[1]}" r="${9 * s}" fill="${R.K}"/>`;
  const M = (...p) => 'M' + p.map(q => q.join(' ')).join(' L'), st0 = [seat[0], seat[1] + 14 * s], hd = [bar[0] - 4 * s, bar[1] + 46 * s];
  const frame = `${M(back, C, hd, st0, C)} ${M(back, st0)} ${M(front, hd, [bar[0], bar[1] + 8 * s])}`;
  const pp = pd(0), pq = pd(Math.PI), pedal = p => `<path d="${M(C, p)} M${p[0] - 18 * s} ${p[1]} h${36 * s}" stroke="${R.K}" stroke-width="${10 * s}" stroke-linecap="round"/>`;
  const st = { x: seat[0], y: seat[1] + (HIP - 14) * s, s, face: 1, soft: 1, legIk: { l: [pp[0] - 4 * s, pp[1] - 8 * s], r: [pq[0] - 4 * s, pq[1] - 8 * s] },
    ik: { l: [bar[0] - 8 * s, bar[1] + 4 * s], r: [bar[0] + 10 * s, bar[1] - 4 * s] }, grip: { l: { ang: 78 }, r: { ang: 78 } }, pose: base({ torso: 20, head: -14 }) };
  return { st, seat, bar,
    back: wheel(back) + wheel(front) + pedal(pq) + `<path d="${frame}" fill="none" stroke="${R.K}" stroke-width="${20 * s}" stroke-linejoin="round" stroke-linecap="round"/><path d="${frame}" fill="none" stroke="${col}" stroke-width="${10 * s}" stroke-linejoin="round" stroke-linecap="round"/>
      <path d="M${seat[0] - 40 * s} ${seat[1] + 6 * s} q${30 * s} ${-14 * s} ${76 * s} 0" stroke="${R.K}" stroke-width="${20 * s}" fill="none" stroke-linecap="round"/><path d="M${bar[0] - 24 * s} ${bar[1] + 4 * s} h${46 * s}" stroke="${R.K}" stroke-width="${15 * s}" stroke-linecap="round"/>` + pedal(pp) };
}

// pull a rope with both hands: hands = the two grips ([near, far]); effort 0..1 leans back and digs the heels in
function pull({ t, x, y, s, face, hands, effort = 1 }) {
  const e = effort * (0.85 + 0.15 * Math.sin(t * 17)), h = face > 0 ? { l: hands[0], r: hands[1] } : { r: hands[0], l: hands[1] }, a = -Math.atan2(hands[1][1] - hands[0][1], hands[1][0] - hands[0][0]) * 180 / Math.PI;
  return { x, y, s, face, soft: 1, ik: h, grip: { l: { ang: 90 - a }, r: { ang: 90 - a } }, legIk: { l: [x + (face > 0 ? 6 : -74) * s, y], r: [x + (face > 0 ? 74 : -6) * s, y] },
    toe: { l: -10 * e, r: -10 * e }, pose: base({ torso: -20 * e, head: -4, crouch: 26 * e }) };
}

// throw and catch between two hands: where the ball is, who has it, and where the waiting hand should reach
function toss({ t, a, b, fly = 0.7, hold = 0.45, height = 260 }) {
  const P = 2 * (fly + hold), p = ((t % P) + P) % P, half = p >= P / 2, q = half ? p - P / 2 : p, from = half ? b : a, to = half ? a : b;
  const wind = d => [-d * 46 * Math.sin(clamp(q / hold) * Math.PI), 60 * Math.sin(clamp(q / hold) * Math.PI)], dir = Math.sign(to[0] - from[0]);
  const thrower = q < hold ? [from[0] + wind(dir)[0], from[1] + wind(dir)[1]] : [from[0] + dir * 50 * Math.sin(clamp((q - hold) / 0.4) * Math.PI), from[1] - 40 * Math.sin(clamp((q - hold) / 0.4) * Math.PI)];
  const u = clamp((q - hold) / fly), ball = q < hold ? thrower : [lerp(from[0], to[0], u), lerp(from[1], to[1], u) - 4 * height * u * (1 - u)];
  const ready = smooth((u - 0.45) / 0.45), catcher = [to[0], to[1] - 50 * ready * (1 - smooth((u - 0.9) / 0.1))];
  return { ball, spin: t * 300, flying: q >= hold, who: q < hold ? (half ? 'b' : 'a') : null, a: half ? catcher : thrower, b: half ? thrower : catcher };
}

// two characters clap hands together at time `hit`; returns the shared point's IK for each and the impact 0..1
function highfive({ t, hit, p, restA, restB }) {
  const u = t < hit ? Math.pow(clamp((t - hit + 0.32) / 0.32), 2) : 1 - smooth((t - hit - 0.22) / 0.4), wind = t < hit ? Math.sin(clamp((t - hit + 0.75) / 0.5) * Math.PI) * 60 : 0;
  const to = (q, d) => [lerp(q[0], p[0] + d * 13, u) + d * wind * 0.35, lerp(q[1], p[1], u) - wind * 0.9];
  return { a: to(restA, -1), b: to(restB, 1), impact: t < hit ? 0 : 1 - clamp((t - hit) / 0.3) };
}
module.exports = { base, steps, walk, push, sit, swing, climb, ladder, bike, pull, toss, highfive, HIP, SHOULDER };
