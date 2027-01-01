// Scenery: every world is a set of 50 m chunks, built once at load time and recycled along the track.
import { T, U, V3, C, surf, tex } from './gfx.js';
import A from './atlas.js';
export const L = 50;
const rnd = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t;
// value noise, periodic in z over one chunk so neighbouring chunks always meet
const H = (x, z, s) => { const v = Math.sin(x * 127.1 + z * 311.7 + s * 74.7) * 43758.5453; return v - Math.floor(v); };
function noise(x, z, f, s) { const P = Math.round(L / f); x /= f; z /= f; const a = Math.floor(x), b = Math.floor(z), u = ss(0, 1, x - a), v = ss(0, 1, z - b), m = q => ((q % P) + P) % P; return mix(mix(H(a, m(b), s), H(a + 1, m(b), s), u), mix(H(a, m(b + 1), s), H(a + 1, m(b + 1), s), u), v) * 2 - 1; }

/** Collects triangles for one material. */
class Geo {
  constructor() { this.p = []; this.n = []; this.u = []; this.c = []; this.i = []; }
  v(p, n, u, c) { this.p.push(...p); this.n.push(...n); this.u.push(...u); this.c.push(c[0], c[1], c[2], c[3] ?? 0); return this.p.length / 3 - 1; }
  quad(a, b, c, d, uv, col = [1, 1, 1, 0], col2 = col) { // a b = bottom, c d = top (counter-clockwise)
    const e = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], f = [d[0] - a[0], d[1] - a[1], d[2] - a[2]]; let n = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]]; const l = Math.hypot(...n) || 1; n = n.map(x => x / l);
    const i = this.v(a, n, [uv[0], uv[1]], col); this.v(b, n, [uv[2], uv[1]], col); this.v(c, n, [uv[2], uv[3]], col2); this.v(d, n, [uv[0], uv[3]], col2); this.i.push(i, i + 1, i + 2, i, i + 2, i + 3);
  }
  /** box with world-scaled uv; s = metres per texture tile */
  box(x0, y0, z0, x1, y1, z1, s = 4, col = [1, 1, 1, 0], low = col) {
    const q = (a, b, c, d, u, v, w, h) => this.quad(a, b, c, d, [u / s, v / s, (u + w) / s, (v + h) / s], low, col), X = x1 - x0, Y = y1 - y0, Z = z1 - z0;
    q([x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1], x0, y0, X, Y); q([x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0], x0, y0, X, Y); q([x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1], z0, y0, Z, Y); q([x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0], z0, y0, Z, Y);
    this.quad([x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0], [x0 / s, z0 / s, x1 / s, z1 / s], col); this.quad([x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1], [x0 / s, z0 / s, x1 / s, z1 / s], low.map((q, i) => i < 3 ? q * .6 : q));
  }
  geo() { const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(this.n, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(this.u, 2)); g.setAttribute('acol', new T.BufferAttribute(new Uint8Array(this.c.map(x => Math.min(255, Math.max(0, x * 255)))), 4, true)); g.setIndex(this.i); return g; }
}
const col = (v, a = 0) => [v, v, v, a];
/** upright plant card; k tints it, sway = wind at the top */
function plant(g, name, x, y, z, h, k = 1, yaw = 0, sway = .5) { const [a, b, c, d, w0, h0] = A[name], w = w0 * h / h0 / 2, X = Math.cos(yaw) * w, Z = -Math.sin(yaw) * w, f = Math.random() < .5, q = typeof k === 'number' ? [k, k, k] : k, s = q.map(v => v * .62); g.quad([x - X, y, z - Z], [x + X, y, z + Z], [x + X, y + h, z + Z], [x - X, y + h, z - Z], f ? [c, b, a, d] : [a, b, c, d], [...s, 0], [...q, sway]); }
/** masonry arch spanning x0..x1, front face at z1 and back at z0 */
function arch(g, x0, x1, spring, rise, top, z0, z1, s = 4, c = 1, seg = 18) {
  const cx = (x0 + x1) / 2, r = (x1 - x0) / 2, pt = i => { const a = Math.PI * (1 - i / seg); return [cx + r * Math.cos(a), spring + rise * Math.sin(a)]; };
  for (let i = 0; i < seg; i++) { const [a, b] = pt(i), [d, e] = pt(i + 1), k = col(c), lo = col(c * .78);
    g.quad([a, b, z1], [d, e, z1], [d, top, z1], [a, top, z1], [0, 0, 0, 0], lo, k); let n = g.u.length; g.u.splice(n - 8, 8, a / s, b / s, d / s, e / s, d / s, top / s, a / s, top / s);
    g.quad([d, e, z0], [a, b, z0], [a, top, z0], [d, top, z0], [0, 0, 0, 0], lo, k); n = g.u.length; g.u.splice(n - 8, 8, d / s, e / s, a / s, b / s, a / s, top / s, d / s, top / s);
    const q = i * r * 3.14 / seg / s; g.quad([a, b, z0], [d, e, z0], [d, e, z1], [a, b, z1], [q, z0 / s, q + r * 3.14 / seg / s, z1 / s], col(c * .42), col(c * .6)); }
}
const M = {}; let P;
export function materials(props) {
  P = props; const t = tex, n = (k) => t(k, false);
  const wall = t('wall'), wn = n('wall_n'), rock = t('rock'), rn = n('rock_n'), grass = t('grass'), mud = t('mud'), pl = t('plants', true, false), pk = t('planks');
  Object.assign(M, {
    plants: surf({ map: pl, alpha: 1, double: 1, gloss: 0 }), plantsJ: surf({ map: pl, alpha: 1, double: 1, tint: C(.62, .78, .66) }), ground: surf({ map: grass, map2: rock, nmap: rn, bump: .8, gloss: .22, scale: .16 }), groundJ: surf({ map: mud, map2: rock, nmap: rn, bump: .9, gloss: .55, scale: .2, tint: C(.62, .68, .55) }),
    wall: surf({ map: wall, nmap: wn, bump: 1.1, gloss: .5 }), cobble: surf({ map: t('cobble'), nmap: n('cobble_n'), bump: .85, gloss: .6, tint: C(.50, .50, .52) }), brick: surf({ map: t('brick'), nmap: n('brick_n'), gloss: .25 }), stone: surf({ map: t('stone'), nmap: n('stone_n'), gloss: .35, bump: .7 }),
    roof: surf({ map: t('roof'), nmap: n('roof_n'), gloss: .35 }), facade: surf({ map: t('facades', true, false), gloss: .18 }), planks: surf({ map: pk, gloss: .35, tint: C(.55, .54, .52) }), bark: surf({ map: t('bark'), gloss: .25 }), cloth: surf({ cloth: 1, double: 1, gloss: .05 }), prop: surf({ prop: 1 }), propD: surf({ prop: 1, double: 1 }), rockP: surf({ map: rock, box: 1, scale: .45, gloss: .5, tint: C(.46, .47, .47) }), rockJ: surf({ map: rock, box: 1, scale: .45, gloss: .6, tint: C(.36, .42, .31) }),
    wood: surf({ map: t('bark'), box: 1, scale: .6, gloss: .4 }),
  }); return M;
}
class Chunk {
  constructor(seed) { this.g = {}; this.r = rnd(seed); this.seed = seed; this.lamps = []; this.put = []; }
  m(k) { return this.g[k] ||= new Geo(); }
  prop(name, x, y, z, s = 1, ry = 0, mat = 'prop') { this.put.push([name, x, y, z, s, ry, mat]); }
  build() {
    const o = new T.Group(), by = {}; for (const k in this.g) { const m = new T.Mesh(this.g[k].geo(), M[k]); m.frustumCulled = false; m.userData.small = k.startsWith('plants'); o.add(m); }
    for (const q of this.put) (by[q[0] + '|' + q[6]] ||= []).push(q); const E = new T.Object3D();
    for (const k in by) { const [n, mt] = k.split('|'), im = new T.InstancedMesh(P[n].geo, M[mt], by[k].length); by[k].forEach(([, x, y, z, s, r], i) => { E.position.set(x, y, z); E.rotation.set(0, r, 0); E.scale.setScalar(s); E.updateMatrix(); im.setMatrixAt(i, E.matrix); }); im.frustumCulled = false; o.add(im); }
    o.userData.lamps = this.lamps; return o;
  }
}
/** cross-section terrain. h(x,z) height, a(x,z,slope) 1 = grass/mud, 0 = rock */
function terrain(c, mat, xs, h, tone, nz = 26) {
  const g = c.m(mat), N = xs.length, b = g.p.length / 3; 
  for (let j = 0; j <= nz; j++) for (const x of xs) { const z = -L * j / nz, e = .5, y = h(x, z), dx = (h(x + e, z) - h(x - e, z)), dz = (h(x, z + e) - h(x, z - e)), l = Math.hypot(dx, 1, dz), ny = 1 / l, [k, a] = tone(x, y, z, ny); g.v([x, y, z], [-dx / l, ny, -dz / l], [x + y * .6, z], [k, k, k, a]); }
  for (let j = 0; j < nz; j++) for (let i = 0; i < N - 1; i++) { const q = b + j * N + i; g.i.push(q, q + 1, q + N, q + 1, q + N + 1, q + N); }
}
const edge = z => Math.sin(Math.PI * Math.min(1, Math.max(0, -z / L))) ** .6; // 0 at both chunk ends
const XS = (i, o) => { const a = []; for (const s of [-1, 1]) for (let k = 0; k <= 17; k++) a.push(s * (i + (o - i) * (k / 17) ** 2.1)); return a.sort((a, b) => a - b); };

