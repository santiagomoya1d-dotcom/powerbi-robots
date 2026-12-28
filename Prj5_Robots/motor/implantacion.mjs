// El caso: 2025 sin robots, el arranque de 2026 y los meses con 20 robots. Cada turno del calendario se simula entero con el motor
// y luego una cola de pedidos decide qué turnos hacen falta. Todo es ficticio y sale siempre igual: las semillas son fijas.
// node implantacion.mjs   → datos/implantacion.json
import { Worker, isMainThread, parentPort } from 'node:worker_threads'; import { fileURLToPath } from 'node:url'; import { writeFileSync, readFileSync } from 'node:fs';
import { escenarioTurno, Nave, HORA, zona } from './nave_caso.js'; import { azar, TICS_S } from './motor.js';
export const CASO = { personas: 6, robots: 20, jornada: 8, desde: '2025-01-02', hasta: '2026-11-30', obras: '2026-01-12', tandas: [['2026-03-02', 8], ['2026-04-07', 14], ['2026-05-04', 20]], sinNoche: '2026-06-01', base: 5500, crece: 0.07,
  mes: [1.03, 0.94, 0.96, 0.96, 0.98, 0.99, 1.0, 0.86, 0.99, 1.02, 1.13, 1.07], dia: [0, 1.16, 1.04, 0.98, 0.96, 0.86], festivos: ['2025-01-01', '2025-01-06', '2025-04-18', '2025-05-01', '2025-08-15', '2025-12-08', '2025-12-25', '2026-01-01', '2026-01-06', '2026-04-03', '2026-05-01', '2026-10-12', '2025-10-13'] };
