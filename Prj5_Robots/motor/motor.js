// Motor de la simulación: un almacén pequeño donde las personas cogen y los robots llevan.
// Solo números enteros y un azar con semilla: el mismo ajuste da siempre el mismo resultado.
//
// Unidades: 1 casilla = 1 m · 1 tic = 0,2 s (5 tics por segundo).

export const TICS_S = 5;

export const BASE = {
  semilla: 20261223,
  pasillos: 6,        // pasillos de dos carriles (uno de subida y otro de bajada)
  fondo: 12,          // huecos de estantería a lo largo de cada pasillo
  estaciones: 4,      // puestos de empaquetado
  personas: 6,
  robots: 0,
  robotsPorPersona: 3,// hasta que hay 3 robots por persona, el resto del equipo sigue con carro
  tRobot: 4,          // tics por metro: 1,25 m/s
  tPersona: 4,        // tics por metro sin carro: 1,25 m/s
  tCarro: 5,          // tics por metro empujando un carro: 1,0 m/s
  tApretado: 9,       // tics por metro si la persona tiene que esquivar un robot
  tEstacion: 60,      // 12 s para dejar un pedido y empezar el siguiente
  tCogerMin: 35,      // 7 s
  tCogerMax: 65,      // 13 s
  tNudo: 150,         // 30 s para deshacer un nudo (robots que se cierran el paso en círculo)
  sentidoUnico: 0,    // 1 = pasillos de sentido único, con adelantamiento
  noBloquearCruce: 0, // 1 = un robot no entra en un cruce si no puede salir de él
  pesos: [8, 3, 1],   // rotación A, B, C
  reparto: [20, 50],  // 20 % de huecos A, hasta el 50 % B, resto C
  lineas: [18, 27, 25, 18, 12], // % de pedidos con 1, 2, 3, 4 y 5 líneas
};

// Estados
export const R = { FUERA: 0, ANDA: 1, ESPERA: 2, CARGA: 3, PUESTO: 4 };
export const P = { LIBRE: 0, VA: 1, AGUARDA: 2, COGE: 3, C_ANDA: 4, C_COGE: 5, C_PUESTO: 6 };

export function azar(semilla) {
  let a = semilla | 0;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return (t ^ (t >>> 14)) >>> 0;
  };
}

