// Races against a recorded run. The whole run fits in a short text that can be sent in any chat: no server.
const HZ = 1, MAX = 240, V = 1;
export class Recorder {
  constructor(site, seed) { this.site = site; this.seed = seed >>> 0; this.b = []; this.t = 0; this.last = 0; this.n = 0; }
  /** d = distance along the course, called every frame */
  step(dt, d, x, y) { this.t += dt; while (this.n <= this.t * HZ && this.n < MAX) { const k = Math.min(255, Math.max(0, Math.round((d - this.last) * 4))); this.last += k / 4; this.b.push(k, Math.min(255, Math.max(0, Math.round((x + 8) * 15.9))), Math.min(255, Math.max(0, Math.round(y * 12)))); this.n++; } }
  code(score) { const h = [V, this.site, this.seed >>> 24, this.seed >>> 16 & 255, this.seed >>> 8 & 255, this.seed & 255, score >>> 16 & 255, score >>> 8 & 255, score & 255], a = [...h, ...this.b]; let s = 0; for (const v of a) s = (s * 31 + v) & 0xffff; a.push(s >> 8, s & 255); return 'FOX-' + btoa(String.fromCharCode(...a)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); }
}
/** finds a run inside any pasted text; null when it is missing or damaged */
export function read(text) {
  const m = /FOX-([\w\-\s]+)/.exec(text || ''); if (!m) return null; let raw; const q = m[1].split(/\s+/); for (let n = q.length; n > 0; n--) { try { raw = Uint8Array.from(atob(q.slice(0, n).join('').replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0)); } catch { continue; } let s = 0; for (let i = 0; i < raw.length - 2; i++) s = (s * 31 + raw[i]) & 0xffff; if (raw.length > 14 && raw[0] === V && raw[1] < 8 && s === raw[raw.length - 2] * 256 + raw[raw.length - 1]) break; raw = null; }
  if (!raw) return null; const pts = []; let d = 0; for (let i = 9; i + 2 < raw.length - 2; i += 3) { d += raw[i] / 4; pts.push([d, raw[i + 1] / 15.9 - 8, raw[i + 2] / 12]); }
  return { site: raw[1], seed: ((raw[2] << 24) | (raw[3] << 16) | (raw[4] << 8) | raw[5]) >>> 0, score: raw[6] * 65536 + raw[7] * 256 + raw[8], pts, code: m[0] };
}
/** place of the ghost after t seconds: [distance, x, y, side speed], or null once its recording is over */
export function where(g, t) { const u = t * HZ, i = Math.floor(u), p = g.pts, k = u - i; if (i + 1 >= p.length) return null; const c = (a, b, q, e) => { const [A, B, C_, D] = [p[Math.max(0, i - 1)], p[i], p[i + 1], p[Math.min(p.length - 1, i + 2)]].map(v => v[a]); return B + .5 * k * (C_ - A + k * (2 * A - 5 * B + 4 * C_ - D + k * (3 * (B - C_) + D - A))); }; return [c(0), Math.max(-8, Math.min(8, c(1))), Math.max(0, c(2)), p[i + 1][1] - p[i][1]]; }
