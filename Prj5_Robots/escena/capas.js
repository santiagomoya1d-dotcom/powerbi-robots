// Las capas que se incrustan en el informe. Cada función es un trabajo aparte.
import { Estudio, aLienzo, ISO, ALTO } from './foto.js';
import { THREE, MAT, caja, en, grupo, compacta, azar, lienzo } from './kit.js';
import * as Q from './modelos.js'; import * as V from './nave.js';
const PI = Math.PI, GIRO = [PI / 2, -PI / 2, 0, PI]; export const A = 44;                 // px por metro de eje isométrico
const SEM = { izq: 100, d0: 107, d1: 114, d2: 121, der: 142 }, cual = (i) => (i === 0 ? 'izq' : i === 6 ? 'der' : ['d0', 'd1', 'd2', 'd0', 'd1'][i - 1]);
const bloque = (k) => compacta(V.bloque(k[0] === 'd' && k !== 'der' ? 'doble' : k, SEM[k]));
function estanterias() { return V.BLOQUES.map((b, i) => { const o = bloque(cual(i)); const g = grupo(o); g.position.set(b.x, 0, 2); return g; }); }
const cabs = () => V.BLOQUES.map((b) => { const g = grupo(compacta(V.cabeceras(b.t, b.a, b.b))); g.position.set(b.x, 0, 2); return g; });
const puestos = () => [0, 1, 2, 3].map((i) => { const g = grupo(compacta(Q.puesto(i + 1))); g.position.set(V.PUESTO.x(i), 0, V.PUESTO.z); return g; });
export const SOL = [0.42, 1.1, 0.72];                                               // luz común a todas las capas
export async function fondo({ guarda, di }, n = 200, nom = 'fondo') {
  const e = new Estudio(), { suelo, lejos } = V.construye(), w = 2420, h = 1496, an = [1122, 189], ce = [an[0] + 2 * A, Math.round(an[1] + 22 * ISO * A)];          // an: dónde cae el origen; ce: dónde cae el centro
  const im = e.foto({ ver: [suelo, compacta(lejos)], tapa: [...estanterias(), ...cabs(), ...puestos()], w, h, ppm: A, ancla: ce, centro: [12, 0, 10], n, radio: 46, mapa: 8192, sol: SOL });
  await di(JSON.stringify({ capa: 'fondo', w, h, an })); await guarda(`${nom}.png`, aLienzo(im));
}
// Prueba rápida: todo junto con pocas muestras, para ver materiales y luz
export async function prueba({ guarda, di }) {
  const e = new Estudio(), { suelo, lejos } = V.construye(), w = 2420, h = 1496, ce = [1210, 748], q = [compacta(V.cargadores())];
  const pon = (o, x, z, d) => { const g = grupo(o); g.rotation.y = GIRO[d]; g.scale.setScalar(KR); g.position.set(x, 0, z); q.push(compacta(g)); };
  [[1.5, 6.5, 2, 0, 1], [2.5, 9.5, 3, 1, 2], [9.5, 5.5, 2, 2, 1], [9.5, 7.0, 2, 2, 2], [10.5, 10.5, 3, 1, 0], [13.5, 8.5, 2, 1, 1], [14.5, 4.5, 3, 0, 2], [18.5, 14.5, 1, 0, 1], [6.5, 15.5, 0, 0, 2], [27.35, 6.05, 1, 0, 0]].forEach(([x, z, d, es, ca], i) => pon(Q.robot({ carga: ca, estado: es, semilla: 3 + i }), x, z, d));
  [[2.0, 7.6, 0, 'coge', 0], [10.0, 8.7, 0, 'coge', 1], [17.6, 9.2, 2, 'anda', 2], [12.0, 15.0, 0, 'anda', 0]].forEach(([x, z, d, pose, v]) => pon(Q.persona({ pose, f: 0.2, v }), x, z, d));
  const j = [0, 1, 2, 3, 4, 5, 6].map((i) => { const g = grupo(Q.jaula({ n: Math.max(0, 8 - i * 2), semilla: 31 })); g.position.set(1.575 + 3.35 * i, 0, 19.4); return compacta(grupo(g)); });
  const im = e.foto({ ver: [suelo, compacta(lejos), ...estanterias(), ...cabs(), ...puestos(), ...q, ...j], w, h, ppm: A, ancla: ce, centro: [12, 0, 10], n: 48, radio: 46, mapa: 8192, sol: SOL }); await di('prueba lista'); await guarda('prueba.png', aLienzo(im));
}
export async function cargadores({ guarda, di }) { const e = new Estudio(), w = 540, h = 400, an = [60, 330]; const o = grupo(compacta(V.cargadores())); o.position.set(-V.CARGA.x, 0, -V.CARGA.z(V.CARGA.n - 1)); const im = e.foto({ ver: [grupo(o)], w, h, ppm: A, ancla: [an[0] + 4 * A, an[1] - 4 * ISO * A], centro: [0, 0, -4], n: 130, radio: 7, mapa: 4096, suelo: 0, fuerza: 0.6, orla: 12, sol: SOL }); await di(JSON.stringify({ capa: 'cargadores', w, h, an })); await guarda('cargadores.png', aLienzo(im)); }
async function est({ guarda, di }, ks) {
  const e = new Estudio(), todos = estanterias();
  for (const k of ks) { const i = [0, 1, 2, 3, 4, 5, 6].find((j) => cual(j) === k), b = V.BLOQUES[i], w = Math.round(14.3 * A), h = Math.round((14.3 * ISO + 1.62 * ALTO) * A) + 8, an = [Math.round(12.1 * A), Math.round(1.6 * ALTO * A) + 4];
    const im = e.foto({ ver: [todos[i]], tapa: todos.filter((_, j) => j !== i), w, h, ppm: A, ancla: [an[0] - 6 * A, an[1] + 6 * ISO * A], centro: [b.x, 0, 8], n: 160, radio: 22, mapa: 8192, sol: SOL }); await di(JSON.stringify({ capa: k, w, h, an })); await guarda(`est-${k}.png`, aLienzo(im)); await guarda(`est-${k}.webp`, aLienzo(im), 'image/webp', 0.84); }
}
export const est1 = (q) => est(q, ['izq', 'der']); export const est2 = (q) => est(q, ['d0', 'd1']); export const est3 = (q) => est(q, ['d2']);

