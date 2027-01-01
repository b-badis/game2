// All sound is synthesised: water, wind, wheels, effects and a light generative score.
let A, out, mus, beds = {}, step = 0, next = 0, world = 0, on = true;
const noiseBuf = (s) => { const b = A.createBuffer(1, A.sampleRate * s, A.sampleRate), d = b.getChannelData(0); let l = 0; for (let i = 0; i < d.length; i++) { const w = Math.random() * 2 - 1; l = l * .6 + w * .4; d[i] = l; } const f = A.sampleRate * .05 | 0; for (let i = 0; i < f; i++) d[i] = d[i] * i / f + d[d.length - f + i] * (1 - i / f); return b; };
let nb;
export function start() {
  if (A) { A.resume(); return; } const X = window.AudioContext || window.webkitAudioContext; if (!X) return; A = new X(); nb = noiseBuf(3); out = A.createDynamicsCompressor(); const g = A.createGain(); g.gain.value = .8; out.connect(g).connect(A.destination); out.master = g;
  mus = A.createGain(); mus.gain.value = .22; const d = A.createDelay(1), fb = A.createGain(), lp = A.createBiquadFilter(); d.delayTime.value = .36; fb.gain.value = .34; lp.type = 'lowpass'; lp.frequency.value = 2400; mus.connect(out); mus.connect(d); d.connect(lp).connect(fb).connect(d); lp.connect(out);
  for (const [k, t, f, q] of [['water', 'bandpass', 900, .5], ['hiss', 'highpass', 3800, .4], ['wind', 'bandpass', 420, .9], ['wheel', 'bandpass', 210, 1.4]]) { const s = A.createBufferSource(), b = A.createBiquadFilter(), v = A.createGain(); s.buffer = nb; s.loop = true; b.type = t; b.frequency.value = f; b.Q.value = q; v.gain.value = 0; s.connect(b).connect(v).connect(out); s.start(); beds[k] = { v, b, s }; }
  next = A.currentTime + .1; mute(!on);
}
export const mute = m => { on = !m; if (A) out.master.gain.setTargetAtTime(on ? .8 : 0, A.currentTime, .05); };
export const pause = p => { if (A) p ? A.suspend() : A.resume(); };
export const setWorld = w => { world = w; };
/** continuous beds: mode, 0..1 speed, carve amount */
export function beds_(mode, v, carve, play) {
  if (!A) return; const t = A.currentTime, s = (k, g, f) => { beds[k].v.gain.setTargetAtTime(play ? g : g * .4, t, .09); if (f) beds[k].b.frequency.setTargetAtTime(f, t, .09); }, w = mode === 'surf', r = mode === 'skate', sd = mode === 'sand', f = mode === 'fly' || mode === 'air';
  s('water', w ? .30 + .22 * v + carve * .25 : .05, 700 + 500 * v + carve * 700); s('hiss', w ? .05 + carve * .12 : sd ? .16 + carve * .3 : 0); s('wind', f ? .55 : .10 + .2 * v, 300 + 350 * v + (f ? 200 : 0)); s('wheel', r ? .75 : sd ? .25 : 0, 170 + 130 * v);
  while (next < t + .15) { tickMusic(next); next += 60 / 104 / 2; }
}
function pluck(f, t, g, type = 'triangle', len = .5) { const o = A.createOscillator(), v = A.createGain(), o2 = A.createOscillator(), v2 = A.createGain(); o.type = type; o.frequency.value = f; o2.frequency.value = f * 4; v2.gain.setValueAtTime(g * .3, t); v2.gain.exponentialRampToValueAtTime(.0001, t + .07); v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(g, t + .005); v.gain.exponentialRampToValueAtTime(.0001, t + len); o.connect(v).connect(mus); o2.connect(v2).connect(mus); o.start(t); o2.start(t); o.stop(t + len); o2.stop(t + .1); }
// one mode per region, over a darbuka playing maqsoum
const SC = [[0, 2, 4, 7, 9], [0, 1, 4, 5, 8], [0, 2, 4, 7, 11], [0, 1, 4, 5, 7], [0, 2, 3, 7, 8], [0, 2, 4, 5, 7], [0, 1, 3, 7, 8], [0, 1, 4, 7, 8]], RT = [146.8, 130.8, 155.6, 146.8, 130.8, 164.8, 110, 130.8], PR = [[0, 5, 0, 7], [0, 0, 1, 0], [0, 5, 7, 0], [0, 0, 5, 0], [0, 5, -4, 7], [0, 5, 7, 5], [0, -2, 1, 0], [0, 1, 0, -2]], MQ = ['D', 'T', '', 'T', 'D', '', 'T', 'k'];
function darbuka(t, k) { if (k === 'D') { const o = A.createOscillator(), v = A.createGain(); o.frequency.setValueAtTime(135, t); o.frequency.exponentialRampToValueAtTime(72, t + .12); v.gain.setValueAtTime(1.5, t); v.gain.exponentialRampToValueAtTime(.0001, t + .28); o.connect(v).connect(mus); o.start(t); o.stop(t + .3); burst(t, 300, .5, .05, 'bandpass', mus); } else if (k) { burst(t, k === 'T' ? 2300 : 1500, k === 'T' ? .8 : .4, .07, 'bandpass', mus, k === 'T' ? 1700 : 1200, 3); } }
const R4 = k => (k * 5 + (k >> 3)) % 7 < 3;
function tickMusic(t) { const k = step++, orn = k % 4 === 2, bar = (k >> 3) & 3, r = RT[world] * 2 ** (PR[world][bar] / 12), sc = SC[world], h = (k * 7 + (k >> 3) * 3 + (k >> 5) * 5) % 11; if (k % 8 === 0) pluck(r / 2, t, .9, 'sine', 1.5); if (k % 8 === 5) pluck(r * .75, t, .45, 'sine', .7); if (h < 7 || k % 4 === 0) pluck(r * 2 * 2 ** ((sc[h % 5] + (h > 4 ? 12 : 0)) / 12), t, .17 + (k % 4 === 0) * .06, 'sawtooth', .30); if (orn) pluck(r * 2 * 2 ** ((sc[(h + 1) % 5]) / 12), t + .07, .14, 'sawtooth', .16); { darbuka(t, MQ[k % 8]); if (R4(k)) darbuka(t + .144, 'k'); } if (k % 2) burst(t, 6500, .035, .035, 'highpass', mus); }
function burst(t, f, g, len, type = 'bandpass', to = out, f2 = f, q = .8) { const s = A.createBufferSource(), b = A.createBiquadFilter(), v = A.createGain(); s.buffer = nb; b.type = type; b.Q.value = q; b.frequency.setValueAtTime(f, t); b.frequency.exponentialRampToValueAtTime(f2, t + len); v.gain.setValueAtTime(g, t); v.gain.exponentialRampToValueAtTime(.0001, t + len); s.connect(b).connect(v).connect(to); s.start(t, Math.random() * 2); s.stop(t + len); }
function slide(a, b, len, g, type = 'sine') { const t = A.currentTime, o = A.createOscillator(), v = A.createGain(); o.type = type; o.frequency.setValueAtTime(a, t); o.frequency.exponentialRampToValueAtTime(b, t + len); v.gain.setValueAtTime(g, t); v.gain.exponentialRampToValueAtTime(.0001, t + len); o.connect(v).connect(out); o.start(); o.stop(t + len); }
export function fx(n, a = 0) {
  if (!A || !on) return; const t = A.currentTime;
  if (n === 'get') { const f = 660 * 2 ** ([0, 2, 4, 7, 9, 12, 14, 16][Math.min(7, a)] / 12); for (const [m, d] of [[1, 0], [1.5, .06]]) { const o = A.createOscillator(), v = A.createGain(); o.frequency.value = f * m; v.gain.setValueAtTime(.16, t + d); v.gain.exponentialRampToValueAtTime(.0001, t + d + .3); o.connect(v).connect(out); o.start(t + d); o.stop(t + d + .32); } }
  if (n === 'jump') { burst(t, 500, .5, .3, 'bandpass', out, 1900); slide(240, 470, .16, .1); } if (n === 'duck') burst(t, 1500, .35, .22, 'bandpass', out, 420);
  if (n === 'splash') { burst(t, 1300, .9, .6, 'bandpass', out, 320, .5); burst(t, 5000, .25, .4, 'highpass'); } if (n === 'land') { burst(t, 240, 1.1, .2, 'lowpass', out, 90); slide(130, 60, .14, .35); }
  if (n === 'hit') { slide(190, 45, .3, .6, 'square'); burst(t, 800, .9, .35, 'bandpass', out, 180); } if (n === 'wing') { burst(t, 260, 1.1, .4, 'bandpass', out, 900, .6); burst(t + .08, 1400, .4, .12); }
  if (n === 'ring') [0, 4, 7, 12].forEach((s, i) => pluck(440 * 2 ** (s / 12), t + i * .05, 1.2, 'triangle', .6)); if (n === 'portal') { slide(90, 900, 1.1, .3, 'sawtooth'); burst(t, 300, 1.0, 1.2, 'bandpass', out, 5000); } if (n === 'over') [7, 3, 0, -5].forEach((s, i) => pluck(330 * 2 ** (s / 12), t + i * .16, 1.4, 'triangle', .9)); if (n === 'ui') slide(520, 760, .08, .12);
}