// ---------------------------------------------------------------- plano
export function plano(op) {
  const A = op.pasillos, D = op.fondo, S = op.estaciones;
  const W = A * 4, H = 2 + D + 2 + 2;
  const yTO = 0, yTE = 1, y0 = 2, yFO = 2 + D, yFE = 3 + D, yB = 4 + D;
  const n = W * H;
  const id = (x, y) => y * W + x;
  const pisable = new Uint8Array(n);
  const salidas = Array.from({ length: n }, () => []); // grafo dirigido de los robots
  const une = (x1, y1, x2, y2) => salidas[id(x1, y1)].push(id(x2, y2));
  for (let x = 0; x < W; x++) for (const y of [yTO, yTE, yFO, yFE]) pisable[id(x, y)] = 1;
  for (let a = 0; a < A; a++) for (let y = y0; y < y0 + D; y++) { pisable[id(4 * a + 1, y)] = 1; pisable[id(4 * a + 2, y)] = 1; }
  // Pasillos transversales: el de arriba de cada par va al oeste y el de abajo al este
  for (const [yo, ye] of [[yTO, yTE], [yFO, yFE]]) {
    for (let x = 0; x < W; x++) {
      if (x > 0) une(x, yo, x - 1, yo);
      if (x < W - 1) une(x, ye, x + 1, ye);
    }
    une(0, yo, 0, ye); une(W - 1, ye, W - 1, yo);
  }
  const cruce = new Int16Array(n).fill(-1);
  for (let a = 0; a < A; a++) {
    const b = 4 * a + 1, s = 4 * a + 2; // carril de bajada (hacia los puestos) y de subida
    if (op.sentidoUnico) {
      // Los dos carriles van en el mismo sentido (pasillos pares suben, impares bajan) y se puede cambiar de carril
      const sube = a % 2 === 0;
      for (const x of [b, s]) {
        if (sube) { for (let y = y0; y < y0 + D - 1; y++) une(x, y + 1, x, y); une(x, yFE, x, yFO); une(x, yFO, x, y0 + D - 1); une(x, y0, x, yTE); une(x, yTE, x, yTO); }
        else { for (let y = y0; y < y0 + D - 1; y++) une(x, y, x, y + 1); une(x, yTO, x, yTE); une(x, yTE, x, y0); une(x, y0 + D - 1, x, yFO); une(x, yFO, x, yFE); }
      }
      for (let y = y0; y < y0 + D; y++) { une(b, y, s, y); une(s, y, b, y); }
    } else {
    for (let y = y0; y < y0 + D - 1; y++) { une(b, y, b, y + 1); une(s, y + 1, s, y); }
    une(s, y0, s, yTE); une(s, yTE, s, yTO);         // sale por el fondo
    une(b, yTO, b, yTE); une(b, yTE, b, y0);         // entra por el fondo
    une(b, y0 + D - 1, b, yFO); une(b, yFO, b, yFE); // sale por delante
    une(s, yFE, s, yFO); une(s, yFO, s, y0 + D - 1); // entra por delante
    }
    for (const x of [b, s]) { cruce[id(x, yTO)] = cruce[id(x, yTE)] = 2 * a; cruce[id(x, yFO)] = cruce[id(x, yFE)] = 2 * a + 1; }
  }
  // Puestos: cada uno con su apartadero de cinco casillas fuera del carril
  const puestos = [];
  const largo = Math.floor(W / S);
  for (let i = 0; i < S; i++) {
    const x = i * largo;
    for (let k = 0; k < largo - 1; k++) pisable[id(x + k, yB)] = 1;
    une(x, yFE, x, yB);
    for (let k = 0; k < largo - 2; k++) une(x + k, yB, x + k + 1, yB);
    une(x + largo - 2, yB, x + largo - 2, yFE);
    puestos.push({ x0: x, casilla: id(x + largo - 3, yB), entrada: id(x, yB) });
  }
  // Huecos de picking: [columna de estantería, fila] con su carril pegado
  const huecos = [];
  for (let a = 0; a < A; a++) for (let y = y0; y < y0 + D; y++) {
    huecos.push({ x: 4 * a, y, carril: id(4 * a + 1, y), otro: id(4 * a + 2, y) });
    huecos.push({ x: 4 * a + 3, y, carril: id(4 * a + 2, y), otro: id(4 * a + 1, y) });
  }
  // Distancias y siguiente paso. Robots: grafo dirigido, solo hacia destinos útiles.
  const INF = 60000;
  const entradas = Array.from({ length: n }, () => []);
  salidas.forEach((l, u) => l.forEach((v) => entradas[v].push(u)));
  const destinos = new Set(puestos.map((p) => p.casilla));
  for (const h of huecos) destinos.add(h.carril);
  const dR = new Uint16Array(n * n).fill(INF), sR = new Int16Array(n * n).fill(-1);
  const cola = new Int32Array(n);
  for (const d of destinos) {
    let i = 0, j = 0; cola[j++] = d; dR[d * n + d] = 0;
    while (i < j) { const v = cola[i++]; for (const u of entradas[v]) if (dR[d * n + u] === INF) { dR[d * n + u] = dR[d * n + v] + 1; sR[d * n + u] = v; cola[j++] = u; } }
  }
  if (op.sentidoUnico) for (const d of destinos) for (let u = 0; u < n; u++) {
    if (dR[d * n + u] === INF || u === d) continue;
    for (const v of salidas[u]) if (dR[d * n + v] === dR[d * n + u] - 1 && Math.abs(v - u) === W) { sR[d * n + u] = v; break; }
  }
  // Personas: van en cualquier sentido
  const dP = new Uint16Array(n * n).fill(INF), sP = new Int16Array(n * n).fill(-1);
  const vec = (c) => { const x = c % W, y = (c / W) | 0, o = []; if (y > 0) o.push(c - W); if (x > 0) o.push(c - 1); if (x < W - 1) o.push(c + 1); if (y < H - 1) o.push(c + W); return o.filter((v) => pisable[v]); };
  const vecinos = Array.from({ length: n }, (_, c) => (pisable[c] ? vec(c) : []));
  for (let d = 0; d < n; d++) {
    if (!pisable[d]) continue;
    let i = 0, j = 0; cola[j++] = d; dP[d * n + d] = 0;
    while (i < j) { const v = cola[i++]; for (const u of vecinos[v]) if (dP[d * n + u] === INF) { dP[d * n + u] = dP[d * n + v] + 1; sP[d * n + u] = v; cola[j++] = u; } }
  }
  return { W, H, n, A, D, S, yTO, yTE, y0, yFO, yFE, yB, id, pisable, salidas, cruce, puestos, huecos, dR, sR, dP, sP, INF };
}

