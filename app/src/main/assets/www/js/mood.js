// Time of day and season: changes the numbers of a region's light, never its models.
import { V3, C } from './gfx.js';
import { LS } from './meta.js';
export const MODES = ['auto', 'day', 'sunset', 'night', 'ram', 'snow'];
export const mood = { mode: LS.get('mood', 'auto'), night: 0, ram: 0, snow: 0, k: 'day' };
const hijri = d => { try { return +new Intl.DateTimeFormat('en-u-ca-islamic-umalqura-nu-latn', { month: 'numeric' }).format(d) === 9; } catch { return false; } };
const mixc = (c, r, g, b, k) => C(c.r + (r - c.r) * k, c.g + (g - c.g) * k, c.b + (b - c.b) * k), mul = (c, r, g, b) => C(c.r * r, c.g * g, c.b * b);
/** light for region id; n = number of sites crossed since the start, so a long trip sees the day go by */
export function light(look, id, n = 0, now = new Date()) {
  let k = mood.mode, h = now.getHours(), m = now.getMonth(); mood.ram = k === 'ram' || k === 'auto' && hijri(now) ? 1 : 0; mood.snow = id === 'ain' && (k === 'snow' || k === 'auto' && (m === 11 || m < 2)) ? 1 : 0;
  if (k === 'auto') k = ['day', 'sunset', 'night', 'day'][((h >= 20 || h < 6 ? 2 : h >= 17 ? 1 : 0) + Math.floor((n + 1) / 3)) % 4]; else if (k === 'ram') k = 'night'; else if (k === 'snow') k = 'day'; mood.k = k; mood.night = k === 'night' ? 1 : 0;
  const o = { ...look, tint: C(1, 1, 1), lamp: 1 }; if (k === 'sunset') Object.assign(o, { sun: V3(Math.sign(look.sun.x) * .62, .26, -.62), sunC: C(1.95, 1.02, .50), sky: mul(look.sky, .92, .78, .92), gnd: mul(look.gnd, .95, .78, .72), fog: C(.86, .55, .42), hor: C(1.08, .58, .32), zen: C(.20, .24, .52), cloud: [Math.max(.34, look.cloud[0]), 1.3, 1.1], grade: V3(1.05, .97, .92), tint: C(1.0, .72, .62), lamp: 1.5 });
  if (k === 'night') Object.assign(o, { sun: V3(-.24, .55, -.80), sunC: C(.26, .36, .62), sky: C(.17, .25, .50), gnd: C(.10, .11, .17), fog: C(.060, .095, .20), hor: C(.10, .16, .33), zen: C(.010, .022, .075), cloud: [look.cloud[0] * .5, 1.4, .9], grade: V3(1.12, 1.10, 1.16), deep: mul(look.deep, 1.2, .9, 1.1), tint: C(.20, .27, .46), lamp: 1, mote: [.9, .75, .35] });
  if (mood.snow) Object.assign(o, { sunC: mixc(o.sunC, .9, .95, 1.05, .5), fog: mixc(o.fog, .78, .84, .92, mood.night ? .1 : .7), hor: mixc(o.hor, .84, .89, .96, mood.night ? .1 : .7), zen: mixc(o.zen, .50, .62, .78, mood.night ? .05 : .55), cloud: [.9, 1.1, 1.1], grade: V3(.98, 1, 1.05), mote: [1, 1, 1] }); return o;
}
export const cycle = () => { mood.mode = MODES[(MODES.indexOf(mood.mode) + 1) % MODES.length]; LS.set('mood', mood.mode); return mood.mode; };