// ---------------------------------------------------------------- Highlands
function hlHeight(seed) { return (x, z) => { const a = Math.abs(x), s = Math.sign(x), m = s > 0 ? 3 : 9, e = edge(z), b = 8 + .9 * noise(s * 5, z, 10, m) + .8 * e * noise(s * 5, z, 5, seed + m), t = a - b; let h = t < 0 ? -1.6 - t * t * .01 : -1.6 + 3.1 * ss(-.4, 2.2, t) + .42 * Math.max(0, t - 1.5) + .0022 * Math.max(0, t - 6) ** 2; h += (1.1 * noise(x, z, 12.5, 4) + .5 * noise(x, z, 5, 5) + e * (2.2 * noise(x, z, 12.5, seed) + .7 * noise(x, z, 5, seed + 1))) * ss(.5, 9, t); return h; }; }
function highland(seed, kind) {
  const c = new Chunk(seed), r = c.r, h0 = hlHeight(seed), road = kind === 'road', h = road ? (x, z) => { const a = Math.abs(x); return a < 5.6 ? -.15 : Math.max(-.1, .25 * (a - 5.6) + .006 * (a - 5.6) ** 2 + (1 + edge(z)) * noise(x, z, 12.5, seed) * .9 * ss(6, 16, a) + .3 * noise(x, z, 5, seed + 2) * ss(5.6, 8, a)) * (x > 0 ? .7 : 1.25) } : h0;
  terrain(c, 'ground', road ? [-120, -80, -55, -40, -30, -23, -18, -14, -11, -9, -7.4, -6.3, -5.2, 5.2, 6.3, 7.4, 9, 11, 14, 18, 23, 30, 40, 55, 80, 120] : XS(5.5, 125), h, (x, y, z, n) => [Math.min(1, .82 + .22 * noise(x, z, 5, 21)) * (y < .35 ? .5 : 1), ss(.62, .86, n + .22 * noise(x, z, 5, 8)) * ss(.5, 1.5, road ? 2 : y)]);
  const g = c.m('plants'), spot = (x0, x1) => { const s = r() < .5 ? -1 : 1; return s * mix(x0, x1, r() ** 1.4); }, k = () => .78 + r() * .45;
  if (road) {
    const q = c.m('cobble'); for (let j = 0; j < 16; j++) for (let i = 0; i < 6; i++) { const X = -5.2 + i * 10.4 / 6, X2 = X + 10.4 / 6, z = -j * L / 16, z2 = z - L / 16, cr = x => .06 - .006 * x * x, e = x => col(mix(.62, 1.05, ss(5.2, 2.5, Math.abs(x)))); q.quad([X, cr(X), z], [X2, cr(X2), z], [X2, cr(X2), z2], [X, cr(X), z2], [X / 3.4, -z / 3.4, X2 / 3.4, -z2 / 3.4], col(.95)); const n = q.c.length; [X, X2, X2, X].forEach((x, i) => q.c.splice(n - 16 + i * 4, 3, ...e(x).slice(0, 3))); }
    for (const s of [-1, 1]) { const w = c.m('wall'); for (let j = 0; j < 10; j++) { const z = -j * 5, d = .05 * Math.sin(j * 2.1 + seed), t = 1.15 + .14 * Math.sin(j * 1.7 + seed * 2), x0 = s * 5.35 + d, x1 = x0 + s * .62; w.box(Math.min(x0, x1), -.3, z - 5.02, Math.max(x0, x1), t, z, 3, col(1.05), col(.55)); for (let i = 0; i < 9; i++) { const zz = z - .55 * i - .3; w.box(Math.min(x0, x1) - .06, t - .02, zz - .25, Math.max(x0, x1) + .06, t + .18 + .09 * r(), zz + .24, 1.7, col(.8 + .35 * r())); } } }
    for (let i = 0; i < 2; i++) { const s = i ? 1 : -1, z = -9 - i * 25; c.prop('lamp', s * 4.75, 0, z, .92, 0); c.lamps.push([s * 4.75, 2.45, z]); }
    for (let i = 0; i < 46; i++) { const x = spot(6.3, 15), z = -r() * L; plant(g, ['grass1', 'heather', 'fern', 'bush1', 'bush2'][r() * 5 | 0], x, h(x, z) - .1, z, .8 + r() * 1.0, k(), r() - .5, .15); }
    for (let i = 0; i < 46; i++) { const s = i % 2 ? 1 : -1, z = -r() * L; plant(g, 'grass1', s * (4.85 + r() * .35), 0, z, .28 + r() * .3, k(), r() - .5, .08); }
  } else {
    for (let i = 0; i < 24; i++) { const x = spot(7, 13.5), z = -r() * L; c.prop('rock' + (1 + r() * 3 | 0), x, Math.max(-.5, h(x, z) - .35), z, .55 + r() * 1.5, r() * 6, 'rockP'); }
    for (let i = 0; i < 90; i++) { const x = spot(9.8, 30), z = -r() * L, y = h(x, z); if (y > .4) plant(g, ['grass1', 'heather', 'fern', 'bush1', 'bush2', 'heather'][r() * 6 | 0], x, y - .12, z, (.9 + r() * 1.1) * (1 + Math.abs(x) * .018), k(), r() * .8 - .4, .15); }
  }
  for (let i = 0; i < 34; i++) { const x = spot(road ? 9 : 14, 85), z = -r() * L; plant(g, ['conifer1', 'conifer2', 'conifer1', 'broad1', 'broad2'][r() * 5 | 0], x, h(x, z) - .4, z, 7 + r() * 9, k(), r() * .5 - .25, .7); }
  if (kind === 'viaduct') { const w = c.m('wall'), z = -28, top = 27; for (const x of [-60, -40, -20, 0, 20, 40, 60].map(v => v)) { arch(w, x - 8, x + 8, 15, 8, top, z - 3, z + 3, 4.5, 1); w.box(x + 8, -4, z - 3.3, x + 12, 15.5, z + 3.3, 4.5, col(1), col(.6)); w.box(x + 8, 15.5, z - 3, x + 12, top, z + 3, 4.5, col(1)); w.box(x + 7.6, 14.9, z - 3.6, x + 12.4, 15.6, z + 3.6, 2, col(1.1)); } w.box(-52, top, z - 3.5, 72, top + .6, z + 3.5, 3, col(1.15)); w.box(-52, top + .6, z + 2.9, 72, top + 1.7, z + 3.4, 3, col(.95)); for (let i = 0; i < 9; i++) plant(g, 'vines', -28 + r() * 60, 15 + r() * 5, z + 3.1, 5 + r() * 5, k(), 0, 0); }
  if (kind === 'bridge') { const w = c.m('wall'), z = -26, y = road ? 4.3 : 3.6, X = road ? 5.9 : 9.4; arch(w, -X, X, road ? 2 : 1, y, y + 3.2, z - 3, z + 3, 3.6, 1); w.box(-X - 16, -3, z - 3, -X, y + 3.2, z + 3, 3.6, col(1), col(.6)); w.box(X, -3, z - 3, X + 16, y + 3.2, z + 3, 3.6, col(1), col(.6)); w.box(-X - 16, y + 3.2, z + 2.4, X + 16, y + 4.1, z + 3.1, 3, col(1.1)); for (let i = 0; i < 6; i++) plant(g, 'vines', -X + r() * X * 2, y - .2 + r(), z + 3.15, 3 + r() * 1.3, k(), 0, .1); for (const s of [-1, 1]) { c.prop('lamp', s * (X - 1.2), y + 3.2, z + 2.9, .8); } }
  return c;
}
// ---------------------------------------------------------------- Canal city
const FUV = (k, n = 1) => { const a = (k % 2) * .5, b = k < 2 ? .5 : 0; return [a + .0012, b + .001, a + .4988, b + .499]; };
function house(c, s, x, z, w, h, d, k, rich = true) { // front at |x| facing the canal, from z to z-w
  const f = c.m('facade'), ro = c.m('roof'), X = s * x, B = s * (x + d), u = FUV(k), y0 = -.45, lo = rich ? [.50, .52, .50, 0] : col(.8), hi = col(1); const q = (a, b, v) => f.quad(a, b, [b[0], h, b[2]], [a[0], h, a[2]], v, hi, hi);
  const fr = s > 0 ? [[X, 0, z - w], [X, 0, z]] : [[X, 0, z], [X, 0, z - w]], m = y0 + 3.2; f.quad([fr[0][0], y0, fr[0][2]], [fr[1][0], y0, fr[1][2]], [fr[1][0], m, fr[1][2]], [fr[0][0], m, fr[0][2]], [u[0], u[1], u[2], mix(u[1], u[3], 3.2 / (h - y0))], lo, hi); f.quad([fr[0][0], m, fr[0][2]], [fr[1][0], m, fr[1][2]], [fr[1][0], h, fr[1][2]], [fr[0][0], h, fr[0][2]], [u[0], mix(u[1], u[3], 3.2 / (h - y0)), u[2], u[3]], hi, hi);
  const near = s > 0 ? [[X, y0, z], [B, y0, z]] : [[B, y0, z], [X, y0, z]]; c.m('brick').quad(near[0], near[1], [near[1][0], h, z], [near[0][0], h, z], [0, 0, d / 2.6, h / 2.6], col(.55), col(.9)); q([near[1][0], y0, z - w], [near[0][0], y0, z - w], u);
  const bk = s > 0 ? [[B, y0, z], [B, y0, z - w]] : [[B, y0, z - w], [B, y0, z]]; q(bk[0], bk[1], FUV((k + 1) % 4));
  const e = .55, rh = 2.1 + w * .1, a = X - s * e, b = B + s * e, z0 = z + .18, z1 = z - w - .18, mx = (X + B) / 2, ry = h + rh, v = Math.hypot(d / 2 + e, rh) / 3.2, W = w / 3.2; // gable along the canal
  const sl = (x0, flip) => flip ? ro.quad([x0, h - .15, z1], [x0, h - .15, z0], [mx, ry, z0], [mx, ry, z1], [0, 0, W, v], col(.8), col(1.1)) : ro.quad([x0, h - .15, z0], [x0, h - .15, z1], [mx, ry, z1], [mx, ry, z0], [0, 0, W, v], col(.8), col(1.1)); sl(a, s > 0); sl(b, s < 0);
  for (const [zz, o] of [[z, 1], [z - w, -1]]) { const g = c.m('brick'), xa = Math.min(X, B), xb = Math.max(X, B), n = [0, 0, o], i = g.v([xa, h - .1, zz], n, [0, 0], col(.9)); g.v([xb, h - .1, zz], n, [d / 2.6, 0], col(.9)); g.v([mx, ry - .1, zz], n, [d / 5.2, rh / 2.6], col(.9)); o > 0 ? g.i.push(i, i + 1, i + 2) : g.i.push(i, i + 2, i + 1); }
  for (let i = 0; i < 1 + c.r() * 2; i++) { const cx = mix(X, B, .2 + .6 * c.r()), cz = z - 1 - c.r() * (w - 2); c.m('brick').box(cx - .45, h, cz - .4, cx + .45, ry + .9, cz + .4, 2.6, col(.85)); c.m('roof').box(cx - .6, ry + .9, cz - .55, cx + .6, ry + 1.1, cz + .55, 3, col(.8)); }
}
function city(seed, kind) {
  const c = new Chunk(seed), r = c.r, g = c.m('plants'), wide = kind === 'basin', HW = wide ? 15 : 6.9;
  for (const s of [-1, 1]) { const S0 = c.m('stone'); S0.box(Math.min(s * 7.0, s * 95), -1, -L, Math.max(s * 7.0, s * 95), .55, 0, 2.4, col(.72), col(.3)); if (wide) { for (let i = 0; i < 4; i++) c.prop('lamp', s * 8, .55, -6 - i * 12, 1.1); for (let i = 0; i < 7; i++) plant(g, r() < .6 ? 'flowers' : 'bush1', s * (13 + r()), .5, -3 - i * 7, 1.3 + r() * .5, .9, s * .9, .1); }
    let z = 0; while (z > -L + .1) { let w = [10, 8.3, 12, 9][r() * 4 | 0]; if (-z + w > L - 7) w = L + z; const jut = r() < .35 ? 0 : .5 * r(), h = 11.5 + r() * 5; house(c, s, HW + jut, z, w, h, 11, r() * 4 | 0);
      const X = s * (HW + jut);
      if (r() < .5) { const y = 4 + (r() < .5 ? 0 : 3.6) * h / 14, zz = z - w / 2, d = s * .95; const S = c.m('stone'); S.box(Math.min(X, X - d), y - .22, zz - 1.7, Math.max(X, X - d), y, zz + 1.7, 2, col(1.1)); for (let i = 0; i <= 12; i++) { const q = zz - 1.6 + i * 3.2 / 12; S.box(X - d + s * .05 - .05, y, q - .05, X - d + s * .05 + .05, y + .8, q + .05, 2, col(1)); } S.box(X - d + s * .05 - .1, y + .8, zz - 1.7, X - d + s * .05 + .1, y + .95, zz + 1.7, 2, col(1.15)); for (let i = 0; i < 6; i++) plant(g, 'flowers', X - d - s * .05, y + .4, zz - 1.4 + i * .56, .75, .85 + r() * .4, 1.57 - s * .5, .05); }
      if (r() < .3) { const y = 3.1, zz = z - w / 2, d = s * 1.5, cl = [[.55, .09, .06], [.75, .66, .5], [.12, .26, .22]][r() * 3 | 0], k = c.m('cloth'); for (let i = 0; i < 6; i++) { const q = zz - 1.5 + i * .5, v = i % 2 ? [.78, .72, .62, 0] : [...cl, 0]; s > 0 ? k.quad([X - d, y - .8, q], [X - d, y - .8, q + .5], [X, y, q + .5], [X, y, q], [0, 0, 1, 1], v) : k.quad([X - d, y - .8, q + .5], [X - d, y - .8, q], [X, y, q], [X, y, q + .5], [0, 0, 1, 1], v); } }
      z -= w; }
    for (let i = 0; i < 7; i++) { const zz = -3 - i * 7 - r() * 2, x = s * (6.9 - .75 - r() * .5), t = .15 * r() - .07, q = c.m('planks'), hh = 2.2 + r() * 1.4, red = r() < .4; for (let j = 0; j < 7; j++) q.box(x - .1 + t * j * .2, -1.5 + j * (hh + 1.5) / 7, zz - .1, x + .1 + t * j * .2, -1.5 + (j + 1) * (hh + 1.5) / 7, zz + .1, 1.2, red ? (j % 2 ? [1.0, .25, .2, 0] : [1.3, 1.25, 1.2, 0]) : col(j < 3 ? .5 : .9)); }
    if (r() < .75) c.prop(r() < .5 ? 'boat' : 'gondola', s * 5.6, .0, -12 - r() * 26, .8, r() * .1 - .05 + (r() < .5 ? Math.PI : 0), 'propD');
    // back rows: seen from the air, and between roofs
    for (let row = 0; row < 3; row++) { let z = 0, x = HW + 12.5 + row * 15 + (row > 0 ? 3 : 0); while (z > -L + .1) { let w = 9 + r() * 9; if (-z + w > L - 9) w = L + z; house(c, s, x + r(), z, w, 11 + r() * 7, 11, r() * 4 | 0, false); z -= w; } }
  }
  const line = (z, y) => { const k = c.m('cloth'), n = 9; for (let i = 0; i < n; i++) { const x = -HW + 1.2 + i * (HW * 2 - 2.4) / n, x2 = x + .75 + r() * .45, sag = a => y - 1.1 * (1 - (a / HW) ** 2), d = .7 + r() * .7, v = [[.82, .80, .74], [.70, .28, .22], [.30, .40, .52], [.80, .66, .35], [.85, .83, .8]][r() * 5 | 0]; if (r() < .85) k.quad([x, sag(x) - d, z], [x2, sag(x2) - d, z], [x2, sag(x2), z], [x, sag(x), z], [0, 0, 1, 1], [...v.map(q => q * .85), 1], [...v, 0]); k.quad([x, sag(x) - .015, z], [x + 1.6, sag(x + 1.6) - .015, z], [x + 1.6, sag(x + 1.6) + .015, z], [x, sag(x) + .015, z], [0, 0, 1, 1], [.15, .14, .13, 0]); } };
  if (!wide) for (let i = 0; i < 2; i++) if (r() < .8) line(-8 - i * 22 - r() * 8, 7.2 + r() * 2);
  if (kind === 'bridge') { const z = -30, b = c.m('brick'), st = c.m('stone'); arch(b, -6.9, 6.9, .9, 3.2, 5.4, z - 2.2, z + 2.2, 2.4, 1); st.box(-7.2, 5.4, z - 2.5, 7.2, 5.65, z + 2.5, 2, col(1.1)); for (const q of [z - 2.3, z + 2.1]) { st.box(-7.2, 6.45, q - .05, 7.2, 6.65, q + .3, 2, col(1.15)); for (let i = 0; i <= 24; i++) st.box(-7.05 + i * .585, 5.65, q, -6.9 + i * .585, 6.45, q + .2, 2, col(.95)); } const sg = 22; for (let i = 0; i < sg; i++) { const a = Math.PI * (1 - i / sg), d = Math.PI * (1 - (i + 1) / sg), p = (t, k) => [(6.9 + k) * Math.cos(t), .9 + (3.2 + k) * Math.sin(t), z + 2.28]; st.quad(p(a, 0), p(d, 0), p(d, .42), p(a, .42), [0, 0, .3, .3], col(.9), col(1.15)); } for (let i = 0; i < 5; i++) plant(g, 'flowers', -5 + i * 2.5, 6.2, z + 2.5, .9, 1, 0, .05); }
  if (kind === 'tunnel') { const b = c.m('brick'), z1 = -8, z0 = -34; arch(b, -6.9, 6.9, 1.4, 4.2, 15.5, z0, z1, 2.6, .9, 22); b.box(-7.5, 15.5, z0 - .2, 7.5, 16.1, z1 + .3, 2.6, col(1)); const f = c.m('facade'), u = FUV(2); f.quad([-6.9, 6.3, z1 + .04], [6.9, 6.3, z1 + .04], [6.9, 15.5, z1 + .04], [-6.9, 15.5, z1 + .04], [u[0], mix(u[1], u[3], .34), u[2], u[3]], col(1)); for (const q of [[7.6, 1], [-7.6, 0]]) c.m('roof').quad(...(q[1] ? [[7.6, 16, z1 + .6], [7.6, 16, z0 - .6], [0, 18.4, z0 - .6], [0, 18.4, z1 + .6]] : [[-7.6, 16, z0 - .6], [-7.6, 16, z1 + .6], [0, 18.4, z1 + .6], [0, 18.4, z0 - .6]]), [0, 0, 8, 2.5], col(.9)); for (const s of [-1, 1]) for (const z of [-14, -27]) { c.prop('lantern', s * 6.3, 3.1, z, 1.5); c.lamps.push([s * 6, 3, z]); } }
  if (kind === 'tower') { const s = seed % 2 ? 1 : -1, x = s * 17, z = -24, b = c.m('brick'), st = c.m('stone'); b.box(x - 3.4, 0, z - 3.4, x + 3.4, 33, z + 3.4, 2.6, col(1)); for (const i of [-1.5, -.5, .5, 1.5]) { b.box(x + i * 1.9 - .4, 0, z - 3.75, x + i * 1.9 + .4, 31, z + 3.75, 2.6, col(1.05)); b.box(x - 3.75, 0, z + i * 1.9 - .4, x + 3.75, 31, z + i * 1.9 + .4, 2.6, col(1.05)); } st.box(x - 4.1, 33, z - 4.1, x + 4.1, 34, z + 4.1, 2, col(1.15)); for (const i of [-3.3, -1.1, 1.1, 3.3]) for (const j of [-3.3, 3.3]) { st.box(x + i - .35, 34, z + j - .35, x + i + .35, 38.5, z + j + .35, 2, col(1.1)); st.box(x + j - .35, 34, z + i - .35, x + j + .35, 38.5, z + i + .35, 2, col(1.1)); } b.box(x - 2, 34, z - 2, x + 2, 38.5, z + 2, 2.6, col(.25)); st.box(x - 4.1, 38.5, z - 4.1, x + 4.1, 39.6, z + 4.1, 2, col(1.15)); b.box(x - 3.2, 39.6, z - 3.2, x + 3.2, 42, z + 3.2, 2.6, col(1)); const k = [.42, .58, .50, 0]; for (let i = 0; i < 4; i++) { const a = [[-1, 1], [1, 1], [1, -1], [-1, -1]], p = a[i], q = a[(i + 1) % 4]; st.quad([x + p[0] * 3.3, 42, z + p[1] * 3.3], [x + q[0] * 3.3, 42, z + q[1] * 3.3], [x, 52, z], [x, 52, z], [0, 0, 2, 4], k); } }
  return c;
}
// ---------------------------------------------------------------- Jungle
function jungle(seed, kind) {
  const c = new Chunk(seed), r = c.r, g = c.m('plantsJ'), k = () => .7 + r() * .55, h = (x, z) => { const a = Math.abs(x), s = Math.sign(x), e = edge(z), b = 9.5 + 1.6 * noise(s * 7, z, 12.5, 31) + 1.6 * e * noise(s * 7, z, 10, seed + 3), t = a - b; return (t < 0 ? -1.3 : -1.3 + 2.1 * ss(-.5, 3, t) + .16 * Math.max(0, t - 2) + .004 * Math.max(0, t - 8) ** 2) + (.5 * noise(x, z, 5, 33) + e * 1.3 * noise(x, z, 12.5, seed)) * ss(1, 8, t); };
  terrain(c, 'groundJ', XS(6.5, 110), h, (x, y, z, n) => [Math.min(1, .7 + .3 * noise(x, z, 5, 21)) * (y < .25 ? .45 : .9), .25 + .6 * ss(.7, .95, n) + .3 * noise(x, z, 5, 8)]);
  const spot = (a, b, p = 1.3) => (r() < .5 ? -1 : 1) * mix(a, b, r() ** p);
  for (let i = 0; i < 15; i++) { const x = spot(9, 14), z = -r() * L; c.prop('rock' + (1 + r() * 3 | 0), x, Math.max(-.5, h(x, z) - .4), z, .5 + r() * 1.1, r() * 6, 'rockJ'); }
  for (let i = 0; i < 125; i++) { const x = spot(10.6, 30), z = -r() * L, y = h(x, z); if (y > .1) plant(g, ['fern', 'bigleaf', 'fern', 'bush1', 'grass1', 'bigleaf'][r() * 6 | 0], x, y - .15, z, (1.1 + r() * 1.7) * (1 + Math.abs(x) * .014), k(), r() * .8 - .4, .2); }
  for (let i = 0; i < 15; i++) { const x = spot(11.5, 34), z = -r() * L; plant(g, r() < .5 ? 'palm1' : 'palm2', x, h(x, z) - .3, z, 7 + r() * 6, k(), r() * .6 - .3, .9); }
  for (let i = 0; i < 26; i++) { const x = spot(15, 75), z = -r() * L; plant(g, r() < .5 ? 'jungle1' : 'jungle2', x, h(x, z) - .5, z, 13 + r() * 10, k(), r() * .5 - .25, .8); }
  for (let i = 0; i < 3; i++) { // buttressed giants with vines leaning over the water
    const s = i % 2 ? 1 : -1, z = -6 - i * 16 - r() * 6, x = s * (12.2 + r() * 2), y = h(x, z), n = 9, b = c.m('bark'), rs = [], R0 = .75 + r() * .4; for (let j = 0; j <= 8; j++) { const t = j / 8, R = R0 * (1 + 1.6 * (1 - t) ** 7) * (1 - .35 * t); rs.push([x - s * t * t * 2.6, y - .6 + t * 17, R]); }
    for (let j = 0; j < 8; j++) for (let q = 0; q < n; q++) { const p = (o, q) => { const a = q / n * 6.2832, f = 1 + (o === rs[0] || o === rs[1] ? .35 * Math.cos(a * 4 + i) : 0); return [o[0] + o[2] * f * Math.cos(a), o[1], z + o[2] * f * Math.sin(a)]; }; b.quad(p(rs[j], q + 1), p(rs[j], q), p(rs[j + 1], q), p(rs[j + 1], q + 1), [(q + 1) / n * 2, j * .7, q / n * 2, (j + 1) * .7], col(j < 1 ? .55 : .9)); }
    plant(g, 'jungle1', x - s * 2.6, y + 11, z + .6, 11, k(), 0, .5); for (let q = 0; q < 4; q++) plant(g, 'vines', x - s * (1 + r() * 5), 6.5 + r() * 3, z + .8 - r() * 2, 4.5 + r() * 3.5, k(), r() - .5, .25); plant(g, 'fern', x, y + 2.6 + r() * 3, z + R0, 1.5, 1.1, 0, .1);
  }
  for (let i = 0; i < 9; i++) c.prop('lily', spot(6.9, 9.6), .03, -r() * L, .6 + r() * .9, r() * 6, 'propD'); for (let i = 0; i < 3; i++) c.prop('lotus', spot(6.9, 9), .05, -r() * L, 1.1, r() * 6, 'propD');
  if (kind === 'rope') { const q = c.m('planks'), z = -26, n = 34, y = a => 5.6 - 1.7 * (1 - (a / 14) ** 2), R_ = (a, b) => q.box(Math.min(a[0], b[0]), Math.min(a[1], b[1]), a[2] - .03, Math.max(a[0], b[0]), Math.max(a[1], b[1]) + .06, a[2] + .03, 1, [.75, .6, .4, 0]); for (let i = 0; i < n; i++) { const a = -14 + i * 28 / n, b = a + 28 / n; if (r() < .93) q.box(a + .05, y(a) - .05, z - .9, b - .05, y(a) + .04, z + .9, 1.6, col(.7 + r() * .35)); for (const d of [-.95, .95]) { R_([a, y(a) + 1.05, z + d], [b, y(b) + 1.05, z + d]); if (i % 2) R_([a, y(a), z + d], [a + .05, y(a) + 1.05, z + d]); } } for (const s of [-1, 1]) for (const d of [-1.1, 1.1]) c.m('bark').box(s * 14 - .22, 0, z + d - .22, s * 14 + .22, 7.2, z + d + .22, 1.5, col(.85)); for (let i = 0; i < 8; i++) plant(g, 'vines', -11 + r() * 22, 1.9 + r() * 1.4, z + 1, 2.4, k(), 0, .2); }
  if (kind === 'temple') { const w = c.m('wall'), b = (x0, y0, z0, x1, y1, z1, v = 1) => w.box(x0, y0, z0, x1, y1, z1, 3.4, [v, v * 1.02, v * .9, 0], [v * .6, v * .65, v * .5, 0]), z = -26; for (const s of [-1, 1]) { const q = (a, c_, ...o) => b(Math.min(s * a, s * c_), o[0], o[1], Math.max(s * a, s * c_), o[2], o[3], o[4]); q(8.6, 13.2, -1.5, z - 2.6, 1.2, z + 2.6, .9); q(9.1, 12.7, 1.2, z - 2.1, 9, z + 2.1); q(8.8, 13, 9, z - 2.4, 9.7, z + 2.4, 1.15); for (let i = 0; i < 5; i++) q(9.0, 12.8, 2.3 + i * 1.35, z - 2.25, 2.6 + i * 1.35, z + 2.25, 1.15); for (let i = 0; i < 5; i++) q(13 + i * 2.4, 15.4 + i * 2.4, -1, z - 2, 7.2 - i * 1.5, z + 2, .85); } b(-13.4, 9.7, z - 2.2, 13.4, 11.4, z + 2.2); b(-10, 11.4, z - 1.9, 10, 12.7, z + 1.9, .95); b(-6, 12.7, z - 1.6, 6, 13.9, z + 1.6); b(-2.4, 13.9, z - 1.3, 2.4, 15.6, z + 1.3, 1.1); for (let i = 0; i < 13; i++) b(-9.3 + i * 1.5, 10.1, z + 2.1, -8.3 + i * 1.5, 11, z + 2.45, 1.2); for (let i = 0; i < 16; i++) plant(g, 'vines', -12 + r() * 24, 4.8 + r() * 2, z + 2.5, 5 + r() * 2.5, k(), 0, .2); for (let i = 0; i < 10; i++) plant(g, 'fern', -11 + r() * 22, 11.2 + r(), z + 2.3, 1.5, k(), 0, .1); for (const s of [-1, 1]) { c.prop('lantern', s * 8.2, 4.4, z + 2.8, 1.8); c.lamps.push([s * 8, 4.3, z + 3.2]); } }
  return c;
}

