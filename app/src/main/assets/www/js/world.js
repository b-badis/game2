// Scenery toolbox: every region is a set of 50 m chunks, built once at load time and recycled along the track.
import { T, U, V3, C, surf, tex, shadeMat, fallMat, poolMat } from './gfx.js';
import { TN } from './tunisia.js';
import A from './atlas.js';
export const L = 50;
const rnd = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t;
// value noise, periodic in z over one chunk so neighbouring chunks always meet
const H = (x, z, s) => { const v = Math.sin(x * 127.1 + z * 311.7 + s * 74.7) * 43758.5453; return v - Math.floor(v); };
function noise(x, z, f, s) { const P = Math.round(L / f); x /= f; z /= f; const a = Math.floor(x), b = Math.floor(z), u = ss(0, 1, x - a), v = ss(0, 1, z - b), m = q => ((q % P) + P) % P; return mix(mix(H(a, m(b), s), H(a + 1, m(b), s), u), mix(H(a, m(b + 1), s), H(a + 1, m(b + 1), s), u), v) * 2 - 1; }

/** Collects triangles for one material. */
class Geo {
  constructor() { this.p = []; this.n = []; this.u = []; this.c = []; this.i = []; this.b = []; }
  /** height of the ground under what is being built: circuits flatten hills, never houses */
  static base = null;
  v(p, n, u, c) { this.b.push(Geo.base ?? 1e9); this.p.push(...p); this.n.push(...n); this.u.push(...u); this.c.push(c[0], c[1], c[2], c[3] ?? 0); return this.p.length / 3 - 1; }
  quad(a, b, c, d, uv, col = [1, 1, 1, 0], col2 = col) { // a b = bottom, c d = top (counter-clockwise)
    const e = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], f = [d[0] - a[0], d[1] - a[1], d[2] - a[2]]; let n = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]]; let l = Math.hypot(...n); if (l < 1e-9) { const h = [c[0] - a[0], c[1] - a[1], c[2] - a[2]]; n = [e[1] * h[2] - e[2] * h[1], e[2] * h[0] - e[0] * h[2], e[0] * h[1] - e[1] * h[0]]; l = Math.hypot(...n); if (l < 1e-9) { n = [0, 1, 0]; l = 1; } } n = n.map(x => x / l); // a quad may end in a point
    const i = this.v(a, n, [uv[0], uv[1]], col); this.v(b, n, [uv[2], uv[1]], col); this.v(c, n, [uv[2], uv[3]], col2); this.v(d, n, [uv[0], uv[3]], col2); this.i.push(i, i + 1, i + 2, i, i + 2, i + 3);
  }
  /** box with world-scaled uv; s = metres per texture tile */
  box(x0, y0, z0, x1, y1, z1, s = 4, col = [1, 1, 1, 0], low = col) {
    const q = (a, b, c, d, u, v, w, h) => this.quad(a, b, c, d, [u / s, v / s, (u + w) / s, (v + h) / s], low, col), X = x1 - x0, Y = y1 - y0, Z = z1 - z0;
    q([x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1], x0, y0, X, Y); q([x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0], x0, y0, X, Y); q([x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1], z0, y0, Z, Y); q([x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0], z0, y0, Z, Y);
    this.quad([x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0], [x0 / s, z0 / s, x1 / s, z1 / s], col); this.quad([x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1], [x0 / s, z0 / s, x1 / s, z1 / s], low.map((q, i) => i < 3 ? q * .6 : q));
  }
  geo() { const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(this.n, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(this.u, 2)); g.setAttribute('acol', new T.BufferAttribute(new Uint8Array(this.c.map(x => Math.min(255, Math.max(0, x * 255)))), 4, true)); g.setIndex(this.i); if (this.b.some(v => v < 1e8)) g.userData.base = Float32Array.from(this.b); return g; }
}
const col = (v, a = 0) => [v, v, v, a];
/** upright plant card; k tints it, sway = wind at the top */
function plant(g, name, x, y, z, h, k = 1, yaw = 0, sway = .5) { if (name === 'cactus' && g.chunk) { g.chunk.prop('cactus', x, y - .05, z, h / 1.55, (x * 7.3 + z * 3.1) % 6.28); return; } const [a, b, c, d, w0, h0] = A[name], w = w0 * h / h0 / 2, X = Math.cos(yaw) * w, Z = -Math.sin(yaw) * w, f = Math.random() < .5, q = typeof k === 'number' ? [k, k, k] : k, s = q.map(v => v * .62), b0 = Geo.base; Geo.base ??= y; /* a plant keeps its height where hills are flattened */ g.quad([x - X, y, z - Z], [x + X, y, z + Z], [x + X, y + h, z + Z], [x - X, y + h, z - Z], f ? [c, b, a, d] : [a, b, c, d], [...s, 0], [...q, sway]); Geo.base = b0; }
/** masonry arch spanning x0..x1, front face at z1 and back at z0 */
function arch(g, x0, x1, spring, rise, top, z0, z1, s = 4, c = 1, seg = 18) {
  const uS = s, cx = (x0 + x1) / 2, r = (x1 - x0) / 2, pt = i => { const a = Math.PI * (1 - i / seg); return [cx + r * Math.cos(a), spring + rise * Math.sin(a)]; };
  for (const [x, e] of [[x0, -1], [x1, 1]]) g.quad(...(e < 0 ? [[x, spring, z0], [x, spring, z1], [x, top, z1], [x, top, z0]] : [[x, spring, z1], [x, spring, z0], [x, top, z0], [x, top, z1]]), [z0 / uS, spring / uS, z1 / uS, top / uS], col(c * .8), col(c)); // closed ends
  for (let i = 0; i < seg; i++) { const [a, b] = pt(i), [d, e] = pt(i + 1), k = col(c), lo = col(c * .78);
    g.quad([a, b, z1], [d, e, z1], [d, top, z1], [a, top, z1], [0, 0, 0, 0], lo, k); let n = g.u.length; g.u.splice(n - 8, 8, a / s, b / s, d / s, e / s, d / s, top / s, a / s, top / s);
    g.quad([d, e, z0], [a, b, z0], [a, top, z0], [d, top, z0], [0, 0, 0, 0], lo, k); n = g.u.length; g.u.splice(n - 8, 8, d / s, e / s, a / s, b / s, a / s, top / s, d / s, top / s);
    const q = i * r * 3.14 / seg / s; g.quad([a, b, z0], [d, e, z0], [d, e, z1], [a, b, z1], [q, z0 / s, q + r * 3.14 / seg / s, z1 / s], col(c * .42), col(c * .6)); }
}
const M = {}, M0 = {}; let P;
export function materials(props) {
  P = props; const t = tex, n = (k) => t(k, false);
  const wall = t('wall'), wn = n('wall_n'), rock = t('rock'), rn = n('rock_n'), grass = t('grass'), pl = t('plants', true, false), pk = t('planks'), cn = n('cliff_n'); M0.st = t('stone');
  { const g = P.columnS.geo.attributes, c = g.acol, K = new Float32Array(c.count); for (let i = 0; i < c.count; i++) if (Math.abs(c.getX(i) - c.getY(i)) > .12) K[i] = 180; else K[i] = g.kind?.getX(i) || 0; P.columnS.geo.setAttribute('kind', new T.BufferAttribute(K, 1)); }
  Object.assign(M, {
    plants: surf({ map: pl, alpha: 1, double: 1, gloss: 0 }), plantsJ: surf({ map: pl, alpha: 1, double: 1, tint: C(.62, .78, .66) }), ground: surf({ map: grass, map2: rock, nmap: rn, bump: .8, gloss: .22, scale: .16 }), soil: surf({ map: t('sand'), map2: grass, bump: 0, gloss: .05, scale: .2, tint: C(.74, .72, .68) }),
    wall: surf({ map: wall, nmap: wn, bump: 1.1, gloss: .5 }),
    roof: surf({ map: t('roof'), nmap: n('roof_n'), gloss: .15, tint: C(1.35, .88, .72) }), planks: surf({ map: pk, gloss: .35, tint: C(.55, .54, .52) }), bark: surf({ map: t('bark'), gloss: .25 }), cloth: surf({ cloth: 1, double: 1, gloss: .05 }), prop: surf({ prop: 1 }), propD: surf({ prop: 1, double: 1 }), rockP: surf({ map: rock, nmap: rn, bump: 1.1, box: 1, scale: .45, gloss: .5, tint: C(.46, .47, .47) }),
    dune: surf({ map: t('sand'), map2: t('sandstone'), nmap: n('sand_n'), bump: .8, gloss: .08, scale: .22, tint: C(.98, 1.09, 1.36) }), sandst: surf({ map: M0.ss = t('sandstone'), nmap: n('sandstone_n'), macro: 1, gloss: .10, bump: 1.1, tint: C(1.08, 1.10, 1.10) }), ashlar: surf({ map: t('ashlar'), macro: .7, nmap: n('ashlar_n'), bump: .8, gloss: .06 }), adobe: surf({ map: t('stone'), nmap: n('stone_n'), macro: .8, dirt: 1, bump: .7, tint: C(3.3, 2.50, 1.66), gloss: .05 }), white: surf({ map: M0.st, nmap: n('stone_n'), fine: M0.st, fineS: 2.3, macro: .5, dirt: 1, bump: .55, gloss: .06, tint: C(5.0, 4.9, 4.65) }), blue: surf({ tint: C(.03, .15, .48), gloss: .4 }), zellige: surf({ map: t('zellige'), gloss: .7 }), pave: surf({ map: t('cobble'), map2: t('lime'), nmap: n('cobble_n'), bump: .9, gloss: .15, tint: C(1.45, 1.26, 1.14) }), mural: surf({ map: t('murals', true, false), gloss: .05 }), facadeT: surf({ map: t('facades_tn', true, false, 8), nmap: n('facades_tn_n'), fine: M0.st, bump: 1, gloss: .12 }), facadeM: surf({ map: t('facades_md', true, false, 8), nmap: n('facades_md_n'), fine: M0.st, bump: 1, gloss: .2 }), mosaic: surf({ map: t('mosaic'), gloss: .4 }), panel: surf({ map: t('panel', true, false), gloss: .3 }), sebka: surf({ map: t('sebka'), gloss: .05 }), marble: surf({ map: t('marble'), gloss: .45 }), cliff: surf({ map: t('sand'), map2: M0.cl = t('cliff'), nmap: cn, bump: .9, gloss: .06, scale: .22, tint: C(1, 1.04, 1.12) }), fall: fallMat(t('foam', false)), pool: poolMat(t('water_n', false), t('foam', false)), rockS: surf({ map: M0.cl, nmap: cn, bump: 1, box: 1, scale: .30, gloss: .1, tint: C(.60, .60, .60) }), shade: shadeMat(),
    roadM: surf({ road: 1, map: t('stone', true, true, 8), nmap: n('stone_n'), bump: .5, scale: .3, gloss: .2 }), kerb: surf({ map: t('stone'), nmap: n('stone_n'), bump: .4, gloss: .3, tint: C(2.9, 2.9, 2.9) }),
    wood: surf({ map: t('bark'), box: 1, scale: .6, gloss: .4 }),
  }); return M;
}
const LOW = new Map(), HIGH = new Map();
/** far pieces of scenery show their small copies of the models */
export function detail(o, far) { if (!LOW.size) { for (const k in P) if (P[k + "_lo"]) { LOW.set(P[k].geo, P[k + "_lo"].geo); HIGH.set(P[k + "_lo"].geo, P[k].geo); } LOW.set(0, 0); } if (o.far === far) return; o.far = far; for (const m of o.children) if (m.userData.two) m.geometry = m.userData.two[far ? 1 : 0]; else if (m.isInstancedMesh) { const g = (far ? LOW : HIGH).get(m.geometry); if (g) m.geometry = g; } }
class Chunk {
  constructor(seed) { this.g = {}; this.r = rnd(seed); this.seed = seed; this.lamps = []; this.put = []; }
  m(k) { if (!this.g[k]) (this.g[k] = new Geo()).chunk = this; return this.g[k]; }
  prop(name, x, y, z, s = 1, ry = 0, mat = 'prop') { this.put.push([name, x, y, z, s, ry, mat]); }
  build() {
    const o = new T.Group(), by = {}; for (const k in this.g) { const m = new T.Mesh(this.g[k].geo(), M[k]); m.frustumCulled = false; m.userData.small = k.startsWith('plants'); if (k === 'shade') m.renderOrder = 1; o.add(m); }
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

export const WORLDS = TN;
/** builds every chunk of a world; yields so the loading bar can move */
export async function build(w, tick) { w.pool = {}; for (const k in w.make) { w.pool[k] = []; for (const f of w.make[k]) { w.pool[k].push(f().build()); await tick(); } } }
export { M, rnd, ss, mix, Geo, col, Chunk, terrain, arch, plant, noise, edge, XS };
