// Living bodies: a skeleton bends one skin (two bones per point, on the graphics chip), limbs reach for a target, eyes look and blink,
// and every loose part lags behind on a spring. Used by the fox, the seven rivals, the camel and the horses.
import { T, V3, surf } from './gfx.js';
const NB = 24, clamp = (v, a, b) => Math.min(b, Math.max(a, v)), ss = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }, R = Math.random;
/** layers of hair on those close by; the quality setting decides */
export const FUR = { n: 6 };
let M_ = null; const mats = () => M_ ||= { skin: surf({ prop: 1, double: 1, skin: 1 }), fur: surf({ prop: 1, skin: 1, fur: 1 }) };
const E = new T.Euler(0, 0, 0, 'YXZ'), v1 = V3(0, 0, 0), v2 = V3(0, 0, 0), v3 = V3(0, 0, 0), x1 = V3(0, 0, 0), y1 = V3(0, 0, 0), z1 = V3(0, 0, 0), m1 = new T.Matrix4(), m2 = new T.Matrix4(), one = V3(1, 1, 1), q1 = new T.Quaternion();
const basis = (m, x, p) => { x1.copy(x).normalize(); y1.copy(p).addScaledVector(x1, -p.dot(x1)); if (y1.lengthSq() < 1e-8) y1.set(0, 1, 0).addScaledVector(x1, -x1.y); y1.normalize(); z1.crossVectors(x1, y1); return m.makeBasis(x1, y1, z1); };
/** triangles that carry hair */
function hairy(g) { if (g.userData.hair !== undefined) return g.userData.hair; const r = g.attributes.rig, a = g.index.array, ix = []; for (let i = 0; i < a.length; i += 3) if (r.array[a[i] * 4 + 3] > 9 || r.array[a[i + 1] * 4 + 3] > 9 || r.array[a[i + 2] * 4 + 3] > 9) ix.push(a[i], a[i + 1], a[i + 2]); let h = null; if (ix.length) { h = new T.InstancedBufferGeometry(); for (const k in g.attributes) h.setAttribute(k, g.attributes[k]); h.setIndex(new T.BufferAttribute(new Uint32Array(ix), 1)); h.instanceCount = 6; } return g.userData.hair = h; }
/** thin shells of hair over a mesh */
export function coat(x, mat, len) { const h = hairy(x.geometry); if (!h) return null; const f = new T.Mesh(h, mat); f.frustumCulled = false; f.userData.fur = 1; f.visible = false; f.onBeforeRender = (a, b, c, g, m) => { m.uniforms.uFur.value.set(len, FUR.n); g.instanceCount = FUR.n; m.uniformsNeedUpdate = true; }; return f; }
export class Skin {
  constructor(part, { lo, mat, fur, hair = .042 } = {}) {
    const b = part.bones, n = this.n = b.length; this.i = {}; this.p = b.map(q => q[1]); this.J = b.map(q => V3(...q[2])); this.O = b.map((q, i) => q[1] < 0 ? this.J[i].clone() : this.J[i].clone().sub(this.J[q[1]])); b.forEach((q, i) => this.i[q[0]] = i); this.q = b.map(() => new T.Quaternion()); this.t = b.map(() => V3(0, 0, 0)); this.s = b.map(() => V3(1, 1, 1)); this.M = b.map(() => new T.Matrix4()); this.B = new Float32Array(NB * 16); for (let i = 0; i < NB; i++) m1.identity().toArray(this.B, i * 16);
    this.eyes = part.eyes || []; this.limbs = {}; this.g = new T.Group(); this.meshes = []; this.fur = null; this.mesh = this.add(part, lo, mat || mats().skin); if (fur !== 0) { const f = this.fur = coat(this.mesh, fur || mats().fur, hair); if (f) { const o = f.onBeforeRender; f.onBeforeRender = (a, s, c, g, m) => { m.uniforms.uB.value = this.B; o(a, s, c, g, m); }; this.g.add(f); } }
  }
  add(part, lo, mat = mats().skin) { const x = new T.Mesh(part.geo, mat); x.frustumCulled = false; if (lo) x.userData.lod = [part.geo, lo.geo]; x.onBeforeRender = (r, s, c, g, m) => { const u = m.uniforms; if (!u?.uB) return; u.uB.value = this.B; if (u.uSk) u.uSk.value = 1; m.uniformsNeedUpdate = true; }; x.onAfterRender = (r, s, c, g, m) => { if (m.uniforms?.uSk) { m.uniforms.uSk.value = 0; m.uniformsNeedUpdate = true; } }; this.g.add(x); this.meshes.push(x); return x; }
  has(k) { return k in this.i; }
  rot(k, x, y, z) { const i = this.i[k]; if (i !== undefined) this.q[i].setFromEuler(E.set(x, y, z)); }
  fk() { for (let i = 0; i < this.n; i++) { v1.copy(this.O[i]).add(this.t[i]); m1.compose(v1, this.q[i], this.s[i]); const p = this.p[i]; p < 0 ? this.M[i].copy(m1) : this.M[i].multiplyMatrices(this.M[p], m1); } }
  /** a place fixed to a bone: k bone, v where it is at rest */
  at(k, v, out) { const i = this.i[k]; return out.copy(v).sub(this.J[i]).applyMatrix4(this.M[i]); }
  /** limb of two bones and a hand; dp: which way the joint points when the rest pose is straight */
  limb(a, b, c, dp) { const A = this.i[a], B = this.i[b], C = this.i[c], u = this.J[B].clone().sub(this.J[A]), w = this.J[C].clone().sub(this.J[B]), L1 = u.length(), L2 = w.length(), D = this.J[C].clone().sub(this.J[A]), p = u.clone().addScaledVector(D, -u.dot(D) / D.lengthSq()); if (p.length() < .02) p.copy(dp); p.normalize(); this.limbs[a] = { A, B, C, L1, L2, p, U: basis(new T.Matrix4(), u, p).clone().transpose(), W: basis(new T.Matrix4(), w, p).clone().transpose(), rest: this.J[C].clone() }; return this.limbs[a]; }
  /** bends a limb so that its end lies at P; pole: where elbow or knee should point; dir, up: how the hand lies (or it follows the forearm) */
  reach(a, P, pole, k = 1, dir, up, smax = 1.3) {
    const l = this.limbs[a], S = v1.setFromMatrixPosition(this.M[l.A]), D = v2.copy(P).sub(S), d = Math.max(.02, D.length()), full = (l.L1 + l.L2) * k, st = clamp(d / full / .995, 1, smax), a1 = l.L1 * k * st, a2 = l.L2 * k * st, e = Math.min(d, (a1 + a2) * .995); D.divideScalar(d); const pn = v3.copy(pole).addScaledVector(D, -pole.dot(D)).normalize(), c = clamp((a1 * a1 + e * e - a2 * a2) / (2 * a1 * e), -1, 1), s = Math.sqrt(1 - c * c), ex = D.x * c + pn.x * s, ey = D.y * c + pn.y * s, ez = D.z * c + pn.z * s;
    const U1 = this.u1 ||= V3(0, 0, 0), U2 = this.u2 ||= V3(0, 0, 0), T_ = this.u3 ||= V3(0, 0, 0), El = this.u4 ||= V3(0, 0, 0), pp = this.u5 ||= V3(0, 0, 0); U1.set(ex, ey, ez); El.copy(S).addScaledVector(U1, a1); T_.copy(S).addScaledVector(D, e); U2.copy(T_).sub(El).normalize(); pp.copy(pn);
    const put = (i, dirn, B, at, sc) => { basis(m1, dirn, pp); m2.makeScale(sc, 1, 1); this.M[i].copy(m1).multiply(m2).multiply(B).setPosition(at); }; put(l.A, U1, l.U, S.clone(), k * st); put(l.B, U2, l.W, El, k * st); if (dir) { basis(m1, dir, up); if (!l.H) l.H = basis(new T.Matrix4(), v3.copy(this.J[l.C]).sub(this.J[l.B]), V3(0, 1, 0)).clone().transpose(); basis(m1, dir, up); this.M[l.C].copy(m1).multiply(l.H).setPosition(T_); } else put(l.C, U2, l.W, T_, 1);
  }
  done() { for (let i = 0; i < this.n; i++) { const J = this.J[i]; m1.makeTranslation(-J.x, -J.y, -J.z); m2.multiplyMatrices(this.M[i], m1); m2.toArray(this.B, i * 16); } }
  hairs(on) { if (this.fur) this.fur.visible = on && FUR.n > 0 && !this.bare; }
}
/** a value pulled towards a target, with some swing */
export class Spring { constructor(w = 10, z = .7, x = 0) { this.x = x; this.v = 0; this.w = w; this.z = z; } to(t, dt) { const n = dt > .02 ? 2 : 1, h = dt / n; for (let i = 0; i < n; i++) { this.v += (this.w * this.w * (t - this.x) - 2 * this.z * this.w * this.v) * h; this.x += this.v * h; } return this.x; } }
/** eyes that look and blink, and ears */
export class Face {
  constructor(k) { this.k = k; this.b = 1 + R() * 3; this.c = 0; this.gx = this.gy = 0; this.tx = this.ty = 0; this.tw = R(); this.open = new Spring(16, .8, 1); this.e = [new Spring(15, .32), new Spring(13, .30)]; this.f = [new Spring(12, .32), new Spring(14, .3)]; this.nt = 2 + R() * 4; this.nk = 0; this.y0 = 0; }
  /** s: turn -1..1, fast 0..1, wide (surprise) -1..1, look (side glance, radians), jolt (sudden vertical speed) */
  step(dt, s) {
    const k = this.k, ey = k.eyes; if (ey.length) { if ((this.b -= dt) < 0) { this.c = 1; this.b = R() < .22 ? .22 : 1.6 + R() * 3.6; } this.c = Math.max(0, this.c - dt * 6.5); const bl = this.c > 0 ? Math.sin(Math.PI * Math.min(1, this.c * 1.15)) : 0; if ((this.tw -= dt) < 0) { this.tw = .5 + R() * 1.9; this.tx = (R() - .5) * .30; this.ty = (R() - .5) * .16; } const g = Math.min(1, dt * 24); this.gx += (clamp(this.tx * (1 - .6 * s.fast) - s.turn * .30 - (s.look || 0), -.42, .42) - this.gx) * g; this.gy += (this.ty - this.gy) * g;
      const op = this.open.to(1 - .24 * s.fast + .35 * (s.wide || 0), dt); ['L', 'R'].forEach((e, i) => { const [ax, d, up, low] = ey[i], n = k.i['eye' + e], l = k.i['lid' + e]; q1.setFromAxisAngle(v1.set(...ax), -this.gy); k.q[n].setFromAxisAngle(v2.set(0, 1, 0), this.gx).multiply(q1); const shut = (up + low * .80) * bl + up * (1 - op) * (1 - bl) + this.gy * -.35; k.q[l].setFromAxisAngle(v1.set(...ax), clamp(shut, -.45, up + low * .85)); }); }
    if (k.has('earL')) { if ((this.nt -= dt) < 0) { this.nt = 1.5 + R() * 5; this.nk = R() < .5 ? 0 : 1; this.e[this.nk].v += 5 * (R() < .5 ? -1 : 1); } const j = clamp((s.jolt || 0), -3, 3); for (const i of [0, 1]) { const sg = i ? 1 : -1, a = this.e[i].to(.42 * s.fast - .04 * j + .03 * s.fast * Math.sin(s.t * (21 + i * 3)) - .18 * (s.wide || 0), dt), b = this.f[i].to(-s.turn * .22 + sg * -.10 * s.fast, dt); k.rot(i ? 'earR' : 'earL', a * (this.soft || 1), sg * -.25 * s.fast, b * (this.soft || 1)); } }
  }
}
// ------------------------------------------------------------------ the rivals
const REST = { taxi: 'wheel', louage: 'wheel', moped: 'bars', chariot: 'reins', skate: 'free', boat: 'free', rugf: 'rest', balai: 'broom' };
export class Actor {
  constructor(P, id, ride) {
    const k = this.k = new Skin(P[id], { lo: P[id + '_lo'] }); this.id = id; this.g = k.g; this.face = new Face(k); this.face.soft = id === 'fennec' ? .8 : .7; this.how = REST[ride] || 'rest'; this.ph = R() * 9; this.S = {}; for (const [n, w, z] of [['lx', 7, .6], ['lz', 6.5, .55], ['ly', 8, .7], ['hy', 9, .75], ['hx', 9, .6], ['hz', 8, .6], ['ty', 5, .35], ['tx', 6, .4], ['sc', 7, .25], ['sx', 8, .25], ['st', 12, .7], ['cr', 11, .5], ['joy', 7, .8], ['cast', 20, .9], ['hurt', 9, .8], ['hold', 10, .9], ['up', 9, .55]]) this.S[n] = new Spring(w, z); this.v = this.vy = this.ac = 0; this.back = 0; this.bt = 3 + R() * 6;
    if (k.has('uaL')) for (const e of ['L', 'R']) k.limb('ua' + e, 'fa' + e, 'ha' + e, V3(0, -.4, 1)); if (k.has('thL')) for (const e of ['L', 'R']) k.limb('th' + e, 'sh' + e, 'ft' + e, V3(0, 0, -1)); const a = k.limbs.uaL, b = k.limbs.uaR; if (a) { this.mid = a.rest.clone().add(b.rest).multiplyScalar(.5); } this.T = [V3(0, 0, 0), V3(0, 0, 0)]; this.P = [V3(0, 0, 0), V3(0, 0, 0)]; k.fk(); k.done();
  }
  /** s: u steering, v speed, vy, air, spin, dizzy, joy, cast 1→0, hold, look, back (someone right behind), boost, fly */
  step(dt, s, t) {
    dt = Math.min(dt, .05); const k = this.k, S = this.S, ph = this.ph, id = this.id, fast = clamp(Math.abs(s.v) / 30, 0, 1), acc = clamp((s.v - this.v) / Math.max(dt, .004), -40, 40); this.v = s.v; this.ac += (acc - this.ac) * Math.min(1, dt * 8); const jolt = clamp((s.vy - this.vy) / Math.max(dt, .004) * .02, -3, 3); this.vy = s.vy || 0; const u = s.u, hurt = S.hurt.to(s.spin > 0 || s.dizzy > .3 ? 1 : 0, dt), joy = S.joy.to(s.joy ? 1 : 0, dt), hold = S.hold.to(s.hold || 0, dt), cast = s.cast || 0, st = S.st.to(u, dt), breath = Math.sin(t * 2.2 + ph), buzz = (Math.sin(t * 47 + ph) * .0035 + Math.sin(t * 31 + ph * 2) * .0045) * fast, fly = this.how === 'broom';
    /* looks over the shoulder when somebody is close behind */
    if (s.back && (this.bt -= dt) < 0) { this.back = .85; this.bt = 4 + R() * 6; this.bs = R() < .5 ? -1 : 1; } this.back = Math.max(0, this.back - dt); const look = this.back > 0 && !hurt ? this.bs * .95 * ss(0, .25, this.back) * ss(.85, .65, this.back) : clamp(s.look || 0, -.9, .9) * (1 - fast * .3);
    const lx = S.lx.to(clamp(this.ac * .012, -.20, .14) - (fly ? .34 : .05 * fast) + (s.air ? -.10 : 0) - .12 * (s.boost > 0 ? 1 : 0), dt) + .012 * breath, lz = S.lz.to(-u * (fly ? .10 : id === 'turtle' ? .22 : .17), dt), ly = S.ly.to(-u * .16 + look * .25, dt), cr = S.cr.to((s.air ? -.02 : 0) + .02 * Math.abs(u), dt); if (jolt) S.cr.v += -jolt * .10;
    const wob = hurt * .22, sp = Math.sin(t * 13 + ph), cp = Math.cos(t * 11 + ph), jb = joy * Math.abs(Math.sin(t * 7 + ph));
    const root = k.i.root; k.t[root].set(-u * -.015, buzz + clamp(-cr * .8, -.05, .03) + .03 * jb, 0); k.rot('root', fly ? -.20 : 0, 0, lz * .25);
    const body = k.has('chest') ? 'chest' : null; if (body) { k.rot('chest', lx + .05 * sp * hurt - .22 * Math.sin(Math.PI * cast), ly + (cast ? .5 * Math.sin(cast * 6.28) : 0) + wob * cp, lz + wob * .6 * sp); const c = k.i.chest, br = 1 + .010 * breath + .006 * fast * Math.sin(t * 5 + ph); k.s[c].set(br, 1, br); }
    const hx = S.hx.to(-lx * .8 + (fly ? .22 : 0) - .03 * fast + (s.air ? .12 : 0) + .025 * jolt, dt), hy = S.hy.to(clamp(-u * .46 + look * .75, -.85, .85), dt), hz = S.hz.to(-lz * .9 + u * -.10, dt), ne = ['n1', 'n2', 'n3'].filter(n => k.has(n)), w = 1 / (ne.length + 1); ne.forEach((n, i) => k.rot(n, hx * w * (i ? .8 : .4) + (id === 'flamingo' ? .05 : .03) * Math.sin(t * (2.1 + fast * 5) - i * 1.1 + ph) + wob * .5 * cp, hy * w * (i ? 1 : .6), hz * w + wob * .5 * sp)); k.rot('head', hx * (ne.length ? w : 1) + .02 * breath + .25 * hurt * Math.sin(t * 9) + .10 * jb, hy * (ne.length ? 1 - w * ne.length * .85 : 1) + .3 * hurt * Math.cos(t * 9), hz + .25 * hurt * Math.sin(t * 9 + 1.5));
    this.face.step(dt, { turn: u, fast, look: look * .25, wide: hurt - .25 * (s.cast ? 1 : 0) + .2 * joy, jolt, t });
    if (k.has('t1')) { const ty = S.ty.to(u * .55, dt), tx = S.tx.to(.12 * fast - .05 * jolt, dt), wv = a => Math.sin(t * (2.4 + fast * 4) + ph - a), A = .10 + .10 * joy; if (id === 'catd') { k.rot('t1', 0, .12 * wv(0) + ty * .2, .05 * wv(.5)); k.rot('t2', .10 * wv(1), .22 * wv(1), .1 * wv(1.3)); k.rot('t3', .35 * wv(2), .2 * wv(2), .25 * wv(2.2)); } else { k.rot('t1', tx + A * .4 * wv(.6), ty + A * wv(0), 0); k.rot('t2', tx * 1.4 + A * wv(1.4), ty * .8 + A * 1.5 * wv(1), 0); } }
    k.rot('sc', S.sx.to(.16 * fast * (1 + Math.sin(t * 15 + ph)) + .1 * jolt, dt), 0, S.sc.to(-lz * .9 + u * .30 + .12 * fast * Math.sin(t * 9 + ph), dt));
    if (id === 'octopus') for (let a = 0; a < 8; a++) { const up = a < 4, q = a * 1.3 + ph, sd = a === 0 || a === 1 || a === 6 || a === 7 ? 1 : -1, A = up ? .13 + .25 * hurt + .3 * joy : .05, f = up ? 2.3 + fast * 2 : 1.6; k.rot('a' + a, A * Math.sin(t * f + q) + (up ? .10 * fast : 0) - (up ? .5 * joy : 0), A * .7 * Math.sin(t * f * .8 + q) + (up ? -u * .22 : 0), A * .8 * Math.cos(t * f + q) + (up ? -u * .30 : 0) + sd * .35 * cast * (up ? 1 : 0)); k.rot('b' + a, A * 2 * Math.sin(t * f + q - 1.1), A * 1.5 * Math.sin(t * f * .9 + q - .9), A * 2 * Math.cos(t * f + q - 1.3)); }
    if (k.has('thL')) { const c = .03 + .03 * fast + .05 * Math.abs(u) + (s.air ? -.04 : 0) + clamp(-cr, -.02, .05); k.t[root].y -= c; k.t[root].x = u * .05; k.rot('root', lx * .7, ly * .6, lz * .8); }
    k.fk();
    const la = k.limbs.uaL; if (la) { const m = this.mid, Tg = this.T; for (const i of [0, 1]) { const e = i ? 1 : -1, l = k.limbs[i ? 'uaR' : 'uaL'], p = Tg[i].copy(l.rest); if (this.how === 'wheel') { p.sub(m).applyAxisAngle(v1.set(0, .5, .866), -st * .95).add(m); } else if (this.how === 'bars') { p.sub(m); p.z -= .02; p.applyAxisAngle(v1.set(0, 1, 0), -st * .34).add(m); } else if (this.how === 'reins') { p.z += st * e * .075 + .035 * Math.sin(t * 9 + ph) * (.3 + fast); p.y += .02 * Math.cos(t * 9 + ph) * (.3 + fast) + st * e * .02; } else if (this.how === 'broom') { p.set(e * .035, .05, i ? -.42 : -.33).addScaledVector(v1.set(-st * .03, 0, 0), 1); } else if (this.how === 'free') { /* arms out for balance */ k.at('root', l.rest, p); p.y += e * st * .16 + .025 * Math.sin(t * 2.6 + ph + i) + .03 * fast * Math.sin(t * 6 + i * 2) + (s.air ? .16 : 0); p.z += -e * st * .08; } else { p.y += .008 * breath; p.x += -st * .02; }
          const sh = v2.setFromMatrixPosition(k.M[l.A]), L = l.L1 + l.L2; if (joy > .01) { v3.set(e * .45, .86 + .14 * Math.sin(t * 9 + ph + i), -.10).multiplyScalar(L * .97).add(sh); p.lerp(v3, joy); } if (hurt > .01) { v3.set(e * (.7 + .3 * sp), .55 + .4 * Math.sin(t * 12 + i * 2.5), -.3 + .4 * cp).multiplyScalar(L * .95).add(sh); p.lerp(v3, hurt * .85); } if (i && cast > 0) { const c = 1 - cast, a = ss(0, .3, c), b = ss(.3, .6, c); v3.set(.35, .75 - .5 * b, .45 - 1.25 * b).normalize().multiplyScalar(L).add(sh); p.lerp(v3, a * (1 - ss(.75, 1, c))); } if (i && hold > .01 && !cast) { v3.set(.24, .20, -.24); p.lerp(v3, hold); }
          const po = this.P[i].set(e * (this.how === 'free' ? .2 : .75), -.55 - .2 * joy, this.how === 'free' ? .6 : .35); k.reach(i ? 'uaR' : 'uaL', p, po, 1, null, null, fly ? 1.28 : 1.15); } }
    if (k.has('thL')) for (const i of [0, 1]) { const e = i ? 1 : -1, l = k.limbs[i ? 'thR' : 'thL']; k.reach(i ? 'thR' : 'thL', l.rest, this.P[i].set(e * .7, .1, -.75), 1, null, null, 1.1); k.M[l.C].makeTranslation(l.rest.x, l.rest.y, l.rest.z); }
    k.done(); k.hairs(!s.far && k.mesh.geometry === k.mesh.userData.lod?.[0]);
  }
}
Actor.in = {};
// ------------------------------------------------------------------ camel and horses
/** four jointed legs, a neck that nods with the stride, a swinging tail */
export class Camel {
  constructor(P) { const k = this.k = new Skin(P.camel, { lo: P.camel_lo, fur: 0 }); k.add(P.saddle, P.saddle_lo); this.g = k.g; this.face = new Face(k); this.t = 0; this.step(0); }
  /** ph: where in the stride; v 0..1 how fast */
  step(ph, v = .7, u = 0, dt = .016) {
    const k = this.k, A = .30 + .26 * v, s = Math.sin, c = Math.cos; this.t += dt; k.rot('n1', -.05 + .07 * (.4 + v) * s(ph * 2 + .4), -u * .12, 0); k.rot('n2', .03 - .06 * (.4 + v) * s(ph * 2 + 1.0), -u * .16, 0); k.rot('head', .02 + .05 * s(ph * 2 + 2), -u * .15, .03 * s(ph)); k.rot('tail', .15 * v + .08 * s(ph * 2), .3 * s(ph), 0);
    for (const [q, o] of [['f', .35], ['h', 0]]) for (const e of ['L', 'R']) { const f = ph + o + (e === 'L' ? 0 : Math.PI), sw = Math.max(0, c(f)), fl = Math.pow(sw, .8) * (.55 + .55 * v), a = A * s(f) + (q === 'f' ? .02 : .03); k.rot(q + 'u' + e, a + (q === 'f' ? .18 : -.10) * fl, 0, 0); k.rot(q + 'l' + e, q === 'f' ? -fl : fl * .75, 0, 0); k.rot(q + 'o' + e, (q === 'f' ? -.35 : -.45) * fl - a * .35 * (1 - sw), 0, 0); }
    this.face.step(dt, { turn: u, fast: .2, t: this.t }); k.fk(); k.done();
  }
}
/** the pair that draws the chariot: a gallop, with necks stretching and hooves folding under */
export class Team {
  constructor(P) {
    this.g = new T.Group(); this.k = new Skin(P.horses, { lo: P.horses_lo, fur: 0 }); this.g.add(this.k.g); this.L = [];
    for (const [q, x, n] of [['legD', -.36, 'D'], ['legP', .36, 'P']]) for (const e of [-.13, .13]) for (const z of [-1.95, -1.05]) { const l = new Skin(P[q], { lo: P[q + '_lo'], fur: 0 }); l.g.position.set(x + e, 1.02, z); this.g.add(l.g); this.L.push({ l, z, y0: 1.02, fore: z < -1.5, n, f: (n === 'P' ? .55 : 0) + (z < -1.5 ? 2.75 : 0) + (e > 0 ? .75 : 0) }); } this.step(0);
  }
  step(ph, v = .7, u = 0) {
    const k = this.k, s = Math.sin, c = Math.cos, g = ss(.25, .6, v), t = ph * 1.1;
    for (const [n, o] of [['D', 0], ['P', .55]]) { const f = t + o, a = .030 + .045 * g; k.t[k.i['bo' + n]].y = .03 * (.3 + g) * s(f + 2.2); k.rot('bo' + n, a * s(f + .6), 0, 0); k.rot('ne' + n, -.10 * g - (.05 + .10 * g) * s(f + .2), -u * .14, 0); k.rot('he' + n, .10 * g + (.04 + .06 * g) * s(f + .9), -u * .12, 0); k.rot('ta' + n, -.35 - .45 * g + .12 * s(f * 2), .18 * s(f * .5 + o), 0); } k.fk(); k.done();
    for (const { l, z, fore, f, n, y0 } of this.L) { const q = t + f, sw = Math.max(0, c(q)), fl = Math.pow(sw, .75), A = .36 + .30 * g, a = A * s(q); l.rot('up', a + (fore ? .22 : -.06) * fl, 0, 0); l.rot('lo', fore ? -(.65 + .65 * g) * fl : (.35 + .45 * g) * fl - .12 * (1 - sw), 0, 0); l.rot('ho', (fore ? -.8 : -.9) * fl - .25 * (1 - sw) * s(q), 0, 0); l.fk(); l.done(); const o = n === 'P' ? .55 : 0, b = (.030 + .045 * g) * s(t + o + .6); l.g.position.y = y0 + .03 * (.3 + g) * s(t + o + 2.2) + b * -(z + 1.5) * -1; }
  }
}
// ------------------------------------------------------------------ onlookers
/** a person with both arms on, ready for the crowd shader. arm: [part, distance of the shoulder, height, size] */
export const crowdM = () => mats().crowd ||= surf({ prop: 1, double: 1, crowd: 1 });
const made = new Map();
export function person(P, k, arm) {
  if (made.has(k)) return made.get(k); const [an, ax, ay, sc = 1] = arm, out = [];
  for (const lo of [0, 1]) { const b = P[lo && P[k + '_lo'] ? k + '_lo' : k].geo, a = P[lo && P[an + '_lo'] ? an + '_lo' : an].geo, nb = b.attributes.position.count, na = a.attributes.position.count, n = nb + na * 2, pos = new Float32Array(n * 3), nor = new Int8Array(n * 4), col = new Uint8Array(n * 4), rig = new Uint8Array(n * 4), ix = [...b.index.array], y0 = ay + .10 * sc, pv = Math.round(ay * 100), px = Math.round(ax * 400);
    const put = (g, i, j, f) => { const p = g.attributes.position, q = g.attributes.normal, c = g.attributes.acol; pos[j * 3] = p.getX(i) * f; pos[j * 3 + 1] = p.getY(i); pos[j * 3 + 2] = p.getZ(i); nor[j * 4] = q.getX(i) * 127 * f; nor[j * 4 + 1] = q.getY(i) * 127; nor[j * 4 + 2] = q.getZ(i) * 127; nor[j * 4 + 3] = g.attributes.kind.getX(i); for (let d = 0; d < 4; d++) col[j * 4 + d] = c.array[i * 4 + d]; if (lo) col[j * 4 + 3] = Math.min(col[j * 4 + 3], 80); /* the shine of the eyes must not spread over the thinned face */ };
    for (let i = 0; i < nb; i++) { put(b, i, i, 1); const w = ss(y0 - .03, y0 + .09, pos[i * 3 + 1]); rig.set(w > 0 ? [3, w * 255, Math.round(y0 * 100), 0] : [0, 0, 0, 0], i * 4); }
    for (const e of [1, -1]) { const o = nb + (e > 0 ? 0 : na); for (let i = 0; i < na; i++) { put(a, i, o + i, e); const j = (o + i) * 3; rig.set([e > 0 ? 1 : 2, clamp(-pos[j + 1] / .62, 0, 1) * 255, pv, px], (o + i) * 4); pos[j] = pos[j] * sc + e * ax; pos[j + 1] = pos[j + 1] * sc + ay; pos[j + 2] *= sc; } const t = a.index.array; for (let i = 0; i < t.length; i += 3) e > 0 ? ix.push(t[i] + o, t[i + 1] + o, t[i + 2] + o) : ix.push(t[i] + o, t[i + 2] + o, t[i + 1] + o); }
    const g = new T.BufferGeometry(), nb_ = new T.InterleavedBuffer(nor, 4); g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setAttribute('normal', new T.InterleavedBufferAttribute(nb_, 3, 0, true)); g.setAttribute('kind', new T.InterleavedBufferAttribute(nb_, 1, 3)); g.setAttribute('acol', new T.BufferAttribute(col, 4, true)); g.setAttribute('rig', new T.BufferAttribute(rig, 4)); g.setAttribute('uv', new T.BufferAttribute(new Float32Array(n * 2), 2)); g.setIndex(ix); out.push(g); }
  made.set(k, out); return out;
}
