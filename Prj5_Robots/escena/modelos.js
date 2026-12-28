// Los modelos: robot, persona, carro, jaula, puesto y estanterías. Medidas en metros; miran hacia +Z.
import { THREE, MAT, COL, luz, caja, cil, bola, losa, tubo, grupo, en, malla, geoCaja, plano, ETIQ, TIRA, rotulo, franjas, azar, lienzo } from './kit.js';
const PI = Math.PI;
const std = (color, roughness = 0.6, metalness = 0, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness, metalness, ...extra });
export const ESTADOS = [{ n: 'trabaja', c: '#12C48E', k: 1.7 }, { n: 'espera', c: '#FFA400', k: 2.1 }, { n: 'atascado', c: '#FF2A1C', k: 2.4 }];

// Cartón con cinta y etiqueta
const q2 = (v) => Math.max(0.04, Math.round(v / 0.02) * 0.02);
export function bulto(w, h, d, r, tono) {
  w = q2(w); h = q2(h); d = q2(d); const color = tono === undefined && r() < 0.34, m = color ? MAT.caja[Math.floor(r() * 6)] : MAT.carton[tono ?? Math.floor(r() * 5)], g = grupo(caja(w, h, d, 0, h / 2, 0, m, 0.007));
  if (color) { g.add(caja(w * 1.001, h * 0.26, d * 1.002, 0, h * 0.3, 0, m === MAT.caja[0] ? MAT.caja[2] : MAT.caja[0], 0)); if (r() < 0.6) g.add(caja(w * 0.5, 0.002, d * 0.34, 0, h, 0, m === MAT.caja[0] ? MAT.caja[2] : MAT.caja[0], 0)); return g; }
  const a = w > 0.22 ? 0.045 : 0.03; g.add(caja(a, 0.002, d * 1.001, 0, h, 0, MAT.cinta, 0)); g.add(caja(a, q2(h * 0.3), 0.002, 0, h - q2(h * 0.3) / 2, d / 2, MAT.cinta, 0));
  if (r() < 0.75) { const k = w > 0.28 && h > 0.2 ? 0.12 : 0.08; const e = malla(plano(k, k * 0.75), ETIQ[Math.floor(r() * 4)]); e.position.set(w * 0.24, h * 0.36, d / 2 + 0.0015); g.add(e); const t = malla(plano(k, k * 0.75), ETIQ[Math.floor(r() * 4)]); t.rotation.x = -PI / 2; t.position.set(-w * 0.24, h + 0.0015, d * 0.16); g.add(t); }
  return g;
}
// Cubeta de plástico con borde, asas y contenido
export function cubeta(w, h, d, m, llena, r) {
  const e = 0.016, g = grupo(caja(w - 0.03, 0.014, d - 0.03, 0, 0.012, 0, m, 0.004));
  for (const [x, z, a, b] of [[0, d / 2 - e / 2, w, e], [0, -d / 2 + e / 2, w, e], [w / 2 - e / 2, 0, e, d], [-w / 2 + e / 2, 0, e, d]]) g.add(caja(a, h, b, x, h / 2, z, m, 0.005));
  for (const [x, z, a, b] of [[0, d / 2, w + 0.024, 0.026], [0, -d / 2, w + 0.024, 0.026], [w / 2, 0, 0.026, d + 0.024], [-w / 2, 0, 0.026, d + 0.024]]) g.add(caja(a, 0.024, b, x, h - 0.012, z, m, 0.006));
  for (const s of [-1, 1]) { g.add(caja(w * 0.34, 0.03, 0.008, 0, h * 0.72, s * (d / 2 + 0.002), MAT.negro, 0.003)); for (const x of [-0.36, 0.36]) g.add(caja(0.014, h * 0.8, 0.012, x * w, h * 0.42, s * (d / 2 + 0.004), m, 0.003)); }
  if (llena) { const nx = 3, nz = 2, a = (w - 0.05) / nx, b = (d - 0.05) / nz; for (let i = 0; i < nx; i++) for (let k = 0; k < nz; k++) { if (r() > llena) continue; const q = h * (0.7 + r() * 0.45); const o = bulto(a * 0.92, q, b * 0.9, r); en(o, (i - 1) * a, 0.02, (k - 0.5) * b, (r() - 0.5) * 0.12); g.add(o); } }
  return g;
}
export function rueda(r, a, giro = true) { const g = grupo(cil(r, r, a, 0, r, 0, MAT.goma, 'x', 20), cil(r * 0.55, r * 0.55, a * 1.06, 0, r, 0, MAT.aceroMate, 'x', 16)); if (giro) { g.add(caja(a * 1.7, 0.012, r * 1.4, 0, r * 2.15, 0, MAT.aceroMate, 0.004), caja(0.008, r * 1.5, r * 0.9, a * 0.75, r * 1.4, 0, MAT.aceroMate, 0.002), caja(0.008, r * 1.5, r * 0.9, -a * 0.75, r * 1.4, 0, MAT.aceroMate, 0.002)); } return g; }

