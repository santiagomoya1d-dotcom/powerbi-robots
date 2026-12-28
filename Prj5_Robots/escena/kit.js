// Piezas básicas: materiales, texturas dibujadas y formas con cantos matados
import * as THREE from './lib/three.module.min.js';
import { RoundedBoxGeometry } from './lib/RoundedBoxGeometry.js';
export { THREE };

export const COL = { viga: '#FC6006', protector: '#FCC006', verde: '#005442', rojo: '#E3261B', blanco: '#F3F4F2', grafito: '#36363C', negro: '#131517', acero: '#AEB4BA' };
const std = (color, roughness = 0.6, metalness = 0, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness, metalness, ...extra });
export const luz = (color, k = 1.6) => std('#000000', 0.5, 0, { emissive: new THREE.Color(color), emissiveIntensity: k });
export const MAT = {
  blanco: std('#EEF0EE', 0.5), blancoMate: std('#E6E8E6', 0.85), gris: std('#C3C8CB', 0.6), grisOsc: std('#7E858B', 0.6), grafito: std('#36363C', 0.5), negro: std('#17191C', 0.45), goma: std('#1B1D20', 0.92), brillo: std('#0B0C0E', 0.12),
  acero: std('#C4CACF', 0.32, 0.9), aceroMate: std('#9AA1A7', 0.5, 0.75), viga: std(COL.viga, 0.42), protector: std(COL.protector, 0.45), carcasa: std('#F6F8F7', 0.3), verde: std('#0B6E57', 0.55), verdeOsc: std(COL.verde, 0.55), chaleco: std('#0C7A60', 0.8), gorra: std('#04513F', 0.8), rojo: std('#D3231A', 0.4),
  carton: ['#C6975F', '#B88751', '#D3AA74', '#A97B49', '#CFA268'].map((c) => std(c, 0.88)), cinta: std('#E9D2A4', 0.3), papel: std('#FAFAF7', 0.8),
  tote: ['#E6EAEB', '#4B5158', '#8F989E', '#0B6E57', '#BCC4C8'].map((c) => std(c, 0.45)), madera: std('#D8B98C', 0.6),
  pantalon: std('#2B3040', 0.9), camisa: std('#D5D9E2', 0.9), bota: std('#24262A', 0.8), suela: std('#E9E9E6', 0.8), reflec: std('#F7F9FA', 0.35, 0.1), guante: std('#4A4F57', 0.85),
  caja: ['#F4F4F1', '#9DB8AE', '#3F7F6F', '#E3D3B4', '#565C63', '#F4F4F1'].map((c) => std(c, 0.6)),
  piel: ['#E3B08E', '#8E5B3E', '#F0C7A6'].map((c) => std(c, 0.65)), pelo: ['#3A2618', '#15110F', '#8A5A2B'].map((c) => std(c, 0.8)), vidrio: std('#DDEBF2', 0.08, 0, { emissive: new THREE.Color('#BFD9E6'), emissiveIntensity: 0.55 }), oscuro: std('#22262B', 0.9),
};