// ---------------------------------------------------------------- pedidos
export function pedidos(op, pl, cuantos) {
  const r = azar(op.semilla);
  const nh = pl.huecos.length;
  // Baraja los huecos y reparte la rotación A, B, C
  const orden = Array.from({ length: nh }, (_, i) => i);
  for (let i = nh - 1; i > 0; i--) { const j = r() % (i + 1); [orden[i], orden[j]] = [orden[j], orden[i]]; }
  const clase = new Uint8Array(nh);
  const cA = Math.floor((nh * op.reparto[0]) / 100), cB = Math.floor((nh * op.reparto[1]) / 100);
  orden.forEach((h, i) => { clase[h] = i < cA ? 0 : i < cB ? 1 : 2; });
  const acum = new Int32Array(nh); let tot = 0;
  for (let h = 0; h < nh; h++) { tot += op.pesos[clase[h]]; acum[h] = tot; }
  const elige = () => { const v = r() % tot; let a = 0, b = nh - 1; while (a < b) { const m = (a + b) >> 1; if (acum[m] > v) b = m; else a = m + 1; } return a; };
  const rango = op.tCogerMax - op.tCogerMin + 1;
  const lista = new Array(cuantos);
  for (let i = 0; i < cuantos; i++) {
    let v = r() % 100, k = 0; while (v >= op.lineas[k]) { v -= op.lineas[k]; k++; }
    const hs = [], ts = [];
    while (hs.length < k + 1) { const h = elige(); if (!hs.includes(h)) { hs.push(h); ts.push(op.tCogerMin + (r() % rango)); } }
    lista[i] = { h: hs, t: ts };
  }
  return { lista, clase };
}

// ---------------------------------------------------------------- escenario compartido (plano + pedidos)
export function escenario(op0 = {}) {
  const op = { ...BASE, ...op0 };
  const pl = plano(op);
  const { lista, clase } = pedidos(op, pl, op.cuantos || 9000);
  return { op, pl, lista, clase, rutasR: new Map(), rutasP: new Map() };
}

