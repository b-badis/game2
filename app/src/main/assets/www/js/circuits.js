// The Grand Prix circuits: closed loops drawn as control points [x, z, height], and everything that stands on them.
export const HALF = 7.5;
// pool: scenery pieces in order of appearance (road = plain, set = landmark); sea: water outside; cut: shortcuts; jump: ramps; pads: speed strips; cross: what walks over the road
export const TRACKS = [
  { w: 0, name: 'ain', p: [[0, 40, 0], [0, -30, 0], [0, -120, 4], [-31, -160, 7], [-64, -120, 9], [-64, -30, 11], [-64, 0, 12], [-97, 38, 13], [-130, 0, 14], [-130, -90, 15], [-162, -130, 14], [-196, -90, 12], [-198, 10, 8], [-190, 80, 4], [-130, 112, 1], [-60, 108, 0], [-12, 92, 0]], cross: 'barrel', rows: 'road' },
  { w: 1, name: 'tunis', p: [[0, 0, 0], [0, -120, 0], [22, -178, 0], [80, -190, 1], [112, -150, 3], [88, -104, 4], [56, -70, 4], [76, -26, 3], [140, -20, 2], [196, -48, 1], [236, -6, 0], [214, 52, 0], [150, 62, 0], [100, 52, 0], [56, 84, 0], [12, 66, 0]], cross: 'cart', rows: 'road' },
  { w: 2, name: 'carthage', p: [[0, 0, 0], [0, -90, 0], [26, -140, 1], [28, -200, 3], [-12, -250, 4], [-78, -258, 5], [-134, -218, 6], [-142, -155, 6], [-108, -105, 5], [-108, -50, 4], [-152, -8, 2], [-154, 50, 1], [-102, 86, 0], [-45, 80, 0], [-8, 50, 0]], cross: 'jarbig', rows: 'road', sea: 1 },
  { w: 3, name: 'sidi', p: [[0, 0, 0], [0, -104, 4], [26, -164, 9], [84, -176, 13], [112, -134, 16], [86, -96, 17], [60, -60, 17], [86, -20, 16], [148, -40, 13], [196, -86, 9], [246, -58, 5], [244, 10, 2], [196, 50, 0], [130, 44, 0], [72, 66, 0], [18, 66, 0]], cross: 'catw', rows: 'road', sea: 1 },
  { w: 4, name: 'eljem', p: [[0, 0, 0], [0, -130, 0], [28, -195, 0], [92, -222, 1], [160, -198, 2], [190, -135, 2], [160, -80, 1], [172, -20, 0], [204, 50, 0], [168, 116, 0], [98, 132, 0], [30, 112, 0], [3, 60, 0]], cross: 'wheelb', rows: 'road' },
  { w: 5, name: 'djerba', p: [[0, 0, 0], [0, -80, 0], [-38, -130, 0], [-94, -112, 0], [-134, -142, 0], [-190, -158, 0], [-234, -116, 0], [-210, -60, 0], [-154, -36, 0], [-160, 18, 0], [-216, 48, 0], [-214, 106, 0], [-154, 130, 0], [-102, 98, 0], [-50, 102, 0], [-10, 64, 0]], cross: 'flamingo', rows: 'road', sea: 1 },
  { w: 6, name: 'sahara', p: [[0, 0, 0], [0, -170, 3], [38, -250, 7], [116, -282, 11], [194, -246, 9], [212, -168, 4], [276, -128, 2], [338, -66, 6], [318, 18, 10], [240, 42, 7], [172, 0, 3], [104, 6, 1], [76, 66, 0], [22, 66, 0]], cross: 'camel', rows: 'road' },
  { w: 7, name: 'oasis', p: [[0, 0, 0], [0, -110, 1], [-36, -170, 5], [-100, -170, 10], [-122, -122, 14], [-88, -84, 16], [-70, -40, 15], [-106, -2, 12], [-164, -26, 9], [-218, -66, 6], [-270, -24, 3], [-256, 44, 1], [-190, 66, 0], [-128, 44, 0], [-72, 72, 0], [-20, 74, 0]], cross: 'camel', rows: 'road' }];
/** ninth race: the medina the other way round, by night */
export const FINAL = { w: 1, name: 'final', p: TRACKS[1].p.map(([x, z, y]) => [-x, z, y]), cross: 'cart', rows: 'road', night: 1 };
/** tenth race: on brooms, over Carthage at sunset. fly = the riders choose their height and go through rings */
export const SKY = { w: 2, name: 'sky', p: [[0, 0, 0], [0, -110, 1], [34, -196, 3], [112, -226, 5], [180, -176, 6], [184, -92, 5], [236, -26, 3], [318, -40, 2], [366, 26, 1], [330, 104, 0], [244, 112, 0], [166, 62, 0], [88, 112, 0], [18, 84, 0]], cross: 'flamingo', rows: 'road', sea: 1, fly: 1, mood: 'sunset' };
export const CUPS = [[0, 1, 2], [3, 4, 5], [6, 7, 8]];
export const ALL = [...TRACKS, FINAL, SKY], ROAD = 9; /* the first nine are driven */
const cr = (a, b, c, d, t) => .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3);
/** centre line sampled every metre: position, direction, slope and curvature (positive = bends right) */
export function line(tr) {
  const P = tr.p, n = P.length, raw = []; for (let i = 0; i < n; i++) { const q = k => P[(i + k + n - 1) % n]; for (let j = 0; j < 60; j++) raw.push([0, 1, 2].map(a => cr(q(0)[a], q(1)[a], q(2)[a], q(3)[a], j / 60))); }
  const D = [0]; for (let i = 1; i <= raw.length; i++) { const a = raw[i - 1], b = raw[i % raw.length]; D.push(D[i - 1] + Math.hypot(b[0] - a[0], b[1] - a[1])); }
  const len = Math.round(D[raw.length] / 50) * 50, st = D[raw.length] / len, x = new Float32Array(len), z = new Float32Array(len), y = new Float32Array(len); let k = 0;
  for (let i = 0; i < len; i++) { const d = i * st; while (D[k + 1] < d) k++; const u = (d - D[k]) / (D[k + 1] - D[k]), a = raw[k], b = raw[(k + 1) % raw.length]; x[i] = a[0] + (b[0] - a[0]) * u; z[i] = a[1] + (b[1] - a[1]) * u; y[i] = a[2] + (b[2] - a[2]) * u; }
  const sm = (a, r, m) => { for (; m--;) { const c = Float32Array.from(a); for (let i = 0; i < len; i++) { let s = 0; for (let j = -r; j <= r; j++) s += c[(i + j + len) % len]; a[i] = s / (2 * r + 1); } } }; sm(x, 7, 2); sm(z, 7, 2); sm(y, 12, 2);
  const h = new Float32Array(len), g = new Float32Array(len), kp = new Float32Array(len), W = i => (i + len) % len; for (let i = 0; i < len; i++) { h[i] = Math.atan2(x[W(i + 1)] - x[W(i - 1)], -(z[W(i + 1)] - z[W(i - 1)])); g[i] = (y[W(i + 2)] - y[W(i - 2)]) / 4 / st; } for (let i = 0; i < len; i++) { let d = h[W(i + 2)] - h[W(i - 2)]; d = Math.atan2(Math.sin(d), Math.cos(d)); kp[i] = d / 4 / st; } sm(kp, 3, 2);
  return { len, st, x, z, y, h, g, k: kp };
}