const pantalla = (c) => std('#000000', 0.25, 0, { emissive: new THREE.Color('#ffffff'), emissiveIntensity: 1.0, emissiveMap: lienzo(260, 190, (x) => { x.fillStyle = '#F6F8F9'; x.fillRect(0, 0, 260, 190); x.fillStyle = c === '#FFFFFF' ? '#1B1D20' : c; x.fillRect(0, 0, 260, 58); x.fillStyle = '#C9CFD4'; x.fillRect(20, 80, 120, 16); x.fillRect(20, 108, 90, 16); x.fillStyle = '#0B6E57'; x.fillRect(168, 80, 72, 72); x.fillStyle = '#141414'; x.fillRect(20, 140, 120, 22); }) });

// Robot de apoyo a la preparación: base rodante, mástil con dos cubetas, tableta y baliza
export function robot({ carga = 0, estado = 0, semilla = 1 } = {}) {
  const r = azar(semilla), A = 0.6, L = 0.8, e = ESTADOS[estado], led = luz(e.c, e.k), g = new THREE.Group();
  for (const s of [-1, 1]) { g.add(cil(0.085, 0.085, 0.05, s * 0.245, 0.085, 0, MAT.goma, 'x')); g.add(cil(0.05, 0.05, 0.054, s * 0.247, 0.085, 0, MAT.aceroMate, 'x')); for (const z of [-0.29, 0.29]) g.add(cil(0.04, 0.04, 0.03, s * 0.2, 0.04, z, MAT.goma, 'x')); }
  g.add(losa(A, L, 0.17, 0.085, 0.02, MAT.goma, 0.045));
  g.add(losa(A - 0.03, L - 0.03, 0.16, 0.034, 0.003, led, 0.13));
  g.add(losa(A - 0.004, L - 0.004, 0.17, 0.135, 0.045, MAT.carcasa, 0.164));
  g.add(losa(A - 0.13, L - 0.15, 0.1, 0.014, 0.004, MAT.grafito, 0.297));
  // frente: escáner, faros, parachoques
  g.add(caja(0.34, 0.05, 0.03, 0, 0.226, L / 2 - 0.012, MAT.brillo, 0.012)); for (const s of [-1, 1]) g.add(caja(0.07, 0.022, 0.02, s * 0.215, 0.238, L / 2 - 0.022, luz('#FFFFFF', 1.7), 0.008));
  g.add(caja(0.34, 0.05, 0.03, 0, 0.226, -L / 2 + 0.012, MAT.brillo, 0.012)); g.add(cil(0.052, 0.056, 0.05, 0, 0.334, L / 2 - 0.13, MAT.negro)); g.add(cil(0.05, 0.05, 0.016, 0, 0.342, L / 2 - 0.13, MAT.brillo)); g.add(cil(0.044, 0.05, 0.012, 0, 0.365, L / 2 - 0.13, MAT.blanco));
  for (const s of [-1, 1]) { for (let i = 0; i < 5; i++) g.add(caja(0.006, 0.05, 0.012, s * (A / 2 - 0.003), 0.226, -0.2 + i * 0.024, MAT.negro, 0.002)); g.add(caja(0.006, 0.028, 0.16, s * (A / 2 - 0.002), 0.226, 0.1, MAT.negro, 0.002)); }
  // mástil
  const zm = -L / 2 + 0.13, H = 1.17; for (const s of [-1, 1]) { g.add(caja(0.04, H - 0.3, 0.06, s * 0.235, 0.3 + (H - 0.3) / 2, zm, MAT.grafito, 0.01)); g.add(caja(0.012, H - 0.36, 0.012, s * 0.235, 0.32 + (H - 0.3) / 2, zm + 0.034, led, 0.003)); }
  g.add(caja(0.47, 0.05, 0.05, 0, H - 0.02, zm, MAT.grafito, 0.012)); g.add(caja(0.43, 0.15, 0.012, 0, 1.03, zm - 0.006, MAT.blanco, 0.008)); g.add(caja(0.43, 0.03, 0.03, 0, 0.62, zm, MAT.grafito, 0.008));
  // bandejas y cubetas
  [[0.33, MAT.tote[0]], [0.7, MAT.tote[0]]].forEach(([y, m], i) => {
    g.add(losa(0.5, 0.5, 0.03, 0.022, 0.006, MAT.aceroMate, y, 0, 0.005)); for (const s of [-1, 1]) { g.add(caja(0.014, 0.05, 0.5, s * 0.25, y + 0.03, 0.005, MAT.grafito, 0.004)); g.add(caja(0.016, 0.09, 0.2, s * 0.235, y - 0.035, zm + 0.12, MAT.grafito, 0.004)); }
    g.add(en(cubeta(0.42, 0.24, 0.4, m, carga > i ? 1 : 0, r), 0, y + 0.024, 0.01));
  });
  // tableta, seta de parada y baliza
  const t = grupo(losa(0.3, 0.215, 0.022, 0.02, 0.005, MAT.negro, 0), en(malla(new THREE.PlaneGeometry(0.268, 0.18).rotateX(-PI / 2), pantalla(e.c)), 0, 0.0212, 0)); en(t, 0, H + 0.045, zm + 0.035, 0, 0.72); g.add(t); g.add(caja(0.05, 0.08, 0.03, 0, H + 0.02, zm, MAT.grafito, 0.008));
  g.add(cil(0.026, 0.028, 0.02, 0.17, H + 0.015, zm, MAT.protector)); g.add(cil(0.024, 0.022, 0.024, 0.17, H + 0.036, zm, MAT.rojo));
  g.add(cil(0.016, 0.016, 0.1, -0.18, H + 0.05, zm, MAT.grafito)); g.add(cil(0.036, 0.036, 0.07, -0.18, H + 0.13, zm, led)); g.add(cil(0.03, 0.038, 0.014, -0.18, H + 0.172, zm, MAT.negro));
  return g;
}
// Mancha de luz en el suelo alrededor del robot, del color del estado (k = escala; d = dirección 0:+x 1:−x 2:+z 3:−z)
export const haloRobot = (estado, d, k = 1) => { if (!estado) return null; const c = estado === 1 ? [0.98, 0.65, 0.05] : [0.92, 0.16, 0.12], a = 0.62 * k, l = 0.82 * k, q = 0.17 * k; return { c, f: (X, Z) => { const [x, z] = d < 2 ? [Z, X] : [X, Z], dx = Math.abs(x) - a / 2 + q, dz = Math.abs(z) - l / 2 + q, s = Math.hypot(Math.max(dx, 0), Math.max(dz, 0)) + Math.min(Math.max(dx, dz), 0) - q; return s <= 0 ? 0.7 : 0.8 * Math.exp(-((s / 0.17) ** 2)); } }; };

