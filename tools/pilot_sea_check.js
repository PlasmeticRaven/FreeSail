// The measure of tools/pilot_sea_check.py (V-g36, the WebGL pilot's branch alone): node
// pilot_sea_check.js SHIPGL ASKINGS. The page's own client/shipgl.js carries each asking on to
// the next; per set of askings, the greatest difference from the server's carried values (as a
// share of each, or of 1 where it is smaller), her drawn roll's jump at each new asking, and the
// water's at points 100 and 300 m north and east of her middle, as a share of the sea's height.
global.window = { performance: { now: () => 0 } };
global.performance = window.performance;
const fs = require("fs");
const [shipgl, file] = process.argv.slice(2);
eval(fs.readFileSync(shipgl, "utf8"));
const G = window.ShipGL, deg = (x) => (x * 180) / Math.PI, out = {};
const pts = [[100, 0], [0, 100], [300, 0], [0, 300]];
const her = (x, h) => [x[0] * Math.cos(h) + x[1] * Math.sin(h), -x[0] * Math.sin(h) + x[1] * Math.cos(h)];
const height = (m, x) => {
  let h = 0;
  for (let i = 0; i < m.waves.n; i++) {
    const w = m.waves.w;
    h += w[4 * i + 3] * Math.cos(m.waves.ph[i] + w[4 * i + 2] * (w[4 * i] * x[0] + w[4 * i + 1] * x[1]));
  }
  return h;
};
for (const [set, A] of Object.entries(JSON.parse(fs.readFileSync(file, "utf8")))) {
  let agree = 0;
  const rolls = [], water = pts.map(() => []), heights = [];
  for (let i = 1; i < A.length; i++) {
    const a = A[i - 1], b = A[i], t = b.tick;
    const sa = G.seawayOf(a.sea, a.tick, a.heading, a.speed), sb = G.seawayOf(b.sea, b.tick, b.heading, b.speed);
    if (!sa || !sb) continue;
    const st = G.stateAt(sa, t), ms = G.motionServedAt(sa, t);
    for (const name of Object.keys(st.trains)) for (const k of ["m", "period_s", "from", "omega", "p", "q"]) {
      let d = st.trains[name][k] - b.sea.trains[name][k];
      if (k === "from") d = Math.atan2(Math.sin(d), Math.cos(d));
      agree = Math.max(agree, Math.abs(d) / Math.max(1, Math.abs(b.sea.trains[name][k])));
    }
    for (const k of ["roll_deg", "heave_m", "roll_period_s"]) agree = Math.max(agree, Math.abs(ms[k] - b.sea.motion[k]));
    const ma = G.seawayAt(sa, t), mb = G.seawayAt(sb, t);
    rolls.push(Math.abs(deg(mb.roll - ma.roll)));
    pts.forEach((x, j) => {
      const hb = height(mb, her(x, b.heading));
      water[j].push(Math.abs(hb - height(ma, her(x, a.heading))));
      heights.push(hb);
    });
  }
  const sig = 4 * Math.sqrt(heights.reduce((s, x) => s + x * x, 0) / heights.length) || 1;
  rolls.sort((p, q) => p - q);
  out[set] = {
    askings: A.length, ticks: [A[0].tick, A[A.length - 1].tick], agree: agree,
    roll_jump_deg: { median: rolls[Math.floor(rolls.length / 2)], p95: rolls[Math.floor(rolls.length * 0.95)], max: rolls[rolls.length - 1] },
    sea_height_m: sig, water_jump_share: Math.max(...water.map((w) => Math.max(...w))) / sig,
  };
}
console.log(JSON.stringify(out));
