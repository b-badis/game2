// Grand Prix screens: choice of race, garage, race display and results. Keeps cups, rides and upgrades in the saved game.
import { t, say, lang } from './text.js';
import * as mt from './meta.js';
import { ui } from './ui.js';
import { RIDES, RIVALS, ITEMS, POINTS, PRIZE } from './gp.js';
import { ALL, CUPS } from './circuits.js';
const $ = i => document.getElementById(i), LAN = '<i class="la"></i>', D = () => mt.D.gp, UP = [80, 160, 300], PRZ = [200, 120, 70], CUPC = ['#f0b429', '#c3ccd4', '#c07a3e'];
const time = s => `${s / 60 | 0}:${(s % 60).toFixed(1).padStart(4, '0')}`, face = i => `<img src="img/gp/${i < 0 ? 'fox' : RIVALS[i][0]}.webp" alt="">`, name = i => i < 0 ? t.you : t.rv[i], cupSvg = c => `<svg class="cu" viewBox="0 0 24 24" aria-hidden="true" style="fill:${c || '#ffffff2e'}"><path d="M7 3h10v2h4c0 4-2 7-5 7-1 1.500-2 2.300-3 2.600V18h4v3H7v-3h4v-3.400C10 14.300 9 13.500 8 12c-3 0-5-3-5-7h4zM5 7c.3 1.500 1 2.700 2.200 3L7 7zm14 0h-2l-.2 3c1.200-.3 1.900-1.500 2.200-3z"/></svg>`;
let H = {}, cup = null, sel = -1, solo = 0, last = null;
const stat = k => RIDES[k].st.map((v, i) => { const u = i < 3 ? (D().up[RIDES[k].k] || [0, 0, 0])[i] : 0; return `<li><span>${t.stt_[i]}</span><span class="sq" role="img" aria-label="${v} / 5">${[0, 1, 2, 3, 4].map(j => `<i class="${j < v ? 'on' : ''}"></i>`).join('')}${[0, 1, 2].slice(0, u).map(() => '<i class="up"></i>').join('')}</span></li>`; }).join('');
const thumb = i => `img/s${ALL[i].w}.webp`;
function home() {
  const d = D(), r = d.ride; return `<button class="rc" data-gp="gar"><img src="img/gp/${RIDES[r].k}.webp" alt=""><span><b>${t.rd[r]}</b><ul class="sts">${stat(r)}</ul></span><em>${t.chg}</em></button>
<div class="sg" role="group" aria-label="${t.cls}"><span>${t.cls}</span>${t.cl.map((n, i) => `<button data-gp="cls:${i}" class="${d.cls === i ? 'on' : ''}" aria-pressed="${d.cls === i}">${n}</button>`).join('')}</div>
<h3>${t.cups}</h3><div class="cps">${CUPS.map((c, i) => { const w = d.cups[i + '-' + d.cls]; return `<button data-gp="cup:${i}"><span class="tri">${c.map(k => `<img src="${thumb(k)}" alt="">`).join('')}</span><b>${t.cup[i]}</b>${cupSvg(CUPC[w - 1])}<em>${t.run}</em></button>`; }).join('')}</div>
<h3>${t.one}</h3><div class="crs">${ALL.map((_, i) => `<button data-gp="one:${i}"><img src="${thumb(i)}" alt="" class="${ALL[i].night ? 'nt' : ''}"><b>${t.cir[i]}</b><small>${d.best[i] ? `${t.bestL} <bdi>${time(d.best[i])}</bdi>` : '&nbsp;'}</small></button>`).join('')}</div>
<h3>${t.itT}</h3><ul class="its">${ITEMS.map((k, i) => `<li><img src="img/gp/${k}.webp" alt=""><span><b>${t.it[i]}</b>${t.itH[i]}</span></li>`).join('')}</ul>`;
}
function garage() {
  const d = D(), s = sel < 0 ? d.ride : sel, k = RIDES[s], own = d.own.includes(s), u = d.up[k.k] || [0, 0, 0]; return `<div class="gt">${RIDES.map((r, i) => `<button data-gp="see:${i}" class="${i === s ? 'on' : ''}" aria-pressed="${i === s}" aria-label="${t.rd[i]}"><img src="img/gp/${r.k}.webp" alt="" class="${d.own.includes(i) ? '' : 'no'}">${d.own.includes(i) ? '' : `<span>${LAN}${r.cost}</span>`}</button>`).join('')}</div>
<div class="gb"><img src="img/gp/${k.k}.webp" alt=""><h3>${t.rd[s]}</h3><p>${t.rdH[s]}</p><ul class="sts">${stat(s)}</ul>${own ? `<button class="big" data-gp="take:${s}" ${d.ride === s ? 'disabled' : ''}>${d.ride === s ? t.picked : t.pick_}</button><div class="ups">${[0, 1, 2].map(i => `<button data-gp="up:${s}:${i}" ${u[i] > 2 || mt.D.bank < UP[u[i]] ? 'disabled' : ''}><b>${t.stt_[i]} +</b><span>${u[i] > 2 ? t.max : LAN + UP[u[i]]}</span></button>`).join('')}</div>` : `<button class="big" data-gp="buy:${s}" ${mt.D.bank < k.cost ? 'disabled' : ''}>${t.buy} ${LAN}${k.cost}</button>`}</div>`;
}
const row = (i, n, a, b) => `<li class="${i < 0 ? 'me' : ''}"><i>${n}</i>${face(i)}<b>${name(i)}</b><span dir="ltr">${a}</span><em dir="ltr">${b}</em></li>`;
function act(s) {
  const [k, a, b] = s.split(':'), d = D(); if (k === 'gar') { sel = -1; return ui.open('gar'); } if (k === 'cls') { d.cls = +a; mt.flush(); return ui.open('gp', 1); } if (k === 'see') { sel = +a; return ui.open('gar', 1); }
  if (k === 'take') { d.ride = +a; mt.flush(); return ui.open('gp'); } if (k === 'buy') { if (mt.spend(RIDES[a].cost)) { d.own.push(+a); d.ride = +a; mt.flush(); H.fx('ring'); } return ui.open('gar', 1); } if (k === 'up') { const q = RIDES[a].k, u = d.up[q] ||= [0, 0, 0]; if (u[b] < 3 && mt.spend(UP[u[b]])) { u[b]++; mt.flush(); H.fx('ring'); } return ui.open('gar', 1); }
  if (k === 'cup') { cup = { c: +a, n: 0, pts: {} }; ui.closeSheet(); H.race(CUPS[a][0], { mode: 'cup' }); } if (k === 'one') { cup = null; solo = +a; ui.closeSheet(); H.race(+a, { mode: 'one' }); }
  if (k === 'again') H.race(last.i, last.o); if (k === 'next') { const o = [...last.ord].reverse(); H.race(CUPS[cup.c][cup.n], { mode: 'cup', grid: o }); } if (k === 'table') podium(); if (k === 'home') { cup = null; H.home(); }
}
function podium() {
  const o = Object.entries(cup.pts).map(([i, p]) => [+i, p]).sort((a, b) => b[1] - a[1] || (a[0] < 0 ? -1 : b[0] < 0 ? 1 : 0)), p = o.findIndex(q => q[0] < 0), d = D(), k = cup.c + '-' + d.cls; let z = 0; if (p < 3) { const w = d.cups[k]; z = !w || p + 1 < w ? PRZ[p] : PRZ[p] / 2 | 0; d.cups[k] = Math.min(w || 9, p + 1); mt.earn(z); H.fx('zag'); }
  $('rsb').innerHTML = `<h2>${t.cup[cup.c]}</h2><div class="pod">${cupSvg(CUPC[p])}<b>${p < 3 ? t.won[p] : t.ord[p]}</b>${z ? `<span>${LAN}<bdi dir="ltr">+${z}</bdi></span>` : `<p>${t.nowon}</p>`}</div><ol class="rk">${o.map(([i, q], n) => row(i, n + 1, '', q)).join('')}</ol><button class="big" data-gp="home">${t.cont_}</button>`; cup = null;
}
const P = []; let mmB = null, q = {};
export const gpui = {
  init(h) { H = h; ui.add('gp', home); ui.add('gar', garage); document.addEventListener('click', e => { const b = e.target.closest('[data-gp]'); if (b && !b.disabled) { H.fx('ui'); act(b.dataset.gp); } }); $('gpb').addEventListener('click', () => { H.fx('ui'); ui.open('gp'); }); $('itb').addEventListener('pointerdown', e => { e.preventDefault(); H.use(); }); const k = $('lkb'); for (const [n, v] of [['pointerdown', 1], ['pointerup', 0], ['pointerleave', 0], ['pointercancel', 0]]) k.addEventListener(n, () => H.look(v)); },
  /** display for a new race */
  start(gp) { q = {}; $('gpn').innerHTML = `<small>${cup ? `${t.cup[cup.c]} · ${say(t.race_, cup.n + 1)}` : t.one}</small>${t.cir[gp.S.i]}`; $('gpn').classList.remove('on'); void $('gpn').offsetWidth; $('gpn').classList.add('on'); $('cnt').textContent = ''; gpui.item(''); gpui.coins(0); gpui.tip(-1);
    const L = gp.c.L, c = $('mm'), S = 132 * 2, b = document.createElement('canvas'); c.width = c.height = b.width = b.height = S; const x0 = Math.min(...L.x), x1 = Math.max(...L.x), z0 = Math.min(...L.z), z1 = Math.max(...L.z), k = (S - 48) / Math.max(x1 - x0, z1 - z0), ox = (S - (x1 - x0) * k) / 2 - x0 * k, oz = (S - (z1 - z0) * k) / 2 - z0 * k, g = b.getContext('2d'); g.lineJoin = 'round'; for (const [w, s] of [[22, '#10242acc'], [12, '#fff']]) { g.beginPath(); for (let i = 0; i < L.len; i += 4) g.lineTo(L.x[i] * k + ox, L.z[i] * k + oz); g.closePath(); g.lineWidth = w; g.strokeStyle = s; g.stroke(); } const a = L.h[0]; g.save(); g.translate(L.x[0] * k + ox, L.z[0] * k + oz); g.rotate(a); g.fillStyle = '#10242a'; g.fillRect(-10, -3, 20, 6); g.restore(); mmB = { b, k, ox, oz, S, g: c.getContext('2d'), t: 0 }; },
  count(n) { const e = $('cnt'); e.textContent = n || t.go3; e.classList.toggle('go', !n); e.classList.remove('on'); void e.offsetWidth; e.classList.add('on'); },
  item(k) { const e = $('itb'); e.dataset.k = k ? 1 : ''; e.classList.toggle('roll', k === '?'); $('iti').hidden = !k || k === '?'; if (k && k !== '?') { $('iti').src = `img/gp/${k}.webp`; e.setAttribute('aria-label', `${t.use_} : ${t.it[ITEMS.indexOf(k)]}`); $('itn').textContent = t.it[ITEMS.indexOf(k)]; } else { e.setAttribute('aria-label', t.use_); $('itn').textContent = ''; } },
  coins(n) { $('gln').textContent = n; }, tip(i) { $('tip').hidden = i < 0; if (i >= 0) $('tip').textContent = t.tip[i]; },
  hud(S, me, ks) {
    if (q.p !== S.pos) { q.p = S.pos; const e = $('gpo'); e.textContent = t.ord[S.pos - 1]; e.classList.remove('pop'); void e.offsetWidth; e.classList.add('pop'); } const l = Math.min(3, me.lap); if (q.l !== l) { q.l = l; $('gla').innerHTML = `${t.lapS} <bdi>${l}/3</bdi>`; } const it = me.item === '?' ? '?' : me.item; if (q.i !== it) { q.i = it; gpui.item(it); }
    if (++mmB.t % 5 === 0) { const { g, b, k, ox, oz, S: z } = mmB; g.clearRect(0, 0, z, z); g.drawImage(b, 0, 0); for (const o of [...ks.filter(a => a !== me), me]) { g.beginPath(); g.arc(o.p.x * k + ox, o.p.z * k + oz, o === me ? 13 : 8, 0, 7); g.fillStyle = o === me ? '#f2683c' : '#2b7f9e'; g.fill(); g.lineWidth = 3; g.strokeStyle = '#fff'; g.stroke(); } }
    // first race: one piece of advice at a time
    if (S.hint >= 0 && S.st === 'race') { S.ht = (S.ht || 0) + .016; const k = S.hint; if (k === 0 && S.ht > 4) S.hint = 1, S.ht = 0; else if (k === 1 && (S.drifts > 1 || S.ht > 14)) S.hint = 2, S.ht = 0; else if (k === 2 && (S.used || S.ht > 40)) S.hint = -1, gpui.tip(-1), mt.LS.set('gpt', 1); const n = S.hint; if (n >= 0 && (n !== 2 || me.item && me.item !== '?')) { if (q.h !== n) gpui.tip(q.h = n); } else if (q.h !== -1) gpui.tip(q.h = -1); } else if (q.h >= 0) gpui.tip(q.h = -1);
  },
  result(o, r) {
    const d = D(), p = o.findIndex(a => a.me), rec = r.best && (!d.best[r.i] || r.best < d.best[r.i]), z = PRIZE[p] + r.lan; if (rec) d.best[r.i] = +r.best.toFixed(2); mt.earn(z); mt.D.xp += 90 - p * 10; mt.flush(); last = { i: r.i, o: { mode: r.mode }, ord: o.map(a => a.i) }; if (cup) { o.forEach((a, i) => { cup.pts[a.i] = (cup.pts[a.i] || 0) + POINTS[i]; }); cup.n++; }
    $('rsb').innerHTML = `<h2>${t.ord[p]}</h2><p>${t.cir[r.i]}${rec ? ` · <b class="nr">${t.recd}</b>` : ''}</p><ol class="rk">${o.map((a, i) => row(a.i, i + 1, time(a.t), cup ? '+' + POINTS[i] : '')).join('')}</ol><div class="pz">${LAN}<bdi dir="ltr">+${z}</bdi><span>${t.bestL} <bdi>${time(r.best || 0)}</bdi></span></div>${cup ? `<button class="big" data-gp="${cup.n < 3 ? 'next' : 'table'}">${cup.n < 3 ? t.next_ : t.fin_}</button>` : `<button class="big" data-gp="again">${t.again_}</button>`}<div class="row"><button data-gp="home">${t.menu}</button></div>`; $('sres').scrollTop = 0;
  } };