// Carro de preparación
export function carro({ carga = 0, semilla = 5 } = {}) {
  const r = azar(semilla), g = new THREE.Group(), a = 0.27, l = 0.42, m = MAT.acero;
  for (const x of [-a, a]) for (const z of [-l, l]) { g.add(en(rueda(0.06, 0.03), x, 0, z)); g.add(tubo([x, 0.13, z], [x, 0.98, z], 0.014, 0.014, m, true, 12)); }
  [0.17, 0.62].forEach((y, i) => {
    for (const x of [-a, a]) g.add(tubo([x, y, -l], [x, y, l], 0.014, 0.014, m, true, 12)); for (const z of [-l, l]) g.add(tubo([-a, y, z], [a, y, z], 0.014, 0.014, m, true, 12));
    g.add(caja(2 * a, 0.012, 2 * l, 0, y + 0.004, 0, MAT.gris, 0.003)); for (const z of [-0.205, 0.205]) g.add(en(cubeta(0.48, 0.24, 0.36, i ? MAT.tote[0] : MAT.tote[1], carga > i ? 0.95 : 0, r), 0, y + 0.012, z));
  });
  for (const z of [-l, l]) g.add(tubo([-a, 0.98, z], [a, 0.98, z], 0.014, 0.014, m, true, 12));
  for (const x of [-a, a]) { g.add(tubo([x, 0.98, -l], [x, 0.98, l], 0.012, 0.012, m, true, 12)); g.add(tubo([x, 0.98, -l], [x, 1.04, -l - 0.13], 0.014, 0.014, m, true, 12)); }
  g.add(tubo([-a - 0.02, 1.04, -l - 0.13], [a + 0.02, 1.04, -l - 0.13], 0.02, 0.02, MAT.verde, true, 14));
  const t = grupo(losa(0.2, 0.14, 0.015, 0.014, 0.004, MAT.negro), en(malla(new THREE.PlaneGeometry(0.175, 0.115).rotateX(-PI / 2), pantalla('#FFFFFF')), 0, 0.015, 0)); g.add(en(t, 0, 1.03, -l - 0.02, PI, 0.6)); return g;
}

