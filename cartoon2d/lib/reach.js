// Do the hands and feet really arrive? Lists every IK target of the episode that a limb misses by more than 10 px.
// usage (inside an episode folder): node ../../lib/reach.js     (about a second for a whole episode)
const path = require('path'); const R = require('./rig2.js'); const real = R.draw; const worst = {}; let T = 0;
R.draw = st => { const r = real(st), s = st.s; const note = (k, d) => { if (d > 10 && !(worst[k]?.d > d)) worst[k] = { d, t: T }; };
  const name = `${(st.style && st.style.shirt) || '?'}`;
  for (const k of ['l', 'r']) {
    if (st.ik && st.ik[k]) note(`shot ${shotOf(T)} ${name} hand ${k}`, Math.hypot(r[k + 'hand'][0] - st.ik[k][0], r[k + 'hand'][1] - st.ik[k][1]));
    if (st.legIk && st.legIk[k]) note(`shot ${shotOf(T)} ${name} foot ${k}`, Math.hypot(st.x + (k === 'l' ? -20 : 20) * s - st.legIk[k][0], st.y - (165 - st.pose.crouch) * s - st.legIk[k][1]) - 167.5 * s);
  } return r; };
const F = require(path.resolve('film.js'));
function shotOf(t) { let i = 0; F.SH.forEach((q, k) => { if (t >= q.start - 1e-6) i = k; }); return i; }
for (let i = 0; i < F.TOTAL * 30; i++) { T = i / 30; F.frame(T); }
for (const [k, v] of Object.entries(worst)) console.log(`${k}: ${v.d.toFixed(0)} px short at ${v.t.toFixed(2)} s`);
console.log(Object.keys(worst).length ? 'move the target closer, or the body' : 'every hand and foot arrives');