// Mejor orden de paradas (programación dinámica; como mucho 5 líneas con 2 carriles cada una)
function rutaRobot(es, ped, desde) {
  const { pl, lista } = es, k = ped * 1000 + desde, hecha = es.rutasR.get(k);
  if (hecha) return hecha;
  const { huecos, dR, n, puestos } = pl, hs = lista[ped].h, m = hs.length, t = 1 << m;
  const par = []; for (let i = 0; i < m; i++) par.push(huecos[hs[i]].carril, huecos[hs[i]].otro);
  const c = new Int32Array(t * 2 * m).fill(1e9), pr = new Int16Array(t * 2 * m).fill(-1);
  for (let j = 0; j < 2 * m; j++) c[(1 << (j >> 1)) * 2 * m + j] = dR[par[j] * n + desde];
  for (let s = 1; s < t; s++) for (let j = 0; j < 2 * m; j++) {
    const v = c[s * 2 * m + j]; if (v >= 1e9) continue;
    for (let q = 0; q < 2 * m; q++) { const b = 1 << (q >> 1); if (s & b) continue; const w = v + dR[par[q] * n + par[j]], u = (s | b) * 2 * m + q; if (w < c[u]) { c[u] = w; pr[u] = j; } }
  }
  let mj = -1, mv = 1e9;
  for (let j = 0; j < 2 * m; j++) { let f = 1e9; for (const p of puestos) f = Math.min(f, dR[p.casilla * n + par[j]]); const v = c[(t - 1) * 2 * m + j] + f; if (v < mv) { mv = v; mj = j; } }
  const paradas = [], lineas = []; let s = t - 1, j = mj;
  while (j >= 0) { paradas.unshift(par[j]); lineas.unshift(j >> 1); const a = pr[s * 2 * m + j]; s ^= 1 << (j >> 1); j = a; }
  const res = { paradas, lineas }; es.rutasR.set(k, res); return res;
}
function rutaPersona(es, ped, desde) {
  const { pl, lista } = es, k = ped * 1000 + desde, hecha = es.rutasP.get(k);
  if (hecha) return hecha;
  const { huecos, dP, n, puestos } = pl, hs = lista[ped].h, m = hs.length, t = 1 << m;
  const par = hs.map((h) => huecos[h].carril);
  const c = new Int32Array(t * m).fill(1e9), pr = new Int16Array(t * m).fill(-1);
  for (let j = 0; j < m; j++) c[(1 << j) * m + j] = dP[par[j] * n + desde];
  for (let s = 1; s < t; s++) for (let j = 0; j < m; j++) {
    const v = c[s * m + j]; if (v >= 1e9) continue;
    for (let q = 0; q < m; q++) { const b = 1 << q; if (s & b) continue; const w = v + dP[par[q] * n + par[j]], u = (s | b) * m + q; if (w < c[u]) { c[u] = w; pr[u] = j; } }
  }
  let mj = -1, mv = 1e9;
  for (let j = 0; j < m; j++) { let f = 1e9; for (const p of puestos) f = Math.min(f, dP[p.casilla * n + par[j]]); const v = c[(t - 1) * m + j] + f; if (v < mv) { mv = v; mj = j; } }
  const paradas = [], lineas = []; let s = t - 1, j = mj;
  while (j >= 0) { paradas.unshift(par[j]); lineas.unshift(j); const a = pr[s * m + j]; s ^= 1 << j; j = a; }
  const res = { paradas, lineas }; es.rutasP.set(k, res); return res;
}

// ---------------------------------------------------------------- almacén en marcha
export class Almacen {
  constructor(es, cambios = {}) {
    this.es = es; const op = (this.op = { ...es.op, ...cambios }); const pl = (this.pl = es.pl);
    const N = (this.N = op.robots), M = (this.M = op.personas), n = pl.n;
    this.tic = 0; this.sigPedido = 0;
    this.ocupa = new Int16Array(n).fill(-1);  // robot que ocupa cada casilla
    this.carro = new Int16Array(n);           // carros en cada casilla
    this.calor = new Int32Array(n);           // tics de robot parado por tráfico, por casilla
    // Robots
    this.rE = new Uint8Array(N); this.rC = new Int16Array(N).fill(-1); this.rDe = new Int16Array(N).fill(-1);
    this.rSuelta = new Int16Array(N).fill(-1); this.rT = new Int16Array(N); this.rTT = new Int16Array(N).fill(1);
    this.rDest = new Int16Array(N).fill(-1); this.rPed = new Int32Array(N).fill(-1); this.rK = new Int8Array(N);
    this.rRuta = new Array(N).fill(null); this.rEsp = new Int32Array(N); this.rPers = new Int16Array(N).fill(-1);
    this.rPuesto = new Int8Array(N).fill(-1); this.rIni = new Int32Array(N); this.rAguarda = new Int32Array(N);
    this.rTiempo = new Int32Array(N * 5); // moverse, esperar persona, cargar, puesto, atasco
    this.rCola = new Int32Array(N);       // parte del atasco que es cola en los puestos
    // Personas
    this.pE = new Uint8Array(M); this.pC = new Int16Array(M); this.pDe = new Int16Array(M); this.pT = new Int16Array(M); this.pTT = new Int16Array(M).fill(1);
    this.pDest = new Int16Array(M).fill(-1); this.pRob = new Int16Array(M).fill(-1); this.pPed = new Int32Array(M).fill(-1);
    this.pK = new Int8Array(M); this.pRuta = new Array(M).fill(null); this.pIni = new Int32Array(M);
    this.pMetros = new Int32Array(M); this.pTiempo = new Int32Array(M * 3); // andar, coger, resto
    this.K = N > 0 ? Math.min(M, op.conRobots ?? Math.ceil(N / op.robotsPorPersona)) : 0; // personas que trabajan con robots
    for (let i = 0; i < M; i++) {
      const p = pl.puestos[i % pl.S]; this.pC[i] = this.pDe[i] = p.casilla;
      if (i >= this.K) { this.pE[i] = P.C_PUESTO; this.pT[i] = 1 + 7 * i; this.carro[p.casilla]++; }
    }
    this.enPuesto = new Int16Array(pl.S);     // robots que van a cada puesto o están en él
    this.dentro = 0;                          // robots ya en la nave
    this.hechos = 0; this.hechosCarro = 0; this.lineas = 0; this.sumaT = 0; this.metrosR = 0; this.nudos = 0;
    this.reclama = new Int16Array(n).fill(-1); this.tocadas = [];
    this.marca = new Int32Array(N); this.vuelta = 0;
    this.corte = null;
  }

