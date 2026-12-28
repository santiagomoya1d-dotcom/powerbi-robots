// Comprobaciones básicas del motor: mismo ajuste = mismo resultado, nadie comparte casilla, no se pierde ningún robot
import { escenario, Almacen, R } from './motor.js';
const huella = (a) => { let h = 7; const mete = (v) => { h = (Math.imul(h, 31) + v) | 0; }; for (const k of ['rC', 'rE', 'rT', 'pC', 'pE', 'pT', 'calor', 'rTiempo', 'pMetros']) a[k].forEach(mete); mete(a.hechos); mete(a.sigPedido); return h; };
let mal = 0; const t0 = performance.now();
for (const N of [0, 1, 7, 20, 45, 70, 90]) {
  const a = new Almacen(escenario({}), { robots: N }).avanza(18000), b = new Almacen(escenario({}), { robots: N }).avanza(18000);
  const c = new Almacen(escenario({}), { robots: N }); for (let t = 0; t < 180; t++) {
    c.avanza(100);
    const vistos = new Set(); for (let i = 0; i < c.dentro; i++) { if (vistos.has(c.rC[i])) mal++; vistos.add(c.rC[i]); if (c.ocupa[c.rC[i]] !== i) mal++; if (!c.pl.pisable[c.rC[i]]) mal++; }
    const enc = c.carro.reduce((x, y) => x + y, 0); if (enc !== c.M - c.K) mal++;
    const abiertos = c.enPuesto.reduce((x, y) => x + y, 0); let van = 0; for (let i = 0; i < c.dentro; i++) if (c.rPuesto[i] >= 0) van++; if (abiertos !== van) mal++;
  }
  const ok = huella(a) === huella(b) && huella(a) === huella(c); if (!ok) mal++;
  console.log(N, 'robots: huella', huella(a), ok ? 'repetible' : 'DISTINTA', '| hechos', a.hechos, '| dentro', a.dentro);
}
console.log(mal ? mal + ' FALLOS' : 'Sin fallos', (performance.now() - t0).toFixed(0) + ' ms');