// Persona. pose: 'anda' | 'empuja' | 'coge' | 'espera'; f = fase de 0 a 1
export function persona({ pose = 'anda', f = 0, v = 0 } = {}) {
  const g = new THREE.Group(), cu = new THREE.Group(), piel = MAT.piel[v % 3], pelo = MAT.pelo[v % 3], rad = PI / 180, mueve = pose === 'anda' || pose === 'empuja';
  const pierna = (p) => { if (!mueve) return { h: p ? -3 * rad : 4 * rad, k: 5 * rad, t: 0 }; const h = 20 * Math.cos(2 * PI * p) + 3, k = 6 + 52 * Math.exp(-(((p - 0.73) / 0.12) ** 2)) + 10 * Math.exp(-(((p - 0.13) / 0.08) ** 2)), t = 26 * Math.exp(-(((p - 0.56) / 0.09) ** 2)) - 14 * Math.exp(-(((((p + 0.5) % 1) - 0.5) / 0.08) ** 2)); return { h: h * rad, k: k * rad, t: t * rad }; };
  const cadera = 0.94, lt = 0.43, ls = 0.42; let bajo = 9; const pies = [];
  [-1, 1].forEach((s, i) => {
    const q = pierna((f + i * 0.5) % 1), x = s * 0.092, A = [x, cadera, 0], B = [x * 1.02, cadera - lt * Math.cos(q.h), lt * Math.sin(q.h)], a2 = q.h - q.k, C = [x * 1.02, B[1] - ls * Math.cos(a2), B[2] + ls * Math.sin(a2)];
    cu.add(tubo(A, B, 0.088, 0.062, MAT.pantalon)); cu.add(tubo(B, C, 0.062, 0.046, MAT.pantalon));
    const p = grupo(losa(0.1, 0.27, 0.048, 0.03, 0.008, MAT.suela, -0.085, 0, 0.055), losa(0.096, 0.25, 0.046, 0.06, 0.026, MAT.bota, -0.058, 0, 0.05), bola(0.05, 0.062, 0.06, 0, -0.012, -0.012, MAT.bota)); p.rotation.x = mueve ? a2 * -0.0 + q.t + (q.k > 0.5 ? (q.k - 0.5) * 0.7 : 0) : 0; p.position.set(...C); p.rotation.y = s * 0.09; cu.add(p); pies.push(p);
    bajo = Math.min(bajo, C[1] - 0.085 - Math.max(0, Math.sin(p.rotation.x)) * 0.16);
  });
  // tronco: perfil torneado y aplastado
  const torno = (ps, m, ez = 0.66) => { const o = malla(new THREE.LatheGeometry(ps.map(([y, r]) => new THREE.Vector2(r, y)), 36), m); o.scale.z = ez; return o; }, tr = new THREE.Group();
  tr.add(torno([[-0.105, 0.02], [-0.1, 0.09], [-0.06, 0.148], [0.0, 0.163], [0.06, 0.158], [0.08, 0.15]], MAT.pantalon, 0.72)); tr.add(torno([[0.028, 0.162], [0.03, 0.1665], [0.058, 0.1655], [0.06, 0.16]], MAT.negro, 0.72)); tr.add(caja(0.075, 0.1, 0.045, 0.165, 0.0, -0.02, MAT.negro, 0.012)); tr.add(torno([[0.02, 0.15], [0.16, 0.146], [0.3, 0.168], [0.42, 0.178], [0.485, 0.15], [0.52, 0.08], [0.55, 0.055]], MAT.camisa));
  tr.add(torno([[0.052, 0.16], [0.054, 0.172], [0.09, 0.168], [0.17, 0.162], [0.3, 0.184], [0.41, 0.192], [0.47, 0.172], [0.505, 0.115], [0.508, 0.105]], MAT.chaleco, 0.69));
  for (const [y, q] of [[0.118, 0.167], [0.238, 0.178]]) tr.add(torno([[y - 0.024, q], [y - 0.022, q + 0.003], [y + 0.022, q + 0.0035], [y + 0.024, q]], MAT.reflec, 0.69));
  for (const s of [-1, 1]) for (const z of [-1, 1]) { const b = caja(0.034, 0.17, 0.01, s * 0.088, 0.33, z * 0.1145, MAT.reflec, 0.003); b.rotation.set(z * 0.03, z * s * 0.42, 0); tr.add(b); }
  // cabeza
  const cb = new THREE.Group(); cb.add(tubo([0, -0.1, -0.008], [0, 0.02, 0], 0.05, 0.047, piel)); cb.add(bola(0.078, 0.1, 0.092, 0, 0.1, 0.008, piel, 32)); cb.add(bola(0.058, 0.055, 0.062, 0, 0.045, 0.026, piel)); cb.add(bola(0.013, 0.018, 0.016, 0, 0.088, 0.1, piel, 12)); for (const s of [-1, 1]) cb.add(bola(0.012, 0.024, 0.017, s * 0.079, 0.095, 0.0, piel, 12));
  if (v === 1) { cb.add(bola(0.084, 0.09, 0.094, 0, 0.125, -0.012, pelo, 32)); cb.add(bola(0.042, 0.05, 0.042, 0, 0.13, -0.118, pelo)); }
  else { cb.add(bola(0.081, 0.07, 0.085, 0, 0.105, -0.018, pelo, 32)); const ca = malla(new THREE.SphereGeometry(1, 32, 16, 0, 2 * PI, 0, PI / 2), MAT.gorra); ca.scale.set(0.087, 0.088, 0.1); ca.position.set(0, 0.128, 0.0); cb.add(ca); const vi = malla(new THREE.CylinderGeometry(0.075, 0.08, 0.012, 28, 1, false, -PI / 2, PI), MAT.gorra); vi.scale.z = 1.05; vi.position.set(0, 0.134, 0.062); vi.rotation.x = 0.1; cb.add(vi); }
  cb.position.set(0, 0.585, 0.012); tr.add(cb);
  // brazos: hombro → codo → mano por ángulos (0 = colgando, 90 = al frente)
  const brazo = (s, h, c, abre = 6) => { const A = [s * 0.186, 0.435, 0], a = h * rad, b = (h + c) * rad, o = Math.sin(abre * rad), lu = 0.285, lf = 0.25, B = [A[0] + s * lu * o, A[1] - lu * Math.cos(a), A[2] + lu * Math.sin(a)], C = [B[0] - s * 0.02, B[1] - lf * Math.cos(b), B[2] + lf * Math.sin(b)]; tr.add(bola(0.0563, 0.0563, 0.0563, ...A, MAT.camisa)); tr.add(bola(0.0432, 0.0432, 0.0432, ...B, MAT.camisa)); tr.add(tubo(A, B, 0.056, 0.043, MAT.camisa)); tr.add(tubo(B, C, 0.042, 0.032, MAT.camisa)); const m = C.map((q, i) => q + (C[i] - B[i]) * 0.16); tr.add(tubo(C, m, 0.034, 0.03, MAT.guante)); return m; };
  let incl = 0;
  if (pose === 'anda') { const k = Math.cos(2 * PI * f); brazo(-1, -24 * k + 4, 24); brazo(1, 24 * k + 4, 24); incl = 0.05; }
  if (pose === 'empuja') { brazo(-1, 34, 38, 3); brazo(1, 34, 38, 3); incl = 0.12; }
  if (pose === 'espera') { brazo(-1, 3, 12); brazo(1, 32, 78, 2); cb.rotation.x = 0.28; cb.rotation.y = 0.2; }
  if (pose === 'coge') { const k = 62 + 12 * Math.sin(2 * PI * f); const m = brazo(-1, k, 14, -4); brazo(1, k, 14, -4); incl = 0.14; tr.add(en(bulto(0.27, 0.19, 0.2, azar(3), 0), 0, m[1] - 0.09, m[2] + 0.08)); cb.rotation.x = 0.14; }
  tr.position.y = cadera; tr.rotation.x = incl; cu.add(tr); cu.position.y = -bajo; g.add(cu); return g;
}