  puestoPara(c, hayQueContar) {
    const { pl, op } = this; let mejor = 0, mv = 1e9;
    for (let i = 0; i < pl.S; i++) { const v = pl.dR[pl.puestos[i].casilla * pl.n + c] * op.tRobot + this.enPuesto[i] * op.tEstacion; if (v < mv) { mv = v; mejor = i; } }
    return mejor;
  }
  pedidoRobot(i, desde) {
    const p = this.sigPedido++ % this.es.lista.length; this.rPed[i] = p; this.rRuta[i] = rutaRobot(this.es, p, desde);
    this.rK[i] = 0; this.rIni[i] = this.tic; this.rE[i] = R.ANDA; this.rDest[i] = this.rRuta[i].paradas[0]; this.rAguarda[i] = 0;
  }
  aPuesto(i, c) { const s = this.puestoPara(c); this.rPuesto[i] = s; this.enPuesto[s]++; this.rDest[i] = this.pl.puestos[s].casilla; this.rE[i] = R.ANDA; this.rRuta[i] = null; }
  pedidoCarro(j, desde) {
    const p = this.sigPedido++ % this.es.lista.length; this.pPed[j] = p; this.pRuta[j] = rutaPersona(this.es, p, desde);
    this.pK[j] = 0; this.pIni[j] = this.tic; this.pE[j] = P.C_ANDA; this.pDest[j] = this.pRuta[j].paradas[0];
  }

