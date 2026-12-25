// Guest characters by job: style for rig2.draw (shirt, hair, hat, chest...), a prop for the right
// hand and a suggested Kokoro voice. Use: const O = require('../../lib/outfits.js');
//   STY.G = O.JOBS.chef.style;  ...after drawing: w += O.JOBS.chef.prop(drawn.G.rhand, face, T)
const K = '#1b1b1b';
const S = (x, y, s, inner) => `<g transform="translate(${x},${y}) scale(${s})">${inner}</g>`;
const JOBS = {
  ranger: { // canyon / park ranger (Dec 27)
    voice: ['am_onyx', 1.0, 'en-us', 1.0, 1.0],
    style: { shirt: '#c9b27a', hair: 'spikes', stache: 1,
      hat: () => `<ellipse cx="0" cy="-92" rx="188" ry="26" fill="#8a5a2c" stroke="${K}" stroke-width="8"/><path d="M-92 -98 Q-96 -200 -46 -204 Q0 -182 46 -204 Q96 -200 92 -98 Q0 -78 -92 -98Z" fill="#a56d38" stroke="${K}" stroke-width="8" stroke-linejoin="round"/><path d="M-92 -112 Q0 -90 92 -112" stroke="#4b2d14" stroke-width="16" fill="none"/>`,
      chest: (n, h) => `<path d="M${n[0] - 22} ${n[1] - 4} l22 20 l22 -20" fill="#5b7f3a" stroke="${K}" stroke-width="5"/><path d="M${n[0] + 26} ${n[1] + 34} l12 -7 l12 7 l-3 15 l-9 7 l-9 -7z" fill="#ffd23b" stroke="${K}" stroke-width="4"/><path d="M${n[0] - 46} ${n[1] + 40} h30 v26 h-30z" fill="none" stroke="#8f7a45" stroke-width="5"/>` },
    prop: p => S(p[0], p[1], 1, `<rect x="-10" y="-30" width="50" height="70" rx="8" fill="#333" stroke="${K}" stroke-width="6"/>`),
  },
  waiter: { // cafe waiter (Dec 28)
    voice: ['bm_george', 1.0, 'en-gb', 1.0, 1.0],
    style: { shirt: '#f6f6f2', hair: 'spikes', hairc: '#2b1a12', stache: 1,
      chest: (n, h) => `<path d="M${n[0] - 60} ${n[1] + 2} L${n[0] - 12} ${n[1] + 70} L${n[0] - 14} ${h[1] + 6} L${n[0] - 56} ${h[1] + 2}Z M${n[0] + 60} ${n[1] + 2} L${n[0] + 12} ${n[1] + 70} L${n[0] + 14} ${h[1] + 6} L${n[0] + 56} ${h[1] + 2}Z" fill="#26262c"/><path d="M${n[0]} ${n[1] + 10} l-24 -14 v28z M${n[0]} ${n[1] + 10} l24 -14 v28z" fill="#e23b4e" stroke="${K}" stroke-width="5" stroke-linejoin="round"/>` },
    prop: p => S(p[0], p[1], 1, `<ellipse cx="0" cy="-12" rx="90" ry="16" fill="#c7cfd6" stroke="${K}" stroke-width="6"/>`),
  },
  window_cleaner: { // on ropes, with helmet and harness (Dec 29)
    voice: ['am_eric', 1.0, 'en-us', 1.0, 1.0],
    style: { shirt: '#2f9fd8', hair: 'spikes',
      hat: f => `<path d="M-134 -44 Q-132 -166 0 -170 Q132 -166 134 -44 Q0 -84 -134 -44Z" fill="#ffd23b" stroke="${K}" stroke-width="8" stroke-linejoin="round"/><path d="M-30 -164 Q-40 -110 -36 -74 M30 -164 Q40 -110 36 -74" stroke="#e0a918" stroke-width="10" fill="none"/><path d="M-124 -40 Q-120 60 -70 104 M124 -40 Q120 60 70 104" stroke="${K}" stroke-width="7" fill="none" opacity=".8"/>`,
      chest: (n, h) => `<path d="M${n[0] - 40} ${n[1]} L${h[0] - 34} ${h[1]} M${n[0] + 40} ${n[1]} L${h[0] + 34} ${h[1]} M${h[0] - 54} ${h[1] - 14} H${h[0] + 54}" stroke="#e8553c" stroke-width="15" stroke-linecap="round"/><circle cx="${h[0]}" cy="${h[1] - 14}" r="13" fill="#c7cfd6" stroke="${K}" stroke-width="5"/>` },
    prop: p => S(p[0], p[1], 1, `<path d="M0 30 V-70" stroke="${K}" stroke-width="16" stroke-linecap="round"/><path d="M-52 -74 H52" stroke="${K}" stroke-width="26" stroke-linecap="round"/><path d="M-50 -74 H50" stroke="#ffd23b" stroke-width="13" stroke-linecap="round"/>`),
  },
  mover: { // removals: cap, dungarees (Dec 30)
    voice: ['am_onyx', 1.0, 'en-us', 1.0, 1.0],
    style: { shirt: '#f2efe6', hair: 'spikes', cap: '#2f7fd0', stache: 1,
      chest: (n, h) => `<path d="M${n[0] - 44} ${n[1] + 54} H${n[0] + 44} L${n[0] + 56} ${h[1] + 6} H${n[0] - 56}Z" fill="#2f7fd0"/><path d="M${n[0] - 44} ${n[1]} V${n[1] + 58} M${n[0] + 44} ${n[1]} V${n[1] + 58}" stroke="#2f7fd0" stroke-width="17"/><circle cx="${n[0] - 40}" cy="${n[1] + 60}" r="7" fill="#ffd23b"/><circle cx="${n[0] + 40}" cy="${n[1] + 60}" r="7" fill="#ffd23b"/>` },
    prop: p => S(p[0], p[1], 1, `<rect x="-10" y="-60" width="90" height="70" fill="#c58b4a" stroke="${K}" stroke-width="7"/>`),
  },
  fireworks: { // fireworks technician: ear defenders, goggles, orange vest (Dec 31)
    voice: ['am_michael', 1.0, 'en-us', 1.0, 1.0],
    style: { shirt: '#33405c', hair: 'pony', hairc: '#d9a441',
      hat: () => `<path d="M-128 -40 Q-124 -164 0 -168 Q124 -164 128 -40" stroke="${K}" stroke-width="30" fill="none"/><path d="M-128 -40 Q-124 -164 0 -168 Q124 -164 128 -40" stroke="#e23b4e" stroke-width="16" fill="none"/><rect x="-156" y="-52" width="52" height="92" rx="24" fill="#e23b4e" stroke="${K}" stroke-width="8"/><rect x="104" y="-52" width="52" height="92" rx="24" fill="#e23b4e" stroke="${K}" stroke-width="8"/>`,
      chest: (n, h) => `<path d="M${n[0] - 60} ${n[1] + 2} L${n[0] - 16} ${n[1]} L${n[0] - 12} ${h[1] + 6} L${n[0] - 58} ${h[1] + 4}Z M${n[0] + 60} ${n[1] + 2} L${n[0] + 16} ${n[1]} L${n[0] + 12} ${h[1] + 6} L${n[0] + 58} ${h[1] + 4}Z" fill="#ff8a1f"/><path d="M${n[0] - 58} ${(n[1] + h[1]) / 2} H${n[0] - 14} M${n[0] + 14} ${(n[1] + h[1]) / 2} H${n[0] + 58}" stroke="#ffe98a" stroke-width="13"/>` },
    prop: p => S(p[0], p[1], 1, `<rect x="-20" y="-30" width="60" height="40" rx="8" fill="#e23b4e" stroke="${K}" stroke-width="6"/>`),
  },
  firefighter: {
    voice: ['am_onyx', 1.0, 'en-us', 1.0, 1.0],
    style: { shirt: '#d9442f', hair: 'spikes', stache: 1,
      hat: f => `<path d="M-142 -36 Q-134 -158 0 -160 Q134 -158 142 -36 Q160 -24 ${-190 * f} -20 Q${-200 * f} -40 -142 -36Z" fill="#e2392c" stroke="${K}" stroke-width="8" stroke-linejoin="round"/>
        <path d="M-60 -150 Q0 -165 60 -150" stroke="#ff8a7a" stroke-width="10" fill="none" stroke-linecap="round"/>
        <path d="M-26 -132 h52 l-6 40 l-20 12 l-20 -12z" fill="#ffd23b" stroke="${K}" stroke-width="6" stroke-linejoin="round"/>`,
      chest: (n, h) => `<path d="M${n[0] - 62} ${(n[1] + h[1]) / 2 - 6} H${n[0] + 62} M${n[0] - 58} ${h[1] - 18} H${n[0] + 58}" stroke="#ffe36b" stroke-width="14"/>
        <path d="M${n[0] - 62} ${(n[1] + h[1]) / 2 - 6} H${n[0] + 62} M${n[0] - 58} ${h[1] - 18} H${n[0] + 58}" stroke="#c7cfd6" stroke-width="5"/>` },
    prop: p => S(p[0], p[1], 1, `<path d="M-6 0 L70 -14 L74 6 L-4 16Z" fill="#c9962f" stroke="${K}" stroke-width="6" stroke-linejoin="round"/><path d="M-6 6 Q-50 40 -40 120" stroke="#3b3b3b" stroke-width="18" fill="none"/><path d="M-6 6 Q-50 40 -40 120" stroke="#d9442f" stroke-width="10" fill="none"/>`),
  },
  chef: {
    voice: ['bm_lewis', 1.0, 'en-gb', 1.0, 1.0],
    style: { shirt: '#f6f6f2', hair: 'bald', stache: 1,
      hat: () => `<rect x="-96" y="-168" width="192" height="58" rx="10" fill="#fff" stroke="${K}" stroke-width="7"/>
        ${[-70, -22, 26, 72].map((x, i) => `<circle cx="${x}" cy="${-214 - (i % 2) * 18}" r="${58 - (i % 3) * 4}" fill="#fff" stroke="${K}" stroke-width="7"/>`).join('')}
        <rect x="-92" y="-186" width="184" height="50" fill="#fff"/><path d="M-96 -112 H96" stroke="${K}" stroke-width="7"/>`,
      chest: (n, h) => [0, 1, 2].map(k => `<circle cx="${n[0] - 18}" cy="${n[1] + 26 + k * 34}" r="7" fill="#333"/><circle cx="${n[0] + 18}" cy="${n[1] + 26 + k * 34}" r="7" fill="#333"/>`).join('')
        + `<path d="M${n[0] - 20} ${n[1] - 4} l20 16 l20 -16" fill="#ff5a6e" stroke="${K}" stroke-width="5"/>` },
    prop: p => S(p[0], p[1], 1, `<rect x="-4" y="-8" width="70" height="16" rx="7" fill="#7a4a24" stroke="${K}" stroke-width="5"/><ellipse cx="110" cy="0" rx="56" ry="22" fill="#444" stroke="${K}" stroke-width="7"/><ellipse cx="110" cy="-6" rx="40" ry="12" fill="#ffd35a"/><circle cx="110" cy="-8" r="8" fill="#ff9a2a"/>`),
  },
  astronaut: {
    voice: ['af_nova', 1.0, 'en-us', 1.0, 1.0],
    style: { shirt: '#e9eef4', hair: 'pony', hairc: '#2b1a12',
      hat: () => `<circle r="176" fill="#a8d8ff" opacity=".18" stroke="${K}" stroke-width="9"/>
        <path d="M-110 -110 A156 156 0 0 1 20 -160" stroke="#fff" stroke-width="16" fill="none" stroke-linecap="round" opacity=".8"/>
        <path d="M-150 120 Q0 190 150 120" stroke="#9aa6b2" stroke-width="26" fill="none" stroke-linecap="round"/><path d="M-150 120 Q0 190 150 120" stroke="${K}" stroke-width="5" fill="none"/>`,
      chest: (n, h) => `<rect x="${n[0] - 34}" y="${n[1] + 36}" width="68" height="48" rx="8" fill="#9aa6b2" stroke="${K}" stroke-width="5"/>
        <circle cx="${n[0] - 14}" cy="${n[1] + 60}" r="7" fill="#ff5a6e"/><circle cx="${n[0] + 12}" cy="${n[1] + 60}" r="7" fill="#5cd16a"/>
        <rect x="${n[0] + 30}" y="${n[1] + 6}" width="30" height="20" fill="#3f7fe0" stroke="${K}" stroke-width="3"/>` },
    prop: p => S(p[0], p[1], 1, `<path d="M0 -70 q22 26 22 70 h-44 q0 -44 22 -70z" fill="#fff" stroke="${K}" stroke-width="6"/><circle cx="0" cy="-18" r="9" fill="#7fd0ff" stroke="${K}" stroke-width="4"/><path d="M-22 0 l-14 20 h20z M22 0 l14 20 h-20z" fill="#ff5a6e" stroke="${K}" stroke-width="4"/>`),
  },
  vet: {
    voice: ['af_sarah', 1.0, 'en-us', 1.0, 1.0],
    style: { shirt: '#3bb3a8', hair: 'pony', hairc: '#b5562a',
      chest: (n, h) => `<path d="M${n[0] - 30} ${n[1] - 6} Q${n[0] - 40} ${n[1] + 70} ${n[0]} ${n[1] + 78} Q${n[0] + 40} ${n[1] + 70} ${n[0] + 30} ${n[1] - 6}" stroke="#444" stroke-width="7" fill="none"/>
        <circle cx="${n[0]}" cy="${n[1] + 84}" r="14" fill="#c7cfd6" stroke="${K}" stroke-width="5"/>` },
    prop: p => S(p[0], p[1], 1, `<rect x="-10" y="-60" width="80" height="100" rx="8" fill="#c58b4a" stroke="${K}" stroke-width="6"/><rect x="2" y="-46" width="56" height="74" fill="#fff"/><path d="M10 -30 h40 M10 -16 h40 M10 -2 h30" stroke="#999" stroke-width="5"/><path d="M18 14 q10 -14 20 0 q10 -14 20 0 q-10 14 -20 22 q-10 -8 -20 -22z" fill="#ff7f8f"/>`),
  },
  mail_carrier: {
    voice: ['am_eric', 1.0, 'en-us', 1.0, 1.0],
    style: { shirt: '#3a64b8', hair: 'spikes', cap: '#2a4c94',
      chest: (n, h, f) => `<path d="M${n[0] - 50 * f} ${n[1]} L${h[0] + 70 * f} ${h[1] - 10}" stroke="#7a4a24" stroke-width="14"/>
        <rect x="${h[0] + (f > 0 ? 40 : -110)}" y="${h[1] - 40}" width="70" height="62" rx="10" fill="#9a5f2e" stroke="${K}" stroke-width="6"/>` },
    prop: p => S(p[0], p[1], 1, `<rect x="-6" y="-34" width="84" height="56" rx="6" fill="#fff" stroke="${K}" stroke-width="6"/><path d="M-6 -34 L36 0 L78 -34" stroke="${K}" stroke-width="5" fill="none"/><rect x="56" y="-28" width="14" height="16" fill="#ff5a6e"/>`),
  },
  magician: {
    voice: ['bm_daniel', 1.0, 'en-gb', 0.95, 1.0],
    style: { shirt: '#3b2a5c', hair: 'spikes', stache: 1,
      hat: () => `<ellipse cx="0" cy="-112" rx="150" ry="24" fill="#222" stroke="${K}" stroke-width="7"/>
        <path d="M-90 -116 L-82 -330 H82 L90 -116Z" fill="#222" stroke="${K}" stroke-width="7" stroke-linejoin="round"/>
        <rect x="-86" y="-170" width="172" height="28" fill="#d9442f"/><path d="M-60 -300 V-190" stroke="#555" stroke-width="10" stroke-linecap="round"/>`,
      chest: n => `<path d="M${n[0]} ${n[1] + 8} l-28 -16 v32z M${n[0]} ${n[1] + 8} l28 -16 v32z" fill="#d9442f" stroke="${K}" stroke-width="5" stroke-linejoin="round"/>` },
    prop: (p, f, T = 0) => S(p[0], p[1], 1, `<path d="M0 0 L92 -60" stroke="#222" stroke-width="12" stroke-linecap="round"/><path d="M76 -50 L92 -60" stroke="#fff" stroke-width="12" stroke-linecap="round"/>
      <path transform="translate(104,-68) rotate(${T * 90}) scale(2)" d="M0 -12 L3 -3 L12 0 L3 3 L0 12 L-3 3 L-12 0 L-3 -3Z" fill="#ffe36b" stroke="${K}" stroke-width="1.5"/>`),
  },
  scientist: {
    voice: ['af_kore', 1.0, 'en-us', 1.0, 1.0],
    style: { shirt: '#f4f6f8', hair: 'pony', hairc: '#1b1b1b', glasses: 1,
      hat: () => `<path d="M-128 -70 Q0 -96 128 -70" stroke="#555" stroke-width="16" fill="none"/>
        <circle cx="-46" cy="-86" r="32" fill="#bfe8ff" stroke="${K}" stroke-width="7"/><circle cx="46" cy="-86" r="32" fill="#bfe8ff" stroke="${K}" stroke-width="7"/>`,
      chest: (n, h) => `<path d="M${n[0] - 18} ${n[1]} L${n[0]} ${n[1] + 60} L${n[0] + 18} ${n[1]}" stroke="${K}" stroke-width="5" fill="none"/>
        <path d="M${n[0]} ${n[1] + 60} V${h[1] + 10}" stroke="${K}" stroke-width="4"/>
        <rect x="${n[0] + 22}" y="${n[1] + 40}" width="34" height="30" fill="none" stroke="${K}" stroke-width="4"/><path d="M${n[0] + 30} ${n[1] + 42} v-18 M${n[0] + 44} ${n[1] + 42} v-14" stroke="#3f7fe0" stroke-width="6"/>` },
    prop: (p, f, T = 0) => S(p[0], p[1], 1, `<path d="M-14 -70 h28 v30 l34 64 q6 16 -12 16 h-72 q-18 0 -12 -16 l34 -64z" fill="#e8fff0" stroke="${K}" stroke-width="6" stroke-linejoin="round"/>
      <path d="M-36 0 h72 l12 24 q4 12 -10 12 h-76 q-14 0 -10 -12z" fill="#5cd16a"/>${[0, 1, 2].map(k => `<circle cx="${-10 + k * 12}" cy="${-10 - ((T * 60 + k * 20) % 70)}" r="${5 + k}" fill="#5cd16a" opacity=".8"/>`).join('')}`),
  },
  lifeguard: {
    voice: ['am_liam', 1.0, 'en-us', 1.0, 1.0],
    style: { shirt: '#e8393b', hair: 'spikes', hairc: '#d9a441',
      hat: f => `<path d="M-124 -70 Q0 -104 124 -70" stroke="#fff" stroke-width="22" fill="none"/><path d="M${30 * f} -76 Q${150 * f} -86 ${170 * f} -60 Q${100 * f} -52 ${30 * f} -62Z" fill="#fff" stroke="${K}" stroke-width="6"/>`,
      chest: n => `<path d="M${n[0] - 20} ${n[1]} Q${n[0]} ${n[1] + 50} ${n[0] + 20} ${n[1]}" stroke="#ffe36b" stroke-width="5" fill="none"/><rect x="${n[0] - 10}" y="${n[1] + 34}" width="24" height="14" rx="5" fill="#c7cfd6" stroke="${K}" stroke-width="4"/>
        <text x="${n[0]}" y="${n[1] + 104}" font-family="Luckiest Guy" font-size="26" text-anchor="middle" fill="#fff">GUARD</text>` },
    prop: p => S(p[0], p[1], 1, `<g transform="translate(40,10)"><circle r="58" fill="none" stroke="${K}" stroke-width="34"/><circle r="58" fill="none" stroke="#fff" stroke-width="24"/>
      ${[0, 1, 2, 3].map(k => `<path d="M${Math.cos(k * 1.57) * 58} ${Math.sin(k * 1.57) * 58}" stroke="#e8393b"/>`).join('')}
      <circle r="58" fill="none" stroke="#e8393b" stroke-width="24" stroke-dasharray="30 61"/></g>`),
  },
  // Dec 18: white overalls with paint spots, a painter's cap, a paint roller (rot = roller angle in degrees)
  painter: {
    voice: ['bm_fable', 1.0, 'en-gb', 1.0, 1.0],
    style: { shirt: '#f4f1e8', hair: 'spikes', hairc: '#6b3d1f', stache: 1,
      hat: f => `<path d="M-120 -64 Q-112 -170 0 -172 Q112 -170 120 -64Z" fill="#f4f1e8" stroke="${K}" stroke-width="7" stroke-linejoin="round"/>
        <path d="M${20 * f} -66 Q${150 * f} -74 ${176 * f} -48 Q${100 * f} -40 ${20 * f} -52Z" fill="#f4f1e8" stroke="${K}" stroke-width="6"/>
        <circle cx="-50" cy="-120" r="11" fill="#5aa9e6"/><circle cx="30" cy="-140" r="8" fill="#ffb04a"/><circle cx="64" cy="-100" r="6" fill="#5cd16a"/>`,
      chest: (n, h) => `<rect x="${n[0] - 44}" y="${n[1] + 30}" width="88" height="${h[1] - n[1] - 30}" rx="10" fill="#e3ded0" stroke="${K}" stroke-width="5"/>
        <path d="M${n[0] - 36} ${n[1] + 34} L${n[0] - 50} ${n[1] - 2} M${n[0] + 36} ${n[1] + 34} L${n[0] + 50} ${n[1] - 2}" stroke="${K}" stroke-width="5"/>
        <rect x="${n[0] - 22}" y="${n[1] + 52}" width="44" height="30" rx="4" fill="none" stroke="${K}" stroke-width="4"/>
        <circle cx="${n[0] + 26}" cy="${n[1] + 100}" r="9" fill="#5aa9e6"/><circle cx="${n[0] - 30}" cy="${n[1] + 120}" r="6" fill="#ff7f8f"/><circle cx="${n[0] - 8}" cy="${n[1] + 96}" r="5" fill="#5cd16a"/>` },
    prop: (p, f, T = 0, rot = 0, paint = '#5aa9e6') => `<g transform="translate(${p[0]},${p[1]}) rotate(${rot})"><path d="M0 18 V-150" stroke="#7a4a24" stroke-width="12" stroke-linecap="round"/>
      <path d="M0 -150 V-176 H-44" stroke="#9aa6b2" stroke-width="8" fill="none" stroke-linejoin="round"/>
      <rect x="-118" y="-204" width="148" height="56" rx="24" fill="${paint}" stroke="${K}" stroke-width="7"/><path d="M-104 -190 h110" stroke="#fff" stroke-width="6" opacity=".45" stroke-linecap="round"/></g>`,
  },
  barber: {
    voice: ['bm_george', 1.0, 'en-gb', 0.95, 1.0],
    // slicked black hair with a side part (drawn as a hat), a big moustache, a striped waistcoat, a bow tie, a comb
    style: { shirt: '#ffffff', hair: 'bald', stache: 1,
      hat: f => `<path d="M-126 -30 Q-130 -132 -10 -138 Q118 -140 128 -30 Q110 -84 40 -96 Q-40 -110 -126 -30Z" fill="#1f1a17" stroke="${K}" stroke-width="7" stroke-linejoin="round"/>
        <path d="M${-30 * f} -134 Q${-10 * f} -110 ${-40 * f} -96" stroke="#5a4a40" stroke-width="6" fill="none"/>
        <path d="M${20 * f} -124 q50 -6 84 20" stroke="#fff" stroke-width="7" fill="none" opacity=".35" stroke-linecap="round"/>`,
      chest: (n, h) => { const y0 = n[1] + 20, hh = h[1] - y0; let st = '';
        for (let k = 0; k < 6; k++) st += `<rect x="${n[0] - 46 + k * 16}" y="${y0}" width="8" height="${hh}" fill="#d83a3a" opacity=".85"/>`;
        return `<rect x="${n[0] - 50}" y="${y0}" width="100" height="${hh}" rx="12" fill="#fff4e6" stroke="${K}" stroke-width="5"/>${st}
          <path d="M${n[0]} ${y0} L${n[0] - 14} ${y0 + hh} M${n[0]} ${y0} L${n[0] + 14} ${y0 + hh}" stroke="${K}" stroke-width="4"/>
          <path d="M${n[0] - 26} ${n[1] + 6} L${n[0]} ${n[1] + 18} L${n[0] - 26} ${n[1] + 30}Z M${n[0] + 26} ${n[1] + 6} L${n[0]} ${n[1] + 18} L${n[0] + 26} ${n[1] + 30}Z" fill="#2a5bd7" stroke="${K}" stroke-width="4" stroke-linejoin="round"/>
          <rect x="${n[0] + 18}" y="${y0 + 26}" width="22" height="34" fill="#f4f1e8" stroke="${K}" stroke-width="4"/><path d="M${n[0] + 22} ${y0 + 26} v-16 M${n[0] + 29} ${y0 + 26} v-16 M${n[0] + 36} ${y0 + 26} v-16" stroke="${K}" stroke-width="3"/>`; } },
    // scissors that snip open and shut while `snip` > 0
    prop: (p, f, T = 0, snip = 0) => { const a = snip ? 14 + 12 * Math.sin(T * 30) : 6;
      const blade = s => `<g transform="rotate(${s * a})"><path d="M0 0 L88 -6 L90 4Z" fill="#cfd6de" stroke="${K}" stroke-width="5" stroke-linejoin="round"/><circle cx="-22" cy="${s * 14}" r="13" fill="none" stroke="#d83a3a" stroke-width="7"/></g>`;
      return S(p[0], p[1], 1, `<g transform="scale(${f},1) rotate(-30)">${blade(1)}${blade(-1)}<circle r="5" fill="${K}"/></g>`); },
  },
  // Dec 20: a PE coach. Afro hair (rig2 'afro') under a red sweatband, a blue tracksuit with a zip and white
  // stripes, a whistle on a lanyard, a clipboard in the right hand. make({band:false, whistle:false}) leaves pieces
  // off (the episode's robot takes them); the loose pieces are drawn with band(), whistle(), stopwatch(), clipboard().
  coach: (() => {
    const band = () => `<path d="M-156 -112 Q0 -170 156 -112 L152 -80 Q0 -136 -152 -80Z" fill="#e8393b" stroke="${K}" stroke-width="7" stroke-linejoin="round"/>
      <path d="M-150 -98 Q0 -152 150 -98" stroke="#fff" stroke-width="7" fill="none"/>`;
    const whistle = (x = 0, y = 0, s = 1, r = 0) => `<g transform="translate(${x},${y}) rotate(${r}) scale(${s})"><rect x="-26" y="-14" width="40" height="28" rx="13" fill="#d7dde4" stroke="${K}" stroke-width="5"/>
      <rect x="8" y="-14" width="28" height="13" rx="4" fill="#d7dde4" stroke="${K}" stroke-width="5"/><circle cx="-8" cy="0" r="5" fill="${K}"/><circle cx="-30" cy="-12" r="7" fill="none" stroke="${K}" stroke-width="4"/></g>`;
    const stopwatch = (x = 0, y = 0, s = 1, r = 0, T = 0) => `<g transform="translate(${x},${y}) rotate(${r}) scale(${s})"><rect x="-8" y="-46" width="16" height="12" rx="3" fill="#9aa6b2" stroke="${K}" stroke-width="4"/>
      <circle r="34" fill="#ffd23b" stroke="${K}" stroke-width="6"/><circle r="24" fill="#fff" stroke="${K}" stroke-width="3"/>
      <path d="M0 0 L${Math.sin(T * 6) * 18} ${-Math.cos(T * 6) * 18}" stroke="#e8393b" stroke-width="4" stroke-linecap="round"/><circle r="3" fill="${K}"/></g>`;
    const clipboard = (x = 0, y = 0, s = 1, r = 0) => `<g transform="translate(${x},${y}) rotate(${r}) scale(${s})"><rect x="-40" y="-54" width="80" height="104" rx="8" fill="#b87a3e" stroke="${K}" stroke-width="6"/>
      <rect x="-30" y="-40" width="60" height="80" fill="#fff"/><path d="M-20 -24 h40 M-20 -10 h40 M-20 4 h26 M-20 18 h34" stroke="#8a9aaa" stroke-width="4"/>
      <rect x="-18" y="-62" width="36" height="16" rx="5" fill="#9aa6b2" stroke="${K}" stroke-width="5"/></g>`;
    const make = (o = {}) => ({ shirt: '#2f6fd6', hair: 'afro', hairc: '#2a1a10',
      hat: o.band === false ? undefined : band,
      chest: (n, h) => `<path d="M${n[0]} ${n[1] + 4} V${h[1] + 6}" stroke="#fff" stroke-width="6"/><path d="M${n[0]} ${n[1] + 4} V${h[1] + 6}" stroke="${K}" stroke-width="2" stroke-dasharray="4 5"/>
        <rect x="${n[0] - 7}" y="${n[1] + 40}" width="14" height="22" rx="4" fill="#d7dde4" stroke="${K}" stroke-width="3"/>
        <path d="M${n[0] - 50} ${n[1] + 20} L${h[0] - 52} ${h[1]} M${n[0] + 50} ${n[1] + 20} L${h[0] + 52} ${h[1]}" stroke="#fff" stroke-width="9" opacity=".9"/>
        ${o.whistle === false ? '' : `<path d="M${n[0] - 30} ${n[1] - 2} L${n[0] - 4} ${n[1] + 66} M${n[0] + 30} ${n[1] - 2} L${n[0] + 4} ${n[1] + 66}" stroke="#e8393b" stroke-width="5"/>${whistle(n[0] + 4, n[1] + 80, 0.9, 20)}`}` });
    return { voice: ['af_sarah', 1.05, 'en-us', 0.97, 1.0], make, style: make(), band, whistle, stopwatch, clipboard,
      prop: (p, f) => clipboard(p[0] + 20 * f, p[1] - 30, 1, 10 * f) };
  })(),
  zookeeper: {
    voice: ['am_adam', 1.0, 'en-us', 1.0, 1.0],
    style: { shirt: '#8a9a4a', hair: 'bald', stache: 0, glasses: 0,
      hat: () => `<ellipse cx="0" cy="-96" rx="176" ry="34" fill="#d8b878" stroke="${K}" stroke-width="7"/><path d="M-100 -100 Q-96 -190 0 -192 Q96 -190 100 -100Z" fill="#d8b878" stroke="${K}" stroke-width="7"/><rect x="-100" y="-128" width="200" height="22" fill="#7a5a2a"/>` },
    prop: p => S(p[0], p[1], 1, `<path d="M0 0 q40 -60 100 -40 q-50 0 -90 50z" fill="#ffe14a" stroke="${K}" stroke-width="6" stroke-linejoin="round"/><path d="M96 -42 l10 -6" stroke="#6b4a1a" stroke-width="7" stroke-linecap="round"/>`),
  },
};
module.exports = { JOBS };