// Jaula de expedición con 0 a 8 pedidos
export function jaula({ n = 0, semilla = 11 } = {}) {
  const g = new THREE.Group(), r = azar(semilla), a = 0.39, l = 0.36, m = MAT.acero, H = 1.5;
  for (const x of [-a + 0.05, a - 0.05]) for (const z of [-l + 0.05, l - 0.05]) g.add(en(rueda(0.06, 0.032), x, 0, z));
  g.add(losa(2 * a, 2 * l, 0.03, 0.035, 0.008, MAT.grafito, 0.145));
  const T = (p, q, e = 0.013) => g.add(tubo(p, q, e, e, m, true, 10));
  for (const x of [-a, a]) for (const z of [-l, l]) T([x, 0.16, z], [x, H, z], 0.016);
  for (const x of [-a, a]) { T([x, H, -l], [x, H, l], 0.016); for (const y of [0.45, 0.8, 1.15]) T([x, y, -l], [x, y, l], 0.007); for (const z of [-0.18, 0, 0.18]) T([x, 0.18, z], [x, H, z], 0.007); }
  T([-a, H, -l], [a, H, -l], 0.016); for (const y of [0.45, 0.8, 1.15]) T([-a, y, -l], [a, y, -l], 0.007); for (const x of [-0.26, -0.13, 0, 0.13, 0.26]) T([x, 0.18, -l], [x, H, -l], 0.007);
  for (let i = 0; i < n; i++) { const c = i % 4, y = (i / 4) | 0, o = bulto(0.355, 0.31, 0.325, r); en(o, (c % 2 ? 1 : -1) * 0.187, 0.182 + y * 0.312, (c < 2 ? -1 : 1) * 0.17, (r() - 0.5) * 0.05); g.add(o); }
  if (n) g.add(caja(2 * a, 0.028, 0.006, 0, 0.66, l + 0.004, MAT.verde, 0.001)); return g;
}

