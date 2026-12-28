// La nave de preparación dentro de un almacén más grande: suelo de hormigón, estanterías altas al fondo, expedición delante y carga a la derecha
import { THREE, MAT, caja, cil, grupo, en, malla, azar, lienzo } from './kit.js';
import { estanteria, cabecera, alta, camara, cargador, jaula, bulto } from './modelos.js';
const PI = Math.PI, std = (color, roughness = 0.6, metalness = 0, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness, metalness, ...extra });
export const W = 24, F = 18, EXP = 20.7, LET = 'ABCDEF';
const LETRA = "'Segoe UI Semibold', 'Segoe UI', sans-serif";

function hormigon() {                                                             // losa de 24 × 24 m que se repite
  const k = 86, L = 24 * k; const t = lienzo(L, L, (x) => { const r = azar(99); x.fillStyle = '#C9CBCB'; x.fillRect(0, 0, L, L);
    for (let i = 0; i < 520; i++) { const R = 60 + r() * 330, a = r() * L, b = r() * L, c = r() < 0.5 ? '255,255,255' : '120,124,126', o = 0.02 + r() * 0.045; for (const [u, v] of [[0, 0], [L, 0], [-L, 0], [0, L], [0, -L]]) { const g = x.createRadialGradient(a + u, b + v, 0, a + u, b + v, R); g.addColorStop(0, `rgba(${c},${o})`); g.addColorStop(1, `rgba(${c},0)`); x.fillStyle = g; x.fillRect(a + u - R, b + v - R, 2 * R, 2 * R); } }
    for (let i = 0; i < 26000; i++) { x.fillStyle = r() < 0.5 ? 'rgba(255,255,255,.12)' : 'rgba(70,74,78,.10)'; const s = 1 + r() * 2; x.fillRect(r() * L, r() * L, s, s); }
    x.strokeStyle = 'rgba(96,101,105,.38)'; x.lineWidth = 2; for (let i = 0; i < 24; i += 6) { x.beginPath(); x.moveTo(i * k + 1, 0); x.lineTo(i * k + 1, L); x.moveTo(0, i * k + 1); x.lineTo(L, i * k + 1); x.stroke(); } }, { repite: true });
  return t;
}
const PX = -14, PZ = -14, PL = 56;                                                // plano de la pintura: de −14 a 42 m
function pintura() {
  const k = 70; return lienzo(PL * k, PL * k, (x) => {
    x.setTransform(k, 0, 0, k, -PX * k, -PZ * k); const AM = '#F2B705', BL = 'rgba(255,255,255,.9)', r = (a, b, c, d, q = AM) => { x.fillStyle = q; x.fillRect(a, b, c, d); }, marco = (a, b, c, d, g = 0.06, q = AM) => { r(a, b, c, g, q); r(a, b + d - g, c, g, q); r(a, b, g, d, q); r(a + c - g, b, g, d, q); };
    // límite de la zona de preparación y calles de alrededor
    marco(-0.55, -0.55, W + 1.1, EXP + 1.0, 0.09); r(-0.55, 24.1, 42, 0.09); r(27.4 - 2.95, -0.55, 0.09, 24.6);
    // pasillos: eje discontinuo, carriles y flechas
    for (let a = 0; a < 6; a++) { r(4 * a + 1.02, 2.05, 0.05, 11.8, BL); r(4 * a + 2.93, 2.05, 0.05, 11.8, BL); for (let z = 2.3; z < 12.2; z += 0.9) r(4 * a + 1.975, z, 0.05, 0.45, BL); }
    for (const z of [0.97, 14.97]) for (let i = 0.4; i < W - 0.4; i += 1.2) r(i, z, 0.6, 0.05, BL);
    const flecha = (cx, cz, g, q = BL) => { x.save(); x.translate(cx, cz); x.rotate(g); x.fillStyle = q; x.beginPath(); for (const [u, v] of [[0, -0.4], [0.18, -0.12], [0.055, -0.12], [0.055, 0.36], [-0.055, 0.36], [-0.055, -0.12], [-0.18, -0.12]]) x.lineTo(u, v); x.fill(); x.restore(); };
    for (let a = 0; a < 6; a++) for (const z of [4, 8]) { flecha(4 * a + 1.5, z, PI); flecha(4 * a + 2.5, z + 1.5, 0); } for (const i of [3.2, 9.2, 15.2, 21.2]) { flecha(i, 0.5, -PI / 2); flecha(i + 1.6, 1.5, PI / 2); flecha(i, 14.5, -PI / 2); flecha(i + 1.6, 15.5, PI / 2); }
    for (let i = 0; i < 4; i++) { const p = 6 * i; r(p + 0.06, 16.04, 4.88, 0.92, 'rgba(0,84,66,.13)'); marco(p + 0.03, 16.02, 4.94, 0.96, 0.05, BL); marco(p + 3.06, 16.08, 0.88, 0.84, 0.045, BL); flecha(p + 0.5, 16.5, PI); flecha(p + 4.5, 16.5, 0); }
    for (let i = 0; i < 7; i++) marco(1.0 + i * 3.35, 18.8, 1.15, 1.2, 0.05, BL);
    // calle de expedición y zona de carga
    for (let i = -13; i < 41; i += 2.4) r(i, 22.7, 1.2, 0.07, BL); marco(26.2, 3.6, 3.0, 9.7, 0.06, BL);
    x.fillStyle = 'rgba(255,255,255,.82)'; x.textBaseline = 'alphabetic'; x.font = `700 1.1px ${LETRA}`; x.fillText('EXPEDICIÓN', 6.6, 26.4); x.save(); x.translate(30.6, 12.9); x.rotate(-PI / 2); x.fillText('CARGA', 0, 0); x.restore();
  });
}
export function construye() {
  const suelo = new THREE.Group(), lejos = new THREE.Group(), t = hormigon(); t.repeat.set(6, 6);
  const s = malla(new THREE.PlaneGeometry(144, 144).rotateX(-PI / 2), std('#ffffff', 0.45, 0, { map: t })); s.position.set(12, 0, 12); s.castShadow = false; suelo.add(s);
  const p = malla(new THREE.PlaneGeometry(PL, PL).rotateX(-PI / 2), std('#ffffff', 0.55, 0, { map: pintura(), transparent: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })); p.position.set(PX + PL / 2, 0.003, PZ + PL / 2); p.castShadow = false; p.renderOrder = 1; suelo.add(p);
  // reserva: dos filas dobles por la izquierda (a lo largo de Z) y dos por el fondo (a lo largo de X)
  const fila = (n, sem, x, z, giro, prot = true) => { const q = new THREE.Group(); q.add(alta(n, sem, prot)); q.rotation.y = giro; q.position.set(x, 0, z); lejos.add(q); };
  fila(20, 301, -2.7, -9, 0); fila(20, 302, -2.8, 41, PI, false); fila(20, 303, -7.9, -9, 0); fila(20, 304, -8.0, 41, PI, false);
  fila(20, 311, 41, -2.7, -PI / 2); fila(20, 312, -9, -2.8, PI / 2, false); fila(20, 313, 41, -7.9, -PI / 2); fila(20, 314, -9, -8.0, PI / 2, false);
  for (let i = 0; i < 4; i++) { const c = camara(), d = camara(); c.scale.setScalar(1.5); d.scale.setScalar(1.5); c.rotation.set(0.5, PI / 2, 0, 'YXZ'); c.position.set(-1.45, 4.95, 3.5 + i * 5); d.rotation.set(0.5, 0, 0, 'YXZ'); d.position.set(3.5 + i * 5, 4.95, -1.45); lejos.add(c, d); }
  // delante: jaulas listas para salir, cartón plano y bolardos
  const r = azar(5); for (let i = 0; i < 6; i++) { const q = jaula({ n: 8 - (i % 3), semilla: 60 + i }); q.position.set(3.2 + i * 1.35, 0, 28.4 + (r() - 0.5) * 0.06); lejos.add(q); if (i < 5) { const u = jaula({ n: 6 + (i % 3), semilla: 80 + i }); u.position.set(3.2 + i * 1.35, 0, 30.2); lejos.add(u); } }
  for (let i = 0; i < 9; i++) lejos.add(caja(1.1, 0.03, 0.8, 14.6 + (r() - 0.5) * 0.05, 0.02 + i * 0.031, 28.2, MAT.carton[i % 5], 0.003)); for (let i = 0; i < 3; i++) lejos.add(en(bulto(0.6, 0.4, 0.5, r), 16.3 + i * 0.75, 0, 28.1));
  const bolardo = (x, z) => lejos.add(cil(0.08, 0.08, 0.9, x, 0.45, z, MAT.protector), cil(0.082, 0.082, 0.1, x, 0.62, z, MAT.grafito), cil(0.14, 0.14, 0.015, x, 0.008, z, MAT.aceroMate));
  for (const z of [0, 4, 8, 12, 16, 20.6]) bolardo(24.75, z); for (const x of [0.2, 6, 12, 18]) bolardo(x, 21.15);
  return { suelo, lejos };
}
export const CARGA = { x: 26.5, z: (i) => 4.5 + i * 1.55, n: 6 };
export function cargadores() { const g = new THREE.Group(); for (let i = 0; i < CARGA.n; i++) { const c = cargador(); c.position.set(CARGA.x, 0, CARGA.z(i)); g.add(c); } return g; }
// Bloques de estanterías de preparación. tipo 'izq' (sin espalda), 'doble' o 'der'
export function bloque(tipo, semilla) {
  const g = new THREE.Group(), L = 0.985, uno = (x, sem, cara) => { const e = estanteria(12, sem, { cara }); const c = new THREE.Group(); c.add(e); c.scale.z = L; c.position.x = x; g.add(c); };
  if (tipo !== 'izq') uno(0.04, semilla, -1); if (tipo !== 'der') uno(tipo === 'izq' ? 0.08 : 1.08, semilla + 50, 1); return g; // origen: x de la casilla de la izquierda, z=2
}
export function cabeceras(tipo, la, lb) { const g = new THREE.Group(); if (tipo !== 'izq') g.add(en(cabecera(la, 0.88), 0.04, 0, 11.825)); if (tipo !== 'der') g.add(en(cabecera(lb || la, 0.88), tipo === 'izq' ? 0.08 : 1.08, 0, 11.825)); return g; }
export const BLOQUES = [{ x: 0, t: 'izq', a: 'A' }, ...[0, 1, 2, 3, 4].map((i) => ({ x: 4 * i + 3, t: 'doble', a: LET[i], b: LET[i + 1] })), { x: 23, t: 'der', a: 'F' }];
export const PUESTO = { x: (i) => 6 * i + 2.75, z: 17.42 };