export function azar(s) { let a = s | 0; return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

// ---- texturas
export function lienzo(w, h, pinta, { repite = false, color = true } = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); pinta(x, w, h);
  const t = new THREE.CanvasTexture(c); t.anisotropy = 16; if (color) t.colorSpace = THREE.SRGBColorSpace; if (repite) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
const LETRA = "'Segoe UI Semibold', Bahnschrift, 'DIN Alternate', 'Roboto Condensed', sans-serif";
export const rotulo = (s, { w = 256, h = 256, fondo = '#FFFFFF', tinta = '#1B1D20', tam = 190, peso = 700, borde = 0 } = {}) => std('#ffffff', 0.6, 0, { map: lienzo(w, h, (x) => { x.fillStyle = fondo; x.fillRect(0, 0, w, h); if (borde) { x.strokeStyle = tinta; x.lineWidth = borde; x.strokeRect(borde, borde, w - 2 * borde, h - 2 * borde); } x.fillStyle = tinta; x.font = `${peso} ${tam}px ${LETRA}`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(s, w / 2, h / 2 + tam * 0.05); }) });
const rEt = azar(7);
export const ETIQ = Array.from({ length: 4 }, (_, k) => std('#ffffff', 0.7, 0, { map: lienzo(128, 96, (x) => { x.fillStyle = '#FBFBF8'; x.fillRect(0, 0, 128, 96); x.fillStyle = '#16181B'; let p = 10; while (p < 116) { const a = 1 + rEt() * 4; x.fillRect(p, 40, a, 40); p += a + 1.5 + rEt() * 4; } x.fillRect(10, 10, 60, 7); x.fillRect(10, 22, 40, 5); if (k % 2) { x.fillStyle = '#0B6E57'; x.fillRect(92, 8, 26, 22); } }) }));
export const TIRA = std('#ffffff', 0.7, 0, { map: lienzo(512, 24, (x) => { x.fillStyle = '#F4F5F2'; x.fillRect(0, 0, 512, 24); const r = azar(3); for (let i = 0; i < 4; i++) { const o = i * 128 + 14; x.fillStyle = '#141414'; x.font = `700 17px ${LETRA}`; x.fillText(`${String.fromCharCode(65 + i)}${10 + i * 7}`, o, 18); let p = o + 36; while (p < o + 78) { const a = 1 + r() * 2.5; x.fillRect(p, 5, a, 14); p += a + 1 + r() * 2; } } }, { repite: true }) });
export const franjas = (n = 8, w = 512, h = 64) => lienzo(w, h, (x) => { x.fillStyle = '#FFBE0B'; x.fillRect(0, 0, w, h); x.fillStyle = '#17181A'; const p = w / n; for (let i = -1; i <= n; i++) { x.beginPath(); x.moveTo(i * p, h); x.lineTo(i * p + p / 2, h); x.lineTo(i * p + p / 2 + h, 0); x.lineTo(i * p + h, 0); x.fill(); } }, { repite: true });

// ---- formas
const cacheG = new Map();
export function geoCaja(w, h, d, r = 0.01, s = 2) { r = Math.min(r, w / 2.05, h / 2.05, d / 2.05); const k = [w, h, d, r, s].map((v) => v.toFixed(4)).join(); if (!cacheG.has(k)) cacheG.set(k, r > 0.0005 ? new RoundedBoxGeometry(w, h, d, s, r) : new THREE.BoxGeometry(w, h, d)); return cacheG.get(k); }
export const malla = (g, m) => { const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = true; return o; };
export const caja = (w, h, d, x, y, z, m, r = 0.01) => { const o = malla(geoCaja(w, h, d, r), m); o.position.set(x, y, z); return o; };
const guardada = (k, f) => { if (!cacheG.has(k)) cacheG.set(k, f()); return cacheG.get(k); };
export const geoCil = (r1, r2, h, seg) => guardada(['c', r1, r2, h, seg].map((v) => (v.toFixed ? v.toFixed(4) : v)).join(), () => new THREE.CylinderGeometry(r1, r2, h, seg));
export const plano = (w, h) => guardada(['p', w.toFixed(3), h.toFixed(3)].join(), () => new THREE.PlaneGeometry(w, h));
export const cil = (r1, r2, h, x, y, z, m, eje = 'y', seg = 24) => { const o = malla(geoCil(r1, r2, h, seg), m); o.position.set(x, y, z); if (eje === 'x') o.rotation.z = Math.PI / 2; if (eje === 'z') o.rotation.x = Math.PI / 2; return o; };
export const bola = (rx, ry, rz, x, y, z, m, seg = 24) => { const o = malla(guardada('b' + seg, () => new THREE.SphereGeometry(1, seg, seg)), m); o.scale.set(rx, ry, rz); o.position.set(x, y, z); return o; };
// Normales suaves salvo en los cantos vivos
export function suaviza(g, ang = 0.75) {
  g = g.index ? g.toNonIndexed() : g; const p = g.attributes.position.array, n = p.length / 9, F = new Float32Array(n * 3), U = new Float32Array(n * 3), m = new Map(), k = (i) => `${Math.round(p[i] * 2e4)},${Math.round(p[i + 1] * 2e4)},${Math.round(p[i + 2] * 2e4)}`, c = Math.cos(ang);
  for (let i = 0; i < n; i++) { const o = i * 9, ax = p[o + 3] - p[o], ay = p[o + 4] - p[o + 1], az = p[o + 5] - p[o + 2], bx = p[o + 6] - p[o], by = p[o + 7] - p[o + 1], bz = p[o + 8] - p[o + 2], x = ay * bz - az * by, y = az * bx - ax * bz, z = ax * by - ay * bx, l = Math.hypot(x, y, z) || 1; F.set([x, y, z], i * 3); U.set([x / l, y / l, z / l], i * 3); for (let v = 0; v < 3; v++) { const q = k(o + v * 3); if (!m.has(q)) m.set(q, []); m.get(q).push(i); } }
  const N = new Float32Array(p.length); for (let i = 0; i < n; i++) for (let v = 0; v < 3; v++) { let x = 0, y = 0, z = 0; for (const j of m.get(k(i * 9 + v * 3))) if (U[i * 3] * U[j * 3] + U[i * 3 + 1] * U[j * 3 + 1] + U[i * 3 + 2] * U[j * 3 + 2] > c) { x += F[j * 3]; y += F[j * 3 + 1]; z += F[j * 3 + 2]; } const l = Math.hypot(x, y, z) || 1; N.set([x / l, y / l, z / l], i * 9 + v * 3); }
  g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); return g;
}
// Losa de planta rectangular con esquinas redondas: base en y, alto h, ancho en x, largo en z
export function losa(w, l, r, h, bisel, m, y = 0, x = 0, z = 0) {
  const b = Math.min(bisel, h / 2.02), a = w / 2 - b, c = l / 2 - b, q = Math.max(0.001, Math.min(r - b, a, c)), s = new THREE.Shape();
  s.moveTo(-a + q, -c); s.lineTo(a - q, -c); s.quadraticCurveTo(a, -c, a, -c + q); s.lineTo(a, c - q); s.quadraticCurveTo(a, c, a - q, c); s.lineTo(-a + q, c); s.quadraticCurveTo(-a, c, -a, c - q); s.lineTo(-a, -c + q); s.quadraticCurveTo(-a, -c, -a + q, -c);
  const g = new THREE.ExtrudeGeometry(s, { depth: h - 2 * b, bevelEnabled: b > 0, bevelThickness: b, bevelSize: b, bevelSegments: 5, curveSegments: 12 }); g.rotateX(-Math.PI / 2); g.translate(0, b, 0);
  const o = malla(suaviza(g), m); o.position.set(x, y, z); return o;
}
// Tubo redondo entre dos puntos, con cambio de grosor
export function tubo(a, b, r1, r2, m, tapas = true, seg = 18) {
  const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), g = new THREE.Group(), v = B.clone().sub(A), l = v.length();
  const c = malla(geoCil(r2, r1, l, seg), m); c.position.copy(A).addScaledVector(v, 0.5); c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), v.clone().normalize()); g.add(c);
  if (tapas) { g.add(bola(r1, r1, r1, ...a, m, seg)); g.add(bola(r2, r2, r2, ...b, m, seg)); } return g;
}
export const grupo = (...h) => { const g = new THREE.Group(); h.flat(9).forEach((o) => o && g.add(o)); return g; };
export const en = (o, x = 0, y = 0, z = 0, ry = 0, rx = 0, rz = 0) => { o.position.x += x; o.position.y += y; o.position.z += z; o.rotation.set(o.rotation.x + rx, o.rotation.y + ry, o.rotation.z + rz); return o; };
// Junta en instancias todo lo que comparte forma y material (para las estanterías)
export function compacta(raiz) {
  raiz.updateMatrixWorld(true); const lotes = new Map(), fuera = new THREE.Group();
  raiz.traverse((o) => { if (!o.isMesh) return; const k = o.geometry.uuid + o.material.uuid + (o.castShadow ? 1 : 0); if (!lotes.has(k)) lotes.set(k, { g: o.geometry, m: o.material, s: o.castShadow, l: [] }); lotes.get(k).l.push(o.matrixWorld.clone()); });
  for (const { g, m, s, l } of lotes.values()) { const i = new THREE.InstancedMesh(g, m, l.length); l.forEach((q, n) => i.setMatrixAt(n, q)); i.castShadow = s; i.receiveShadow = true; i.frustumCulled = false; fuera.add(i); }
  return fuera;
}