// Puesto de empaquetado
export function puesto(num = 1) {
  const g = new THREE.Group(), r = azar(40 + num), w = 3.3, d = 0.78, y = 0.84;
  for (const x of [-w / 2 + 0.07, 0, w / 2 - 0.07]) for (const z of [-d / 2 + 0.06, d / 2 - 0.06]) g.add(caja(0.05, y, 0.05, x, y / 2, z, MAT.grafito, 0.006)); g.add(caja(w - 0.1, 0.03, d - 0.1, 0, 0.24, 0, MAT.gris, 0.006)); g.add(caja(w, 0.045, d, 0, y, 0, MAT.madera, 0.01)); g.add(caja(w, 0.05, 0.02, 0, y - 0.045, d / 2 - 0.01, MAT.verdeOsc, 0.004));
  // pantalla, impresora, cinta, báscula con caja abierta
  const p = grupo(caja(0.5, 0.31, 0.03, 0, 0.34, 0, MAT.negro, 0.01), en(malla(new THREE.PlaneGeometry(0.46, 0.27), pantalla('#FFFFFF')), 0, 0.34, -0.0165, PI), caja(0.04, 0.2, 0.03, 0, 0.12, 0.02, MAT.grafito, 0.006), losa(0.22, 0.16, 0.03, 0.014, 0.004, MAT.grafito)); g.add(en(p, -0.95, y + 0.022, 0.12, 0.25));
  g.add(en(grupo(losa(0.24, 0.26, 0.03, 0.17, 0.02, MAT.blanco), caja(0.16, 0.012, 0.02, 0, 0.09, -0.13, MAT.negro, 0.003), caja(0.11, 0.002, 0.1, 0, 0.075, -0.17, MAT.papel, 0)), -0.4, y + 0.022, 0.05));
  g.add(en(grupo(losa(0.52, 0.42, 0.03, 0.04, 0.01, MAT.aceroMate), en(bulto(0.38, 0.27, 0.3, r, 2), 0, 0.04, 0, 0.08)), 0.25, y + 0.022, -0.06)); g.add(en(grupo(cil(0.05, 0.05, 0.045, 0, 0.06, 0, MAT.cinta, 'x'), caja(0.07, 0.03, 0.17, 0, 0.015, 0, MAT.rojo, 0.006)), 0.68, y + 0.022, -0.16, 0.4));
  g.add(en(bulto(0.34, 0.22, 0.28, r), 1.12, y + 0.022, -0.05, -0.1)); g.add(en(bulto(0.26, 0.16, 0.22, r), 1.1, y + 0.245, -0.04, 0.2));
  for (let i = 0; i < 5; i++) g.add(caja(0.8, 0.02, 0.5, -0.9 + (r() - 0.5) * 0.04, 0.27 + i * 0.022, 0, MAT.carton[i % 5], 0.003)); g.add(en(bulto(0.5, 0.34, 0.42, r), 0.6, 0.256, 0)); g.add(en(bulto(0.42, 0.28, 0.4, r), 1.2, 0.256, 0));
  g.add(caja(0.56, 0.56, 0.03, -w / 2 + 0.42, 0.52, d / 2 - 0.01, MAT.blanco, 0.02)); const c = malla(plano(0.52, 0.52), rotulo(String(num), { tam: 225 })); c.position.set(-w / 2 + 0.42, 0.52, d / 2 + 0.0065); g.add(c); return g;
}