  paso() {
    const { op, pl, N, M, ocupa, carro, rE, rC, rT, rDest, rEsp } = this, n = pl.n, sR = pl.sR;
    this.tic++;
    // 1) Entran robots desde el garaje, uno cada 2 s, si la entrada está libre
    if (this.dentro < N && this.tic % 10 === 0) {
      const c = pl.id(0, pl.yFE);
      if (ocupa[c] < 0 && !carro[c]) { const i = this.dentro++; ocupa[c] = i; rC[i] = this.rDe[i] = c; rT[i] = 0; this.pedidoRobot(i, c); }
    }
    // 2) Robots: terminan movimientos y tareas
    const tocadas = this.tocadas; tocadas.length = 0; const reclama = this.reclama;
    for (let i = 0; i < this.dentro; i++) {
      const e = rE[i];
      if (rT[i] > 0) {
        rT[i]--;
        if (e === R.ANDA) { this.rTiempo[i * 5]++; if (rT[i] === 0) { const s = this.rSuelta[i]; if (s >= 0) { ocupa[s] = -1; this.rSuelta[i] = -1; } this.rDe[i] = rC[i]; } }
        else if (e === R.PUESTO) {
          this.rTiempo[i * 5 + 3]++;
          if (rT[i] === 0) { this.hechos++; this.lineas += this.es.lista[this.rPed[i]].h.length; this.sumaT += this.tic - this.rIni[i]; this.enPuesto[this.rPuesto[i]]--; this.rPuesto[i] = -1; this.pedidoRobot(i, rC[i]); }
        }
        if (rT[i] > 0) continue;
        if (rE[i] !== R.ANDA) continue;
      } else if (e === R.ESPERA) { this.rTiempo[i * 5 + 1]++; this.rAguarda[i]++; continue; }
      else if (e === R.CARGA) { this.rTiempo[i * 5 + 2]++; continue; }
      // ¿Ha llegado?
      if (rE[i] === R.ANDA && rC[i] === rDest[i]) {
        rEsp[i] = 0;
        if (this.rPuesto[i] >= 0) { rE[i] = R.PUESTO; rT[i] = this.rTT[i] = op.tEstacion; }
        else { rE[i] = R.ESPERA; this.rAguarda[i] = 0; }
        continue;
      }
      // Pide la casilla siguiente; si la quieren dos, pasa quien más lleva esperando
      let sig = sR[rDest[i] * n + rC[i]];
      let libre = ocupa[sig] < 0 && carro[sig] === 0;
      if (!libre && op.sentidoUnico && sig !== rDest[i]) {
        // Si delante hay un robot parado (o un carro), se pasa al otro carril cuando hay sitio
        const o = ocupa[sig], parado = carro[sig] > 0 || (o >= 0 && (rE[o] === R.ESPERA || rE[o] === R.CARGA));
        if (parado && Math.abs(sig - rC[i]) === pl.W) {
          const x = rC[i] % pl.W, l = x % 4 === 1 ? rC[i] + 1 : x % 4 === 2 ? rC[i] - 1 : -1, y = (rC[i] / pl.W) | 0;
          if (l >= 0 && y >= pl.y0 && y < pl.y0 + pl.D) { const f = l + (sig - rC[i]); if (ocupa[l] < 0 && !carro[l] && ocupa[f] < 0 && !carro[f]) { sig = l; libre = true; } }
        }
      }
      if (libre && op.noBloquearCruce && pl.cruce[sig] >= 0 && pl.cruce[rC[i]] !== pl.cruce[sig]) {
        // no entra en el cruce si la primera casilla de fuera está ocupada
        let c = sig; while (pl.cruce[c] === pl.cruce[sig] && c !== rDest[i]) c = sR[rDest[i] * n + c];
        if (ocupa[c] >= 0 && ocupa[c] !== i) libre = false;
      }
      if (libre) { const q = reclama[sig]; if (q < 0) { reclama[sig] = i; tocadas.push(sig); } else if (rEsp[i] > rEsp[q]) reclama[sig] = i; }
      rEsp[i]++;
    }
    for (const c of tocadas) {
      const i = reclama[c]; reclama[c] = -1;
      ocupa[c] = i; this.rSuelta[i] = rC[i]; this.rDe[i] = rC[i]; rC[i] = c; rT[i] = this.rTT[i] = op.tRobot; rEsp[i] = 0; this.metrosR++;
    }
    // Lo que no se ha movido y quería moverse está atascado
    for (let i = 0; i < this.dentro; i++) if (rE[i] === R.ANDA && rT[i] === 0 && rEsp[i] > 0) {
      this.rTiempo[i * 5 + 4]++; this.calor[rC[i]]++; if (rC[i] >= pl.id(0, pl.yB)) this.rCola[i]++;
    }
    // 3) Nudos: robots que se cierran el paso en círculo. Alguien tarda en deshacerlos.
    if (this.tic % 5 === 0) this.deshaceNudos();
    // 4) Personas
    this.personas();
  }

