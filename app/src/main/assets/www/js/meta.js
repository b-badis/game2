// What lasts between runs: lanterns, level, missions, treasures, stamps, outfits. Kept in localStorage.
import { t, say } from './text.js';
export const LS = { get(k, d) { try { return JSON.parse(localStorage.getItem('fw.' + k)) ?? d; } catch { return d; } }, set(k, v) { try { localStorage.setItem('fw.' + k, JSON.stringify(v)); } catch { /* private mode */ } } };
const N = 8, day = () => { const d = new Date(); return d.getFullYear() * 400 + d.getMonth() * 31 + d.getDate(); };
// kind: [first target, added at each level, reward, counted within one run]
const DEF = { lan: [60, 60, 40], jump: [8, 6, 40], dist: [900, 600, 50, 1], duck: [5, 4, 40], gem: [2, 1, 60], ring: [4, 3, 50], close: [6, 5, 50], clean: [500, 300, 60, 1], site: [2, 1, 60], mult: [3, 1, 60, 1], act: [1, 1, 80] }, K = Object.keys(DEF), cap = { mult: 5 };
export const target = m => Math.min(cap[m.k] || 1e9, DEF[m.k][0] + DEF[m.k][1] * m.lv), reward = m => DEF[m.k][2] + 15 * m.lv, label = m => say(t.m[m.k], target(m));
export const OUTFITS = [ // hat, scarf, scarf shade, board; price (-1: full passport)
  { hat: null, s: [196, 40, 30], d: [168, 28, 24], p: 0 }, { hat: [238, 234, 222], s: [60, 132, 84], d: [42, 104, 64], b: [70, 150, 96], p: 150 }, { hat: [30, 92, 190], s: [236, 236, 232], d: [44, 112, 205], b: [34, 100, 200], p: 300 }, { hat: [112, 30, 120], s: [126, 40, 132], d: [214, 168, 70], b: [120, 36, 128], p: 500 }, { hat: [32, 44, 92], s: [34, 50, 108], d: [24, 36, 80], b: [200, 130, 60], p: 800 }, { hat: [222, 168, 62], s: [226, 176, 70], d: [190, 132, 40], b: [222, 168, 62], p: -1 }];
const fresh = { bank: 0, xp: 0, gems: Array(N).fill(0), st: Array(N).fill(0), own: [0], fit: 0, mi: 3, ms: [{ k: 'lan', lv: 0, p: 0 }, { k: 'jump', lv: 0, p: 0 }, { k: 'dist', lv: 0, p: 0 }], lv: {}, d: null, nk: Array(N).fill(0), mur: 0, end: 0, gp: { ride: 1, own: [0, 1], up: {}, cls: 0, cups: {}, best: {} } };
export const D = { ...fresh, ...LS.get('meta', {}) }; const save = () => LS.set('meta', D);
/** today's challenge; the same one all day */
export function today() { const n = day(); if (D.d?.n !== n) { D.d = { n, k: K[n * 7 % K.length], lv: 1 + n % 2, p: 0, ok: 0 }; save(); } return D.d; }
export const level = (x = D.xp) => Math.floor(Math.sqrt(x / 300)) + 1, lvPart = (x = D.xp) => { const l = level(x), a = 300 * (l - 1) ** 2, b = 300 * l * l; return (x - a) / (b - a); }, title = (l = level()) => t.ti[Math.min(5, Math.floor((l - 1) / 2))];
let news = () => { }; export const onNews = f => { news = f; };
export const earn = n => { D.bank += n; save(); };
/** tells the missions that something happened; n = amount, or the best value of this run for run missions */
export function ev(k, n = 1) {
  const go = m => { if (m.k !== k || m.ok) return false; m.p = DEF[k][3] ? Math.max(m.p, n) : m.p + n; return m.p >= target(m); };
  const d = today(); if (go(d)) { d.ok = 1; D.bank += reward(d) * 3; news(t.day, label(d), reward(d) * 3); save(); }
  D.ms.forEach((m, i) => { if (!go(m)) return; D.bank += reward(m); news(t.done, label(m), reward(m)); D.lv[m.k] = m.lv + 1; let j = D.mi; while (D.ms.some((o, q) => q !== i && o.k === K[j % K.length]) || K[j % K.length] === m.k) j++; const nk = K[j % K.length]; D.mi = j + 1; D.ms[i] = { k: nk, lv: D.lv[nk] || 0, p: 0 }; save(); });
}
/** run missions start again from zero */
export function runStart() { for (const m of [...D.ms, today()]) if (DEF[m.k][3] && !m.ok) m.p = 0; }
export function runEnd(score) { const a = level(); D.xp += Math.round(score / 10); const b = level(); if (b > a) { D.bank += 50 * (b - a); news(say(t.lvup, b), title(b), 50 * (b - a)); } save(); }
export const gem = (w, i) => { const f = !(D.gems[w] >> i & 1); D.gems[w] |= 1 << i; save(); return f; }, gems = w => [0, 1, 2].filter(i => D.gems[w] >> i & 1).length;
export const stamp = w => { if (D.st[w]) return false; D.st[w] = 1; if (D.st.every(Boolean) && !D.own.includes(5)) D.own.push(5); save(); return true; };
/** bead of grandmother's necklace for site w */
export const bead = w => { if (D.nk[w]) return false; D.nk[w] = 1; D.bank += 30; save(); return true; }, beads = () => D.nk.filter(Boolean).length, mural = i => { D.mur |= 1 << i; save(); };
export const spend = n => { if (D.bank < n) return false; D.bank -= n; save(); return true; };
export const wear = i => { if (!D.own.includes(i)) { const p = OUTFITS[i].p; if (p < 0 || !spend(p)) return false; D.own.push(i); } D.fit = i; save(); return true; };
export const flush = save;