// Un tramo de estantería: n huecos de 1 m a lo largo de Z. Mira hacia +X.
const NIV = [0.13, 0.58];
export function estanteria(n, semilla, { cara = 1, fondo = 0.88 } = {}) {
  const g = new THREE.Group(), r = azar(semilla), H = 1.04;
  for (let z = 0; z <= n; z += 2) { for (const x of [0.03, fondo - 0.03]) { g.add(caja(0.055, H, 0.055, x, H / 2, z === 0 ? 0.03 : z === n ? n - 0.03 : z, MAT.grafito, 0.005)); g.add(caja(0.1, 0.012, 0.1, x, 0.006, z === 0 ? 0.03 : z === n ? n - 0.03 : z, MAT.aceroMate, 0.002)); } for (const y of [0.34, 0.8]) g.add(caja(fondo - 0.06, 0.025, 0.02, fondo / 2, y, z === 0 ? 0.03 : z === n ? n - 0.03 : z, MAT.grafito, 0.003)); }
  NIV.forEach((y, i) => {
    g.add(caja(fondo - 0.02, 0.022, n - 0.02, fondo / 2, y, n / 2, MAT.blancoMate, 0.003));
    for (const x of [0.02, fondo - 0.02]) g.add(caja(0.035, 0.085, n - 0.04, x, y - 0.03, n / 2, MAT.viga, 0.005));
    const t = TIRA.clone(); t.map = TIRA.map.clone(); t.map.repeat.set(n / 2, 1); t.map.needsUpdate = true; const e = malla(new THREE.PlaneGeometry(n - 0.1, 0.042), t); e.rotation.y = PI / 2; e.position.set(fondo - 0.02 + 0.019, y - 0.028, n / 2); g.add(e);
    for (let z = 0; z < n; z++) {
      const alto = i === 1 ? 0.37 : 0.36, k = r(), b = y + 0.012, xf = fondo - 0.05;
      const pon = (o, dz, x) => g.add(en(o, x, b, z + dz, PI / 2));
      if (k < 0.3) { const m = MAT.tote[Math.floor(r() * 5)]; for (const dz of [0.27, 0.73]) pon(cubeta(0.42, 0.27, 0.6, r() < 0.7 ? m : MAT.tote[Math.floor(r() * 5)], r() < 0.75 ? 0.9 : 0.4, r), dz, xf - 0.33); }
      else if (k < 0.56) { let q = 0.07; while (q < 0.78) { const w = Math.min(0.2 + r() * 0.14, 0.95 - q), h = 0.16 + r() * (alto - 0.18), d = 0.36 + r() * 0.2; pon(bulto(w, h, d, r), q + w / 2, xf - d / 2 - r() * 0.05); if (h < 0.22 && r() < 0.5) g.add(en(bulto(w * 0.9, 0.13, d * 0.9, r), xf - d / 2 - 0.02, b + h, z + q + w / 2, PI / 2 + 0.06)); q += w + 0.025; } }
      else if (k < 0.76) { const h = 0.24 + r() * (alto - 0.26), t2 = Math.floor(r() * 5); for (const dz of [0.265, 0.735]) pon(bulto(0.44, h, 0.58, r, t2), dz, xf - 0.31); }
      else if (k < 0.92) { const c = MAT.tote[[0, 1, 2, 3][Math.floor(r() * 4)]]; for (const dz of [0.18, 0.5, 0.82]) { const o = cubeta(0.29, 0.19, 0.46, c, 0.85, r); pon(o, dz, xf - 0.26); } if (r() < 0.6) for (const dz of [0.3, 0.7]) g.add(en(bulto(0.3, 0.12, 0.34, r), xf - 0.3, b + 0.2, z + dz, PI / 2)); }
      else { const h = 0.2 + r() * 0.1; pon(bulto(0.5, h, 0.5, r), 0.4, xf - 0.28); }
    }
  });
  if (cara < 0) { const f = new THREE.Group(); g.position.set(fondo, 0, n); g.rotation.y = PI; f.add(g); return f; } return g;
}
// Cabecera con la letra del pasillo y protector amarillo
export function cabecera(texto, ancho) {
  const g = grupo(caja(ancho, 1.12, 0.04, ancho / 2, 0.57, 0.02, MAT.blanco, 0.012), caja(ancho, 0.08, 0.045, ancho / 2, 1.1, 0.02, MAT.grafito, 0.012));
  const s = malla(new THREE.PlaneGeometry(0.62, 0.62), rotulo(texto, { tam: 215 })); s.position.set(ancho / 2, 0.73, 0.0425); g.add(s);
  const z = 0.11; for (const x of [0.06, ancho - 0.06]) { g.add(cil(0.05, 0.05, 0.34, x, 0.17, z, MAT.protector)); g.add(cil(0.052, 0.052, 0.06, x, 0.23, z, MAT.negro)); g.add(cil(0.085, 0.085, 0.012, x, 0.006, z, MAT.grafito)); } g.add(tubo([0.06, 0.31, z], [ancho - 0.06, 0.31, z], 0.045, 0.045, MAT.protector)); return g;
}

