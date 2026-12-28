// La nave del caso: el mismo motor, con los artículos siempre en el mismo sitio y la mezcla de pedidos según la hora.
import { BASE, plano, azar, Almacen, R, TICS_S } from './motor.js';
export const HORA = 3600 * TICS_S, LET = 'ABCDEF';
// Artículos muy pedidos (A) y medios (B) por pasillo, de 24 huecos cada uno
export const SITIO = {
  estudio: { A: [5, 5, 4, 5, 4, 5], B: [7, 7, 8, 7, 7, 7] },      // lo que suponía el estudio previo: repartidos por toda la nave
  real: { A: [2, 3, 10, 9, 2, 2], B: [8, 7, 6, 6, 8, 8] },        // lo que hay: juntos en C y D
};
// Peso de los artículos A según la hora del día (los B pesan 3 y los C, 1)
export const PESO_A = [6, 6, 6, 6, 6, 6, 5, 5, 6, 7, 8, 8, 7, 7, 7, 8, 9, 11, 12, 12, 11, 9, 7, 6];
let guardado = null;
export function naveBase(op0 = {}) { if (!guardado) { const op = { ...BASE, ...op0 }; guardado = { op, pl: plano(op) }; } return guardado; }
export function clases(sitio, pl, semilla = 41) {
  const r = azar(semilla), c = new Uint8Array(pl.huecos.length).fill(2), D = pl.D * 2;
  for (let a = 0; a < pl.A; a++) { const h = Array.from({ length: D }, (_, i) => a * D + i); for (let i = D - 1; i > 0; i--) { const j = r() % (i + 1); [h[i], h[j]] = [h[j], h[i]]; } h.forEach((q, i) => { c[q] = i < SITIO[sitio].A[a] ? 0 : i < SITIO[sitio].A[a] + SITIO[sitio].B[a] ? 1 : 2; }); }
  return c;
}
// Pedidos de un turno: empieza a la hora «desde» y cambia de mezcla cada «ritmo» pedidos
export function escenarioTurno({ semilla, sitio, desde, ritmo, cuantos }) {
  const { op, pl } = naveBase(), clase = clases(sitio, pl), r = azar(semilla), nh = pl.huecos.length, rango = op.tCogerMax - op.tCogerMin + 1, lista = new Array(cuantos);
  let acum, tot, hA = -1;
  for (let i = 0; i < cuantos; i++) {
    const h = (desde + Math.min(8, Math.floor(i / ritmo))) % 24;
    if (h !== hA) { hA = h; acum = new Int32Array(nh); tot = 0; const w = [PESO_A[h], 3, 1]; for (let q = 0; q < nh; q++) { tot += w[clase[q]]; acum[q] = tot; } }
    let v = r() % 100, k = 0; while (v >= op.lineas[k]) { v -= op.lineas[k]; k++; }
    const hs = [], ts = []; while (hs.length < k + 1) { const u = r() % tot; let a = 0, b = nh - 1; while (a < b) { const m = (a + b) >> 1; if (acum[m] > u) b = m; else a = m + 1; } if (!hs.includes(a)) { hs.push(a); ts.push(op.tCogerMin + (r() % rango)); } }
    lista[i] = { h: hs, t: ts };
  }
  return { op, pl, lista, clase, rutasR: new Map(), rutasP: new Map() };
}
// El motor de siempre, contando además los pedidos de cada robot y los atascos de más de 10 segundos
export class Nave extends Almacen {
  constructor(es, cambios) { super(es, cambios); this.rHechos = new Int32Array(this.N); this.rMetros = new Int32Array(this.N); this.episodios = new Int32Array(this.pl.n); this.antes = new Int16Array(this.N).fill(-1); }
  pedidoRobot(i, desde) { if (this.rPed[i] >= 0) this.rHechos[i]++; super.pedidoRobot(i, desde); }
  paso() { super.paso(); for (let i = 0; i < this.dentro; i++) { if (this.rE[i] === R.ANDA && this.rT[i] === 0 && this.rEsp[i] === 50) this.episodios[this.rC[i]]++; if (this.rC[i] !== this.antes[i]) { this.rMetros[i]++; this.antes[i] = this.rC[i]; } } }
}
// Zona de una casilla: 0–5 pasillos (con sus dos bocas), 6 cruces, 7 puestos
export function zona(c, pl) { const x = c % pl.W, y = (c / pl.W) | 0; if (y >= pl.yB) return 7; if (y >= pl.y0 && y < pl.yFO) return (x / 4) | 0; return 6; }