  // Cada robot parado apunta a quien ocupa la casilla que quiere. Si la cadena se cierra, hay un nudo:
  // cuando alguno lleva tNudo esperando, todos los del círculo avanzan a la vez, despacio.
  deshaceNudos() {
    const { rE, rT, rC, rDest, rEsp, ocupa, pl, op, marca } = this, n = pl.n, sR = pl.sR;
    const base = this.vuelta;
    for (let i = 0; i < this.dentro; i++) {
      if (marca[i] > base || rE[i] !== R.ANDA || rT[i] > 0 || rEsp[i] < 5) continue;
      const v = ++this.vuelta; let k = i;
      while (k >= 0 && marca[k] <= base && rE[k] === R.ANDA && rT[k] === 0 && rEsp[k] >= 5 && rC[k] !== rDest[k]) { marca[k] = v; k = ocupa[sR[rDest[k] * n + rC[k]]]; }
      if (k < 0 || marca[k] !== v) continue;
      const ciclo = []; let q = k, listo = false;
      do { ciclo.push(q); if (rEsp[q] >= op.tNudo) listo = true; q = ocupa[sR[rDest[q] * n + rC[q]]]; } while (q !== k);
      if (!listo) continue;
      this.nudos++;
      const nuevas = ciclo.map((q) => sR[rDest[q] * n + rC[q]]);
      ciclo.forEach((q, j) => { this.rDe[q] = rC[q]; rC[q] = nuevas[j]; ocupa[nuevas[j]] = q; this.rSuelta[q] = -1; rT[q] = this.rTT[q] = op.tRobot * 2; rEsp[q] = 0; this.metrosR++; });
    }
  }

  personas() {
    const { op, pl, M, pE, pC, pT, pDest, rE, rC, ocupa, carro } = this, n = pl.n, sP = pl.sP, dP = pl.dP, dR = pl.dR;
    for (let j = 0; j < M; j++) {
      const e = pE[j];
      if (e === P.VA || e === P.C_ANDA) this.pTiempo[j * 3]++; else if (e === P.COGE || e === P.C_COGE) this.pTiempo[j * 3 + 1]++; else this.pTiempo[j * 3 + 2]++;
      if (pT[j] > 0) { pT[j]--; if (pT[j] > 0) continue; if (e === P.VA || e === P.C_ANDA) this.pDe[j] = pC[j]; }
      if (e === P.VA) {
        if (pC[j] === pDest[j]) { pE[j] = P.AGUARDA; }
        else { const s = sP[pDest[j] * n + pC[j]]; this.pDe[j] = pC[j]; pC[j] = s; this.pMetros[j]++; pT[j] = this.pTT[j] = ocupa[s] >= 0 && ocupa[s] !== this.pRob[j] ? op.tApretado : op.tPersona; continue; }
      }
      if (pE[j] === P.AGUARDA) {
        const i = this.pRob[j];
        if (rE[i] === R.ESPERA) { rE[i] = R.CARGA; pE[j] = P.COGE; const ru = this.rRuta[i]; pT[j] = this.pTT[j] = this.es.lista[this.rPed[i]].t[ru.lineas[this.rK[i]]]; }
        continue;
      }
      if (e === P.COGE) {
        const i = this.pRob[j]; this.pRob[j] = -1; this.rPers[i] = -1; pE[j] = P.LIBRE;
        const k = ++this.rK[i]; if (k < this.rRuta[i].paradas.length) { rE[i] = R.ANDA; this.rDest[i] = this.rRuta[i].paradas[k]; this.rAguarda[i] = 0; } else this.aPuesto(i, rC[i]);
      }
      // Con carro
      if (e === P.C_PUESTO) {
        if (this.pPed[j] >= 0) { this.hechos++; this.hechosCarro++; this.lineas += this.es.lista[this.pPed[j]].h.length; this.sumaT += this.tic - this.pIni[j]; }
        this.pedidoCarro(j, pC[j]);
      } else if (e === P.C_COGE) {
        const k = ++this.pK[j]; pE[j] = P.C_ANDA;
        if (k < this.pRuta[j].paradas.length) pDest[j] = this.pRuta[j].paradas[k];
        else { let mv = 1e9; for (const p of pl.puestos) { const v = dP[p.casilla * n + pC[j]]; if (v < mv) { mv = v; pDest[j] = p.casilla; } } this.pRuta[j] = null; }
      }
      if (pE[j] === P.C_ANDA) {
        if (pC[j] === pDest[j]) {
          if (this.pRuta[j]) { pE[j] = P.C_COGE; pT[j] = this.pTT[j] = this.es.lista[this.pPed[j]].t[this.pRuta[j].lineas[this.pK[j]]]; }
          else { pE[j] = P.C_PUESTO; pT[j] = this.pTT[j] = op.tEstacion; }
        } else {
          const s = sP[pDest[j] * n + pC[j]]; carro[pC[j]]--; this.pDe[j] = pC[j]; pC[j] = s; carro[s]++; this.pMetros[j]++;
          pT[j] = this.pTT[j] = ocupa[s] >= 0 ? op.tApretado + 1 : op.tCarro;
        }
      }
    }
    // Reparto, una vez por segundo: cada persona libre va al robot que antes puede atender (los que ya esperan, primero)
    if (this.tic % 5) return;
    for (let j = 0; j < this.K; j++) {
      if (pE[j] !== P.LIBRE) continue;
      let mejor = -1, mv = 1e9;
      for (let i = 0; i < this.dentro; i++) {
        if (this.rPers[i] >= 0 || this.rPuesto[i] >= 0) continue; const er = rE[i]; if (er !== R.ESPERA && er !== R.ANDA) continue;
        const d = this.rDest[i]; const anda = dP[d * n + pC[j]] * op.tPersona;
        let v;
        if (er === R.ESPERA) v = anda - (this.rAguarda[i] >> 2);
        else { const falta = dR[d * n + rC[i]]; if (falta > 10) continue; const lleg = falta * op.tRobot; v = (anda > lleg ? anda : lleg) + 10; }
        if (v < mv) { mv = v; mejor = i; }
      }
      if (mejor >= 0) { this.pRob[j] = mejor; this.rPers[mejor] = j; pE[j] = P.VA; pDest[j] = this.rDest[mejor]; }
    }
  }

