// Cinco minutos de dos turnos del calendario, tal como los verían las cámaras: el mismo martes de noviembre, sin robots (2025) y con ellos (2026).
// node repeticion.mjs   → datos/repeticion.json
import { readFileSync, writeFileSync } from 'node:fs'; import { escenarioTurno, Nave, HORA, zona, LET } from './nave_caso.js'; import { R, P, TICS_S } from './motor.js';
export const ALF = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ!#$%&()*+,-./:;<=>?@[]^_{|}~';   // 64 signos, sin pares mayúscula/minúscula
const DUR = 1500, PREVIO = 3000, PERS = 6, W = 24, SALTO = 4 * HORA + HORA / 3, HORA0 = 18 * 3600, c2 = (v) => ALF[v >> 6] + ALF[v & 63], lim = (v, a, b) => Math.max(a, Math.min(b, v));
const pos = (x, z) => c2(lim(Math.round(x * 3 - 0.5), 0, 71) * 54 + lim(Math.round(z * 3 - 0.5), 0, 53)), dir = (a, b) => { const d = b - a; return d === 1 ? 0 : d === -1 ? 1 : d > 0 ? 2 : 3; };
const reloj = (t) => { const s = HORA0 + Math.floor(t / TICS_S), q = (v) => String(v).padStart(2, '0'); return `${q(Math.floor(s / 3600))}:${q(Math.floor(s / 60) % 60)}:${q(s % 60)}`; };
const sitioDe = (c, pl) => { const z = zona(c, pl); return z < 6 ? `el pasillo ${LET[z]}` : z === 7 ? 'los puestos' : 'el cruce de los pasillos'; };
export function filma(v, nave) {
  const es = escenarioTurno({ semilla: v.semilla, sitio: 'real', desde: 14, ritmo: v.n ? 240 + v.n * 9 : 257, cuantos: 5400 }), a = new Nave(es, { robots: v.n, personas: PERS }), pl = a.pl, N = v.n, id = v.dentro.map((i) => i + 1);
  a.avanza(HORA / 3).corta(); const ini = a.rHechos.slice(), tIni = a.rTiempo.slice(), hIni = a.hechos; a.avanza(SALTO - HORA / 3 - PREVIO);
  const dR = new Array(N).fill(0), dP = new Array(PERS).fill(3), r = Array.from({ length: N }, () => ''), p = Array.from({ length: PERS }, () => ''), k = Array.from({ length: PERS }, () => ''), lleva = Array.from({ length: N }, () => ({ e: -1, t: 0, s: '' })), fichas = Array.from({ length: N }, () => []), sucesos = [], conCarro = (j) => j >= a.K; let cuenta = [], h0 = 0;
  const ficha = (i) => { const d = (q) => a.rTiempo[i * 5 + q] - tIni[i * 5 + q], z = zona(Math.max(0, a.rC[i]), pl); return [a.rHechos[i] - ini[i], Math.round((d(0) + d(2) + d(3)) / TICS_S), Math.round(d(1) / TICS_S), Math.round(d(4) / TICS_S), z]; };
  const mide = (t) => {
    if (t % 4 === 0) { cuenta.push(lim(a.hechos - h0, 0, 63)); for (let i = 0; i < N; i++) { const de = a.rDe[i], c = a.rC[i], f = a.rT[i] > 0 && a.rE[i] === R.ANDA ? 1 - a.rT[i] / a.rTT[i] : 1; if (de !== c) dR[i] = dir(de, c);
      const x = (de % W) + ((c % W) - (de % W)) * f + 0.5, z = ((de / W) | 0) + (((c / W) | 0) - ((de / W) | 0)) * f + 0.5, est = a.rE[i] === R.ESPERA ? 1 : a.rE[i] === R.ANDA && a.rT[i] === 0 && a.rEsp[i] >= 5 ? 2 : 0, car = a.rK[i] === 0 ? 0 : a.rPuesto[i] >= 0 || a.rK[i] >= 3 ? 2 : 1; r[i] += pos(x, z) + ALF[dR[i] + 4 * car + 12 * est]; const L = lleva[i]; if (L.e !== est) { L.e = est; L.t = t - (t ? 0 : est === 1 ? a.rAguarda[i] : est === 2 ? a.rEsp[i] : 0); } L.s += ALF[lim(Math.floor((t - L.t) / TICS_S), 0, 63)]; } }
    if (t % 25 === 0) for (let i = 0; i < N; i++) fichas[i].push(ficha(i));
    for (let j = 0; j < PERS; j++) { if (t % (conCarro(j) ? 5 : 4)) continue;
      const de = a.pDe[j], c = a.pC[j], f = a.pT[j] > 0 && (a.pE[j] === P.VA || a.pE[j] === P.C_ANDA) ? 1 - a.pT[j] / a.pTT[j] : 1, cx = c % W, cz = (c / W) | 0, pas = cz >= pl.y0 && cz < pl.yFO; if (de !== c) dP[j] = dir(de, c);
      const x = (de % W) + (cx - (de % W)) * f + 0.5, z = ((de / W) | 0) + (cz - ((de / W) | 0)) * f + 0.5, lado = cx % 4 === 1 ? 1 : cx % 4 === 2 ? -1 : 0, coge = a.pE[j] === P.COGE || a.pE[j] === P.C_COGE, v2 = [[1, 0], [-1, 0], [0, 1], [0, -1]][dP[j]], mira = lado > 0 ? 1 : 0;
      if (conCarro(j)) { k[j] += pos(x + v2[0] * 0.34, z + v2[1] * 0.34) + ALF[dP[j] + 4 * (a.pK[j] === 0 ? 0 : a.pRuta[j] === null || a.pK[j] >= 2 ? 2 : 1)]; p[j] += coge && pas ? pos(cx + 0.5 + lado * 0.67, cz + 0.5) + ALF[mira + 4] : pos(x - v2[0] * 0.5, z - v2[1] * 0.5) + ALF[dP[j] + (a.pE[j] === P.C_ANDA ? 12 : 8)]; }
      else { const centro = (q, c0) => c0 + Math.sign(q - c0) * 0.17; let X = x, Z = z; if (pas) X = centro(x, 4 * ((cx / 4) | 0) + 2); else if (cz <= 1) Z = centro(z, 1); else if (cz === 14 || cz === 15) Z = centro(z, 15); p[j] += pos(X, Z) + ALF[(coge ? mira : dP[j]) + 4 * (coge ? 1 : a.pE[j] === P.VA && a.pT[j] > 0 ? 0 : 2)]; } }
  };
  // Sucesos: atascos de tres robots o más, esperas largas y el recuento de cada minuto
  const vivo = new Map(), ultimo = new Map(), avisado = new Set(); let minuto = a.hechos;
  const mira = (t) => {
    const g = new Map(); for (let i = 0; i < N; i++) if (a.rE[i] === R.ANDA && a.rT[i] === 0 && a.rEsp[i] >= 25) { const s = sitioDe(a.rC[i], pl); g.set(s, [...(g.get(s) || []), id[i]]); }
    for (const [s, l] of g) { const q = vivo.get(s); if (!q && l.length >= 3 && t - (ultimo.get(s) ?? -999) > 150) { ultimo.set(s, t); const e = { t, tipo: 2, que: `Atasco en ${s}`, det: `${l.length} robots parados: ${l.map((v) => 'R-' + String(v).padStart(2, '0')).join(', ')}` }; vivo.set(s, { t, e }); sucesos.push(e); } }
    for (const [s, q] of vivo) if ((g.get(s) || []).length < 2) { if (t - q.t >= 40) sucesos.push({ t, tipo: 0, que: `Se despeja ${s}`, det: `${Math.round((t - q.t) / TICS_S)} segundos parados` }); vivo.delete(s); }
    for (let i = 0; i < N; i++) { const c = `${i}|${a.rPed[i]}|${a.rK[i]}`; if (a.rE[i] === R.ESPERA && a.rAguarda[i] >= 60 * TICS_S && !avisado.has(c)) { avisado.add(c); sucesos.push({ t, tipo: 1, que: `R-${String(id[i]).padStart(2, '0')} espera a una persona`, det: `Un minuto parado en ${sitioDe(a.rC[i], pl)}` }); } }
    if (t % 300 === 0 && t > -PREVIO) { sucesos.push({ t, tipo: 0, que: `${a.hechos - minuto} pedidos en el último minuto`, det: `${(a.hechos - hIni).toLocaleString('es-ES', { useGrouping: 'always' })} desde que empezó el turno` }); minuto = a.hechos; }
  };
  for (let t = -PREVIO; t < 0; t++) { if (t % 5 === 0) mira(t); a.paso(); } h0 = a.hechos;     // diez minutos antes, para que la lista no empiece vacía
  mide(0); mira(0); for (let t = 1; t <= DUR; t++) { a.paso(); mide(t); if (t % 5 === 0) mira(t); }
  const filas = []; r.forEach((s, i) => filas.push([nave, 0, id[i], 4, s], [nave, 5, id[i], 4, lleva[i].s])); p.forEach((s, j) => filas.push([nave, 1, j + 1, conCarro(j) ? 5 : 4, s])); k.forEach((s, j) => { if (s) filas.push([nave, 2, j + 1, 5, s]); }); filas.push([nave, 3, 0, 4, cuenta.map((q) => ALF[q]).join('')]);
  for (let i = 0, q = 0; i < v.previstos; i++) if (!v.dentro.includes(i)) filas.push([nave, 0, i + 1, DUR / 2, (pos(27.35 - 0, 4.5 + 1.55 * q++) + ALF[0]).repeat(3)]);
  return { filas, fichas: Object.fromEntries(id.map((n, i) => [n, fichas[i]])), sucesos: sucesos.map((e) => ({ s: e.t / TICS_S, hora: reloj(e.t), tipo: e.tipo, que: e.que, det: e.det })), turno: a.hechos - hIni, robots: N, fecha: v.f };
}
const c = JSON.parse(readFileSync(new URL('./datos/implantacion.json', import.meta.url))).repite, antes = filma(c.antes, 0), ahora = filma(c.ahora, 1);
writeFileSync(new URL('./datos/repeticion.json', import.meta.url), JSON.stringify({ alfabeto: ALF, tics: DUR, hora: '18:00', antes: { ...antes, filas: undefined }, ahora: { ...ahora, filas: undefined }, filas: [...antes.filas, ...ahora.filas] }));
console.log('antes:', antes.fecha, antes.turno, 'pedidos en 4 h ·', antes.sucesos.length, 'sucesos | ahora:', ahora.fecha, ahora.robots, 'robots,', ahora.turno, 'pedidos en 4 h ·', ahora.sucesos.length, 'sucesos'); console.log(ahora.sucesos.map((e) => `${e.hora} [${e.tipo}] ${e.que} · ${e.det}`).join('\n')); console.log('R-05:', JSON.stringify(ahora.fichas[5]?.slice(-1)), 'fuera de servicio:', c.ahora.previstos - c.ahora.n);