const DESDE = { M: 6, T: 14, N: 22, S: 6, R: 14 };           // S y R: sábado por la mañana y por la tarde
const MIN = TICS_S * 60;
if (!isMainThread) parentPort.on('message', (t) => {
  const es = escenarioTurno({ semilla: t.semilla, sitio: 'real', desde: DESDE[t.t], ritmo: t.n ? 240 + t.n * 9 : 257, cuantos: 5400 }), a = new Nave(es, { robots: t.n, personas: CASO.personas }).avanza(HORA / 3).corta();
  const h0 = a.rHechos.slice(), m0 = a.rMetros.slice(), porHora = [], zonas = [], epis = []; let c = a.calor.slice(), e = a.episodios.slice(), h = a.hechos;
  for (let k = 0; k < 8; k++) { a.avanza(HORA); const z = new Array(8).fill(0), q = new Array(8).fill(0); a.calor.forEach((v, i) => { const g = zona(i, a.pl); z[g] += (v - c[i]) / MIN; q[g] += a.episodios[i] - e[i]; }); zonas.push(z); epis.push(q); porHora.push(a.hechos - h); c = a.calor.slice(); e = a.episodios.slice(); h = a.hechos; }
  const ct = a.corte, lin = new Array(6).fill(0); for (let i = 0; i < a.sigPedido; i++) es.lista[i % es.lista.length].h.forEach((q) => lin[(q / 24) | 0]++); const tl = lin.reduce((x, y) => x + y, 0);
  const pt = [0, 0, 0]; let met = 0; for (let j = 0; j < a.M; j++) { met += a.pMetros[j] - ct.pM[j]; for (let k = 0; k < 3; k++) pt[k] += (a.pTiempo[j * 3 + k] - ct.pT[j * 3 + k]) / MIN; }
  parentPort.postMessage({ id: t.id, ritmo: (a.hechos - ct.hechos) / 8, porHora, zonas, epis, lin: lin.map((v) => v / tl), pers: { met, and: pt[0], cog: pt[1], resto: pt[2] },
    rob: Array.from({ length: t.n }, (_, i) => { const d = (k) => (a.rTiempo[i * 5 + k] - ct.rT[i * 5 + k]) / MIN; return [a.rHechos[i] - h0[i], d(0) + d(2) + d(3), d(1), d(4), a.rMetros[i] - m0[i]]; }) });
});
const iso = (d) => d.toISOString().slice(0, 10), suma = (d, n) => new Date(d.getTime() + n * 864e5), real = (r) => r() / 4294967296;
export function dias(c = CASO) { const l = []; for (let d = new Date(c.desde + 'T00:00:00Z'); iso(d) <= c.hasta; d = suma(d, 1)) l.push({ f: iso(d), s: d.getUTCDay(), m: d.getUTCMonth(), a: d.getUTCFullYear(), g: d.getUTCDate() }); return l; }
const tanda = (f, c = CASO) => c.tandas.reduce((a, [d, n]) => (f >= d ? { d, n } : a), { d: null, n: 0 });
export function demanda(d, r, c = CASO, prev = false) {                      // prev: lo que esperaba el estudio, sin sorpresas ni semana de ofertas
  const t = (d.a - 2025) * 12 + d.m + d.g / 31, q = c.base * (1 + c.crece) ** (t / 12) * c.mes[d.m] * c.dia[d.s]; if (prev) return Math.round(q);
  const oferta = d.m === 10 && d.g >= 23 ? 1.14 : d.m === 11 && d.g <= 3 ? 1.1 : d.m === 0 && d.g >= 7 && d.g <= 14 ? 1.08 : 1; return Math.round(q * oferta * (0.965 + 0.07 * real(r)));
}
if (isMainThread && process.argv[1].endsWith('implantacion.mjs')) {
  const t0 = Date.now(), D = dias().filter((d) => d.s !== 0 && !CASO.festivos.includes(d.f)), rA = azar(20260302), av = Array.from({ length: 20 }, () => 0), tareas = [];
  const pr = (i, f) => (i === 6 && f >= '2026-09-14' ? 0.2 : i === 12 ? 0.05 : 0.011);        // R-07 falla de la batería desde septiembre; R-13, algo más que el resto
  for (const d of D) for (const t of d.s === 6 ? ['S', 'R'] : ['M', 'T', 'N']) {
    const { n } = tanda(d.f), fuera = []; if (d.s !== 6 && t !== 'N') for (let i = 0; i < n; i++) { if (av[i] > 0) av[i]--; else if (real(rA) < pr(i, d.f)) av[i] = 1 + Math.floor(real(rA) * 3); if (av[i] > 0) fuera.push(i); }
    const dentro = Array.from({ length: n }, (_, i) => i).filter((i) => !fuera.includes(i)); for (let i = dentro.length - 1; i > 0; i--) { const j = rA() % (i + 1); [dentro[i], dentro[j]] = [dentro[j], dentro[i]]; }
    tareas.push({ id: `${d.f}${t}`, f: d.f, t, n: dentro.length, previstos: n, dentro, semilla: 100000 + tareas.length * 7 });
  }
  const res = new Map(), cola = tareas.slice().sort((a, b) => b.n - a.n); await new Promise((ok, mal) => { for (let w = 0; w < 26; w++) { const k = new Worker(fileURLToPath(import.meta.url)); const da = () => { const t = cola.shift(); if (t) k.postMessage({ id: t.id, t: t.t, n: t.n, semilla: t.semilla }); else k.terminate(); }; k.on('message', (m) => { res.set(m.id, m); if (res.size === tareas.length) ok(); da(); }); k.on('error', mal); da(); } });
  const habil = D.filter((d) => d.s !== 6).map((d) => d.f), pos = new Map(habil.map((f, i) => [f, i]));
  const factor = (f, t) => { const w = tanda(f); let q = f >= CASO.obras && !w.n ? 0.95 : 1; if (w.n) q *= 1 - 0.12 * Math.exp(-((pos.get(f) ?? 0) - pos.get(w.d)) / 15); if (f >= '2026-06-15' && f <= '2026-06-17') q *= 0.72; if (f === '2026-09-02' && t === 'M') q *= 0.6; return q; };
  // ---- la cola: qué turnos se abren y cuánto sale en cada uno
  const rD = azar(77), turnos = [], porDia = [], M = new Map(tareas.map((t) => [t.id, t])); let cola2 = 0;
  const abre = (d, t) => { const q = res.get(d.f + t), w = M.get(d.f + t), ritmo = q.ritmo * factor(d.f, t), hechos = Math.min(Math.round(ritmo * 8), cola2); cola2 -= hechos; turnos.push({ f: d.f, t, q, w, ritmo, hechos, act: hechos / ritmo }); };
  for (const d of D) {
    if (d.s === 6) { if (cola2 > 1000) { abre(d, 'S'); if (cola2 > 1700) abre(d, 'R'); porDia.at(-1).sab = 1; } continue; }
    const entran = demanda(d, rD); cola2 += entran; abre(d, 'M'); abre(d, 'T'); if (d.f < CASO.sinNoche || cola2 > 1500) abre(d, 'N'); porDia.push({ f: d.f, entran, quedan: cola2 });
  }
  // ---- lo previsto en el estudio: la curva de la simulación, sin averías, sin aprendizaje y con la noche cerrada desde mayo
  const curva = JSON.parse(readFileSync(new URL('./datos/curva_p6.json', import.meta.url))).map((q) => q.x), plan = []; { let c = 0; for (const d of D) { if (d.s === 6) { if (c > 1000) { const h = Math.min(c, curva[tanda(d.f).n] * 8); c -= h; plan.push([d.f, h, 1]); } continue; } c += demanda(d, null, CASO, true); const n = tanda(d.f).n, k = d.f < '2026-05-04' || c > curva[n] * 16 + 1500 ? 3 : 2, h = Math.min(c, Math.round(curva[n] * 8 * k)); c -= h; plan.push([d.f, h, k]); } }
  // ---- tablas
  const r1 = (v) => Math.round(v * 10) / 10, r2 = (v) => Math.round(v * 100) / 100, mes = (f) => f.slice(0, 7);
  const T = turnos.map(({ f, t, q, w, ritmo, hechos, act }) => { const k = act / 8, s = (j) => q.rob.reduce((a, b) => a + b[j], 0) * k; return { f, t, previstos: w.previstos, robots: w.n, hechos, ritmo: r1(ritmo), act: r2(act), km: r1((q.pers.met * k) / 1000), and: r1((q.pers.and * k) / 60), cog: r1((q.pers.cog * k) / 60), tr: r1(s(1) / 60), es: r1(s(2) / 60), at: r1(s(3) / 60) }; });
  const rob = new Map(), atas = new Map();
  for (const { f, t, q, w, ritmo, act } of turnos) { const k = act / 8, aj = ritmo / q.ritmo; if (w.previstos) for (let i = 0; i < w.previstos; i++) { const c = `${mes(f)}|${t}|${i + 1}`, o = rob.get(c) || [0, 0, 0, 0, 0, 0, 0]; o[0]++; const j = w.dentro.indexOf(i); if (j >= 0) { const v = q.rob[j]; o[1]++; o[2] += v[0] * k * aj; o[3] += (v[1] * k) / 60; o[4] += (v[2] * k) / 60; o[5] += (v[3] * k) / 60; o[6] += (v[4] * k) / 1000; } rob.set(c, o); }
    for (let h = 0; h < 8; h++) { const p = Math.max(0, Math.min(1, act - h)); if (!p) continue; for (let z = 0; z < 8; z++) { const c = `${mes(f)}|${t}|${(DESDE[t] + h) % 24}|${z}`, o = atas.get(c) || [0, 0, 0, 0]; o[0] += p; o[1] += q.zonas[h][z] * p; o[2] += q.epis[h][z] * p; if (z < 6) o[3] += q.porHora[h] * p * q.lin[z] * aj; atas.set(c, o); } } }
  const visto = (id) => { const t = M.get(id); return { f: t.f, t: t.t, semilla: t.semilla, n: t.n, dentro: t.dentro, previstos: t.previstos }; };
  const conR07 = tareas.filter((t) => t.f >= '2026-11-03' && t.t === 'T' && t.n === 19 && !t.dentro.includes(6) && [2, 3, 4].includes(new Date(t.f + 'T12:00').getDay())).map((t) => t.f); console.log('tardes con el R-07 fuera:', conR07.join(' '));
  const sal = { repite: { antes: visto('2025-11-11T'), ahora: visto((conR07[0] || '2026-11-10') + 'T') }, caso: { personas: 6, robots: 20, jornada: 8, obras: CASO.obras, tandas: CASO.tandas, sinNoche: CASO.sinNoche, desde: CASO.desde, hasta: CASO.hasta }, turnos: T, dias: porDia, plan: plan.map(([f, h, k]) => [f, Math.round(h), k]), curva: curva.slice(0, 61).map(r1),
    robots: [...rob].map(([k, o]) => [...k.split('|').map((v, i) => (i === 2 ? +v : v)), o[0], o[1], ...o.slice(2).map(r1)]), atascos: [...atas].map(([k, o]) => [...k.split('|').map((v, i) => (i > 1 ? +v : v)), r2(o[0]), r1(o[1]), r1(o[2]), Math.round(o[3])]) };
  writeFileSync(new URL('./datos/implantacion.json', import.meta.url), JSON.stringify(sal));
  console.log(tareas.length, 'turnos simulados,', T.length, 'abiertos ·', sal.robots.length, 'filas de robots ·', sal.atascos.length, 'de atascos ·', (JSON.stringify(sal).length / 1024).toFixed(0), 'KB ·', ((Date.now() - t0) / 1000).toFixed(1), 's');
  const mm = [...new Set(T.map((t) => mes(t.f)))]; console.log('mes      entran  hechos turnos(M T N S R) ritmo robots h.pers ped/h.pers km/ped mismo día | tr es at (min/h) | plan hechos turnos');
  for (const m of mm) { const l = T.filter((t) => mes(t.f) === m), d = porDia.filter((q) => mes(q.f) === m), S = (f) => l.reduce((a, b) => a + f(b), 0), n = (t) => l.filter((q) => q.t === t).length, H = l.length * 48, ra = S((q) => q.tr + q.es + q.at) || 1, P = sal.plan.filter((q) => mes(q[0]) === m);
    console.log(m, String(d.reduce((a, b) => a + b.entran, 0)).padStart(8), String(S((q) => q.hechos)).padStart(7), ['M', 'T', 'N', 'S', 'R'].map((t) => String(n(t)).padStart(2)).join(' '), (S((q) => q.hechos) / S((q) => q.act)).toFixed(0).padStart(7), (S((q) => q.robots) / l.length).toFixed(1).padStart(6), String(H).padStart(6), (S((q) => q.hechos) / H).toFixed(1).padStart(6), ((S((q) => q.km) * 1000) / S((q) => q.hechos)).toFixed(0).padStart(6), (100 * d.reduce((a, b) => a + Math.max(0, b.entran - b.quedan), 0) / d.reduce((a, b) => a + b.entran, 0)).toFixed(0).padStart(6) + ' %', '|', [S((q) => q.tr), S((q) => q.es), S((q) => q.at)].map((v) => ((60 * v) / ra).toFixed(1)).join(' '), '|', String(P.reduce((a, b) => a + b[1], 0)).padStart(7), P.reduce((a, b) => a + b[2], 0)); }
}
