// Barrido por turnos completos: cada hilo se queda con una semilla y recorre todos los robots (así no repite plano ni rutas)
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { fileURLToPath } from 'node:url';
import { writeFileSync } from 'node:fs';
import { escenario, Almacen, TICS_S } from './motor.js';
const HORA = 3600 * TICS_S;
if (!isMainThread) {
  const { op, Ns, horas, arranque } = workerData;
  parentPort.on('message', (s) => {
    if (s < 0) process.exit(0);
    const es = escenario({ ...op, semilla: s });
    const r = Ns.map((N) => { const a = new Almacen(es, { robots: N }).avanza(Math.round(HORA * arranque)).corta().avanza(Math.round(HORA * horas)); const m = a.medidas(); m.calor = Array.from(a.calor, (v, i) => v - a.corte.calor[i]); return m; });
    parentPort.postMessage({ s, r });
  });
}
export function lote({ op = {}, Ns, semillas, horas = 8, arranque = 1 / 3, hilos = +(process.env.HILOS || 24) }) {
  return new Promise((ok, mal) => {
    const res = new Map(); let k = 0;
    for (let h = 0; h < Math.min(hilos, semillas.length); h++) {
      const w = new Worker(fileURLToPath(import.meta.url), { workerData: { op, Ns, horas, arranque } });
      const da = () => w.postMessage(k < semillas.length ? semillas[k++] : -1);
      w.on('message', (m) => { res.set(m.s, m.r); if (res.size === semillas.length) ok(semillas.map((s) => res.get(s))); da(); });
      w.on('error', mal); da();
    }
  });
}
if (isMainThread && process.argv[1].endsWith('lote.mjs')) {
  const P = +(process.argv[2] || 6), S = +(process.argv[3] || 48), horas = +(process.argv[4] || 8), max = +(process.argv[5] || 90), t0 = Date.now();
  const Ns = Array.from({ length: max + 1 }, (_, i) => i), semillas = Array.from({ length: S }, (_, i) => 7000 + i);
  const R = await lote({ op: { personas: P }, Ns, semillas, horas });
  const media = (f) => R.reduce((a, r) => a + f(r), 0) / R.length;
  const filas = Ns.map((N) => { const f = (g) => media((r) => g(r[N])); const ph = R.map((r) => r[N].porHora).sort((a, b) => a - b); const q = (p) => ph[Math.min(S - 1, Math.floor(p * S))];
    return { N, K: R[0][N].conRobots, x: f((m) => m.porHora), p10: q(0.1), p50: q(0.5), p90: q(0.9), min: ph[0], max: ph[S - 1], t: f((m) => m.minPedido), mp: f((m) => m.metrosPersonaHora), mo: f((m) => m.metrosPedido), mr: f((m) => m.metrosRobotHora), mover: f((m) => m.robot.moverse), esperar: f((m) => m.robot.esperar), cargar: f((m) => m.robot.cargar), puesto: f((m) => m.robot.puesto), atasco: f((m) => m.robot.atasco), cola: f((m) => m.robot.cola), nudos: f((m) => m.nudos), andar: f((m) => m.persona.andar), coger: f((m) => m.persona.coger), porTurno: R.map((r) => Math.round(r[N].porHora * 10) / 10) }; });
  writeFileSync(new URL(`./datos/curva_p${P}.json`, import.meta.url), JSON.stringify(filas));
  const cal = {}; for (const N of [10, 20, 32, 40, 60, 80]) if (N <= max) { const c = new Array(R[0][N].calor.length).fill(0); R.forEach((r) => r[N].calor.forEach((v, i) => (c[i] += v))); cal[N] = c.map((v) => v / R.length / TICS_S / horas); }
  writeFileSync(new URL(`./datos/calor_p${P}.json`, import.meta.url), JSON.stringify(cal));
  console.log(P, 'personas,', S, 'turnos de', horas, 'h:', ((Date.now() - t0) / 1000).toFixed(1) + ' s');
}