// Estantería alta de reserva: vanos de 2,5 m a lo largo de Z, cuatro niveles, vigas naranjas y protectores amarillos. Mira hacia +X. Solo cajas y cubetas.
export function alta(n, semilla, protege = true) {
  const g = new THREE.Group(), r = azar(semilla), V = 2.5, H = 5.6, F = 1.0, Y = [0.18, 1.52, 2.86, 4.2];
  const cajon = (w, h, d, m) => grupo(caja(w * 0.94, h - 0.03, d * 0.94, 0, h / 2, 0, m, 0.012), caja(w, 0.035, d, 0, h - 0.03, 0, m, 0.008), caja(w * 0.36, 0.05, 0.006, 0, h * 0.62, d / 2 + 0.001, MAT.negro, 0.002), caja(w * 1.0, 0.03, d * 1.0, 0, 0.03, 0, m, 0.008));
  for (let i = 0; i <= n; i++) { const z = i * V; for (const x of [0.05, F - 0.05]) { g.add(caja(0.1, H, 0.1, x, H / 2, z, MAT.grafito, 0.01)); g.add(caja(0.17, 0.014, 0.17, x, 0.007, z, MAT.aceroMate, 0.002)); }
    for (let k = 0; k < 7; k++) { g.add(tubo([0.08, 0.3 + k * 0.74, z], [F - 0.08, 0.3 + (k + (k % 2 ? 0 : 0.74)) * 0.74, z], 0.017, 0.017, MAT.grafito, false, 6)); }
    if (protege) { g.add(caja(0.05, 0.62, 0.3, F + 0.1, 0.31, z, MAT.protector, 0.02)); for (const s of [-1, 1]) g.add(caja(0.16, 0.62, 0.05, F + 0.03, 0.31, z + s * 0.13, MAT.protector, 0.02)); } }
  Y.forEach((y) => { for (let i = 0; i < n; i++) { const zc = (i + 0.5) * V, b = y + 0.075;
    for (const x of [0.05, F - 0.05]) g.add(caja(0.055, 0.15, V - 0.1, x, y, zc, MAT.viga, 0.01)); g.add(caja(F - 0.14, 0.02, V - 0.1, F / 2, y + 0.065, zc, MAT.gris, 0.003));
    const k = r(), pon = (o, dz, dy) => g.add(en(o, F / 2, b + dy, i * V + 0.05 + dz, PI / 2 + (r() - 0.5) * 0.015)); let q = 0.08;
    if (k < 0.08) continue;
    if (k < 0.42) { const m = MAT.tote[[1, 2, 3, 4, 2, 1][Math.floor(r() * 6)]], N = 1 + Math.floor(r() * 3); for (let c = 0; c < 3; c++) for (let l = 0; l < Math.max(1, N - (r() < 0.25 ? 1 : 0)); l++) pon(cajon(0.72, 0.33, 0.86, m), 0.44 + c * 0.77, l * 0.335); }
    else while (q < V - 0.55) { const w = Math.min(0.42 + r() * 0.36, V - 0.18 - q), t = Math.floor(r() * 5), N = 1 + Math.floor(r() * 3), h = 0.24 + r() * 0.13, d = 0.62 + r() * 0.24; for (let l = 0; l < N; l++) pon(bulto(w, h, d, r, r() < 0.88 ? t : undefined), q + w / 2, l * (Math.round(h / 0.02) * 0.02 + 0.002)); q += w + 0.05 + r() * 0.08; }
  } }); return g;
}
// Cámara 3D: carcasa blanca, dos ópticas y un piloto verde. Mira hacia +Z y un poco abajo.
export function camara() { const g = grupo(caja(0.34, 0.17, 0.24, 0, 0, 0, MAT.carcasa, 0.05), caja(0.3, 0.12, 0.02, 0, 0, 0.115, MAT.brillo, 0.02), cil(0.02, 0.02, 0.22, 0, 0.1, -0.12, MAT.grafito)); for (const s of [-1, 1]) g.add(cil(0.042, 0.042, 0.03, s * 0.08, 0, 0.13, MAT.negro, 'z')); g.add(caja(0.03, 0.03, 0.012, 0, 0.0, 0.128, luz('#12C48E', 2.2), 0.004)); return g; }
// Cargador de robots: poste bajo con luz verde y placa de contacto. Mira hacia +X.
export function cargador(activo = 0) { return grupo(caja(0.24, 0.86, 0.56, 0.12, 0.43, 0, MAT.carcasa, 0.05), caja(0.02, 0.5, 0.4, 0.236, 0.5, 0, MAT.grafito, 0.01), caja(0.012, 0.035, 0.3, 0.25, 0.66, 0, luz(activo ? '#FFA400' : '#12C48E', 1.9), 0.004), caja(0.16, 0.09, 0.34, 0.3, 0.2, 0, MAT.aceroMate, 0.015), caja(0.95, 0.012, 0.72, 0.75, 0.006, 0, MAT.grisOsc, 0.004)); }