// ---- hojas de sprites: celdas iguales, de izquierda a derecha y de arriba abajo
const KR = 1.12, KP = 1.06;
async function hoja({ guarda, di }, nombre, lista, { w, h, an, col, radio = 1.9, n = 110, k = 1, fuerza = 0.72, orla = 11, suelo = 0, q = 0.86 }) {
  const e = new Estudio(), c = document.createElement('canvas'); c.width = w * col; c.height = h * Math.ceil(lista.length / col); const x = c.getContext('2d');
  lista.forEach((m, i) => { const o = m.o(), g = grupo(o); g.rotation.y = m.d === undefined ? 0 : GIRO[m.d]; g.scale.setScalar(k); const im = e.foto({ ver: [compacta(grupo(g))], w, h, ppm: A, ancla: an, centro: [0, 0, 0], n, radio, mapa: 1024, suelo, fuerza, orla, halo: m.halo, sol: SOL }); x.drawImage(aLienzo(im), (i % col) * w, ((i / col) | 0) * h); });
  await di(JSON.stringify({ hoja: nombre, w, h, an, col, n: lista.length })); await guarda(`${nombre}.png`, c); await guarda(`${nombre}.webp`, c, 'image/webp', q);
}
const serie = (n, f) => Array.from({ length: n }, (_, i) => f(i));
export const robots = (q) => hoja(q, 'robots', serie(36, (i) => { const d = i % 4, carga = ((i / 4) | 0) % 3, estado = (i / 12) | 0; return { d, halo: Q.haloRobot(estado, d, KR), o: () => Q.robot({ carga, estado, semilla: 3 + carga }) }; }), { w: 132, h: 130, an: [55, 93], col: 6, k: KR });
const gente = (q, v, a, b, nom) => hoja(q, nom, serie(76, (i) => i < 32 ? { d: i >> 3, o: () => Q.persona({ pose: 'anda', f: (i % 8) / 8, v }) } : i < 64 ? { d: (i - 32) >> 3, o: () => Q.persona({ pose: 'empuja', f: (i % 8) / 8, v }) } : i < 72 ? { d: (i - 64) >> 1, o: () => Q.persona({ pose: 'coge', f: (i % 2) / 2 + 0.1, v }) } : { d: i - 72, o: () => Q.persona({ pose: 'espera', v }) }).slice(a, b), { w: 100, h: 126, an: [36, 102], col: 8, k: KP, fuerza: 0.6 });
export const gente0a = (q) => gente(q, 0, 0, 40, 'gente0a'); export const gente0b = (q) => gente(q, 0, 40, 76, 'gente0b'); export const gente1a = (q) => gente(q, 1, 0, 40, 'gente1a'); export const gente1b = (q) => gente(q, 1, 40, 76, 'gente1b');
export async function varios(q) {
  await hoja(q, 'carros', serie(12, (i) => ({ d: i % 4, o: () => Q.carro({ carga: (i / 4) | 0, semilla: 5 }) })), { w: 130, h: 112, an: [55, 74], col: 4 });
  await hoja(q, 'jaulas', serie(9, (i) => ({ o: () => Q.jaula({ n: i, semilla: 31 }) })), { w: 130, h: 134, an: [46, 100], col: 5 });
  await hoja(q, 'puestos', serie(4, (i) => ({ o: () => Q.puesto(i + 1) })), { w: 196, h: 168, an: [98, 112], col: 4, radio: 2.6, suelo: null });
  await hoja(q, 'cabeceras', V.BLOQUES.map((b) => ({ o: () => en(V.cabeceras(b.t, b.a, b.b), -0.98, 0, -11.9) })), { w: 102, h: 136, an: [49, 106], col: 7, suelo: null });
  // mancha de atasco para el mapa de calor del suelo
  const c = document.createElement('canvas'); c.width = 160; c.height = 92; const x = c.getContext('2d'); x.setTransform(1, 0, 0, ISO, 80, 46); const g = x.createRadialGradient(0, 0, 0, 0, 0, 78); [[0, 1], [0.25, 0.82], [0.5, 0.42], [0.75, 0.12], [1, 0]].forEach(([p, a]) => g.addColorStop(p, `rgba(229,53,43,${a})`)); x.fillStyle = g; x.fillRect(-80, -80, 160, 160); await q.guarda('mancha.webp', c, 'image/webp', 0.9);
}
