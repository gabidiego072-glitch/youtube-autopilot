// The two pictures the marbles paint (drawn here by hand, as SVG): a kitten asleep and a tiger wide awake.
// node film3d/canicas/art.js  ->  kitten.png, tiger.png (620 x 1100)
const { chromium } = require('playwright'); const path = require('path');
const both = (f) => f(1) + `<g transform="translate(620,0) scale(-1,1)">${f(-1)}</g>`; // draws the left half and mirrors it
const svg = (defs, s) => `<svg xmlns="http://www.w3.org/2000/svg" width="620" height="1100" viewBox="0 0 620 1100"><defs>${defs}</defs>${s}</svg>`;
const star = (x, y, r, c) => `<path transform="translate(${x},${y}) scale(${r / 16})" d="M0 -16 L4 -5 L16 -4 L7 4 L10 16 L0 9 L-10 16 L-7 4 L-16 -4 L-4 -5Z" fill="${c}"/>`;

const kitten = svg(`<radialGradient id="bg" cx="50%" cy="45%" r="75%"><stop offset="0" stop-color="#1d8fb8"/><stop offset="1" stop-color="#0b2f6b"/></radialGradient>
  <radialGradient id="fur" cx="50%" cy="40%" r="62%"><stop offset="0" stop-color="#ffb347"/><stop offset="1" stop-color="#f0761c"/></radialGradient>`, `
  <rect width="620" height="1100" fill="url(#bg)"/>
  ${star(90, 110, 34, '#ffe169')}${star(310, 70, 24, '#fff3b0')}${star(520, 130, 38, '#ffe169')}${star(60, 330, 20, '#fff3b0')}${star(575, 340, 22, '#fff3b0')}
  <path d="M60 1100 Q50 860 150 780 L470 780 Q570 860 560 1100Z" fill="#ef7a1f"/><path d="M200 1100 Q190 900 310 850 Q430 900 420 1100Z" fill="#fff0d8"/>
  ${both(() => `<path d="M70 520 Q60 330 100 225 Q215 270 285 385Z" fill="#ef7a1f"/><path d="M112 440 Q106 340 126 292 Q190 325 228 385Z" fill="#ff8fa3"/>`)}
  <path d="M310 330 Q600 330 590 630 Q575 900 310 905 Q45 900 30 630 Q20 330 310 330Z" fill="url(#fur)"/>
  <path d="M310 335 Q292 420 310 500 Q328 420 310 335Z" fill="#c94f10"/>${both(() => `<path d="M215 350 Q222 420 262 470 Q258 400 240 345Z" fill="#c94f10"/><path d="M36 590 Q100 600 140 640 Q90 640 34 640Z M40 700 Q100 690 150 705 Q100 725 48 750Z" fill="#c94f10"/>`)}
  <path d="M310 640 Q440 640 455 760 Q440 880 310 885 Q180 880 165 760 Q180 640 310 640Z" fill="#fff0d8"/>
  ${both(() => `<ellipse cx="125" cy="745" rx="52" ry="36" fill="#ff7d6e"/><path d="M95 585 Q165 690 245 600" stroke="#2a1420" stroke-width="27" fill="none" stroke-linecap="round"/><path d="M92 590 L58 622 M118 622 L92 662" stroke="#2a1420" stroke-width="17" stroke-linecap="round"/>`)}
  <path d="M265 690 Q310 672 355 690 Q345 735 310 748 Q275 735 265 690Z" fill="#ff5f7a"/>
  <path d="M310 745 Q308 805 245 800 M310 745 Q312 805 375 800" stroke="#2a1420" stroke-width="20" fill="none" stroke-linecap="round"/>
  ${both(() => `<path d="M60 805 L190 785 M70 865 L195 820" stroke="#fffbe8" stroke-width="11" stroke-linecap="round"/>`)}`);