  avanza(tics) { for (let i = 0; i < tics; i++) this.paso(); return this; }

  // Marca el final del arranque: las medidas se cuentan desde aquí
  corta() {
    this.corte = { tic: this.tic, hechos: this.hechos, lineas: this.lineas, sumaT: this.sumaT, metrosR: this.metrosR, nudos: this.nudos,
      rT: this.rTiempo.slice(), rCola: this.rCola.slice(), pM: this.pMetros.slice(), pT: this.pTiempo.slice(), calor: this.calor.slice() };
    return this;
  }
  medidas() {
    const c = this.corte || { tic: 0, hechos: 0, lineas: 0, sumaT: 0, metrosR: 0, nudos: 0 };
    const h = (this.tic - c.tic) / (3600 * TICS_S), hechos = this.hechos - c.hechos;
    const s = [0, 0, 0, 0, 0]; let cola = 0;
    for (let i = 0; i < this.N; i++) { for (let k = 0; k < 5; k++) s[k] += this.rTiempo[i * 5 + k] - (c.rT ? c.rT[i * 5 + k] : 0); cola += this.rCola[i] - (c.rCola ? c.rCola[i] : 0); }
    const tot = s.reduce((a, b) => a + b, 0) || 1;
    let metros = 0; const pt = [0, 0, 0];
    for (let j = 0; j < this.M; j++) { metros += this.pMetros[j] - (c.pM ? c.pM[j] : 0); for (let k = 0; k < 3; k++) pt[k] += this.pTiempo[j * 3 + k] - (c.pT ? c.pT[j * 3 + k] : 0); }
    const ptt = pt.reduce((a, b) => a + b, 0) || 1;
    return {
      robots: this.N, personas: this.M, conRobots: this.K, horas: h, pedidos: hechos, porHora: hechos / h, lineasHora: (this.lineas - c.lineas) / h,
      minPedido: hechos ? (this.sumaT - c.sumaT) / hechos / TICS_S / 60 : 0, porPersonaHora: hechos / h / this.M,
      metrosPersonaHora: metros / h / this.M, metrosPedido: hechos ? metros / hechos : 0, metrosRobotHora: this.N ? (this.metrosR - c.metrosR) / h / this.N : 0,
      robot: { moverse: s[0] / tot, esperar: s[1] / tot, cargar: s[2] / tot, puesto: s[3] / tot, atasco: s[4] / tot, cola: cola / tot },
      persona: { andar: pt[0] / ptt, coger: pt[1] / ptt, resto: pt[2] / ptt }, nudos: (this.nudos - c.nudos) / h,
    };
  }
}