// seq: [section, metres]; sections name the chunk kinds they draw from
export const WORLDS = [
  { id: 'highland', half: 8.3, bd: 'bd_highland', make: { river: [() => highland(11, 'river'), () => highland(12, 'river'), () => highland(13, 'bridge')], high: [() => highland(14, 'river'), () => highland(15, 'viaduct')], road: [() => highland(16, 'road'), () => highland(17, 'road'), () => highland(18, 'road')] },
    seq: [['river', 400], ['fly', 350, 'high'], ['road', 450], ['fly', 250, 'river'], ['river', 250]],
    look: { sun: V3(-.55, .62, -.35), sunC: C(1.35, 1.12, .82), sky: C(.80, .90, 1.05), gnd: C(.26, .26, .18), fog: C(.50, .575, .62), hor: C(.80, .84, .86), zen: C(.36, .46, .60), cloud: [.95, .95, 1], fogD: V3(26, 290, .9), deep: C(.020, .050, .060), shal: C(.10, .13, .085), rap: .66, wet: .75, grade: V3(1.10, 1.06, 1.0), flow: 1.5, lim: 6.2, alt: 15.5 } },
  { id: 'city', half: 7.1, bd: 'bd_city', make: { river: [() => city(21), () => city(22), () => city(23, 'bridge'), () => city(24), () => city(25, 'tunnel')], high: [() => city(26, 'tower'), () => city(27), () => city(28, 'basin'), () => city(29, 'tower')], road: [] },
    seq: [['river', 500], ['fly', 400, 'high'], ['river', 400]],
    look: { sun: V3(.35, .8, -.3), sunC: C(.62, .58, .52), sky: C(1.02, 1.07, 1.10), gnd: C(.34, .33, .29), fog: C(.60, .655, .67), hor: C(.88, .91, .91), zen: C(.60, .68, .74), cloud: [.8, .95, 1], fogD: V3(30, 295, .93), deep: C(.022, .072, .055), shal: C(.06, .12, .08), rap: .16, wet: .6, grade: V3(1.06, 1.06, 1.04), flow: .7, lim: 4.9, alt: 25 } },
  { id: 'jungle', half: 10, bd: 'bd_jungle', make: { river: [() => jungle(31), () => jungle(32), () => jungle(33, 'rope'), () => jungle(34), () => jungle(35, 'temple')], high: [() => jungle(36), () => jungle(37), () => jungle(38, 'temple')], road: [] },
    seq: [['river', 500], ['fly', 350, 'high'], ['river', 400]],
    look: { sun: V3(.3, .75, -.5), sunC: C(.75, .74, .62), sky: C(.62, .76, .76), gnd: C(.16, .18, .11), fog: C(.33, .40, .395), hor: C(.66, .74, .74), zen: C(.28, .36, .40), cloud: [1, .8, 1], fogD: V3(16, 270, .95), deep: C(.040, .042, .026), shal: C(.085, .075, .04), rap: .24, wet: .55, grade: V3(1.12, 1.13, 1.05), flow: .7, lim: 6.0, alt: 19.5 } },
];
/** builds every chunk of a world; yields so the loading bar can move */
export async function build(w, tick) { w.pool = {}; for (const k in w.make) { w.pool[k] = []; for (const f of w.make[k]) { w.pool[k].push(f().build()); await tick(); } } }
export { M, rnd, ss, mix, Geo, col };