const tiger = svg(`<radialGradient id="bg" cx="50%" cy="50%" r="75%"><stop offset="0" stop-color="#d01e4b"/><stop offset="1" stop-color="#3b0a45"/></radialGradient>
  <radialGradient id="fur" cx="50%" cy="38%" r="62%"><stop offset="0" stop-color="#ffa21f"/><stop offset="1" stop-color="#ee5f0a"/></radialGradient>
  <radialGradient id="eye" cx="50%" cy="50%" r="55%"><stop offset="0" stop-color="#e8ff5c"/><stop offset=".55" stop-color="#3fe07a"/><stop offset="1" stop-color="#0a8f5a"/></radialGradient>`, `
  <rect width="620" height="1100" fill="url(#bg)"/>
  <path d="M0 1100 V880 Q90 800 150 800 L470 800 Q530 800 620 880 V1100Z" fill="#ea650f"/><path d="M190 1100 Q200 900 310 860 Q420 900 430 1100Z" fill="#fff6e6"/>
  ${both(() => `<path d="M0 930 Q90 900 170 935 Q80 950 0 990Z M0 1030 Q90 1000 185 1020 Q90 1050 0 1090Z" fill="#1a0b12"/>
    <circle cx="112" cy="225" r="92" fill="#1a0b12"/><circle cx="118" cy="238" r="55" fill="#fff6e6"/>
    <path d="M150 730 Q40 760 0 850 Q-10 700 20 620Z" fill="#fff6e6"/>`)}
  <path d="M310 165 Q590 165 598 500 Q600 690 520 800 Q430 905 310 905 Q190 905 100 800 Q20 690 22 500 Q30 165 310 165Z" fill="url(#fur)"/>
  ${both(() => `<path d="M60 640 Q130 640 190 720 Q180 850 230 890 Q110 850 70 740Z" fill="#fff6e6"/><path d="M95 345 Q170 290 262 372 Q200 385 150 420 Q120 390 95 345Z" fill="#fff6e6"/>
    <path d="M300 175 Q285 250 305 330 L310 330 V175Z M210 185 Q225 260 285 310 Q262 235 258 172Z M130 225 Q165 290 245 320 Q190 260 172 205Z" fill="#1a0b12"/>
    <path d="M28 420 Q90 430 120 480 Q75 465 24 485Z M22 540 Q80 535 118 575 Q70 575 26 605Z M40 670 Q95 655 135 690 Q90 700 62 735Z M85 780 Q130 760 165 790 Q140 800 120 830Z" fill="#1a0b12"/>
    <path d="M95 500 Q150 410 268 505 Q240 580 165 575 Q115 560 95 500Z" fill="#1a0b12"/><path d="M118 500 Q165 440 248 508 Q222 556 170 552 Q135 542 118 500Z" fill="url(#eye)"/><circle cx="186" cy="500" r="27" fill="#0a0508"/><circle cx="197" cy="484" r="11" fill="#fff"/>`)}
  <path d="M262 500 Q240 640 232 680 Q310 650 388 680 Q380 640 358 500 Q310 470 262 500Z" fill="#ff9a1e"/>
  <path d="M230 680 Q310 640 390 680 Q470 700 462 790 Q440 880 310 888 Q180 880 158 790 Q150 700 230 680Z" fill="#fff6e6"/>
  <path d="M240 672 Q310 640 380 672 Q372 730 310 750 Q248 730 240 672Z" fill="#ff5f7a" stroke="#1a0b12" stroke-width="12"/>
  <path d="M310 748 V788 Q290 830 215 812 M310 788 Q330 830 405 812" stroke="#1a0b12" stroke-width="20" fill="none" stroke-linecap="round"/>
  ${both(() => `<circle cx="205" cy="748" r="9" fill="#1a0b12"/><circle cx="240" cy="772" r="9" fill="#1a0b12"/><circle cx="195" cy="785" r="9" fill="#1a0b12"/>`)}`);
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 620, height: 1100 } });
  for (const [n, s] of [['kitten', kitten], ['tiger', tiger]]) { await p.setContent(`<body style="margin:0">${s}</body>`); await p.screenshot({ path: path.join(__dirname, n + '.png') }); }
  await b.close(); })();
