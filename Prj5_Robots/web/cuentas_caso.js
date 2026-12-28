// Las cuentas del caso: del calendario simulado a los indicadores y al dinero. Lo usa la web; las medidas DAX del informe hacen lo mismo.
// Turno (t): M mañana · T tarde · N noche · S y R sábado por la mañana y por la tarde. En el panel, S y R son «Sábado».
export const SUPUESTOS = { hora: 26.42, robot: 30000, mantiene: 20, camaras: 500, luz: 150, vida: 5 };
// Inversión: [concepto, presupuesto, gastado, nota]. La primera línea sale del precio del robot.
export const INVERSION = [['20 robots', null, null, 'Supuesto: 30.000 € cada uno'], ['Programa y conexión', 90000, 108000, 'Dos meses más de lo previsto'], ['Cargadores y electricidad', 40000, 41500, ''], ['Nivelar y pintar el suelo', 25000, 37000, 'Hubo que rellenar juntas'], ['Cámaras 3D con IA', 36000, 36000, 'Ocho, instaladas para el estudio'], ['Formación del equipo', 15000, 13500, '']];
export const PERSONAS = 6, JORNADA = 8, HT = PERSONAS * JORNADA, ROBOTS = 20;
export const MES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'];
export const masMeses = (m, k) => { const [a, b] = m.split('-').map(Number), n = a * 12 + b - 1 + k; return `${Math.floor(n / 12)}-${String((n % 12) + 1).padStart(2, '0')}`; };
export const mesCorto = (m, conAno = true) => `${MES[+m.slice(5) - 1]}${conAno ? ' ' + m.slice(0, 4) : ''}`;
export const grupo = (t) => (t === 'R' ? 'S' : t);
export const inversion = (s) => INVERSION.map(([q, p, g, n], i) => (i ? [q, p, g, n] : [q, ROBOTS * s.robot, ROBOTS * s.robot, n]));
const suma = (l, f) => l.reduce((a, b) => a + f(b), 0);

// Resumen de un conjunto de turnos
export function mide(l) {
  const ped = suma(l, (t) => t.hechos), act = suma(l, (t) => t.act), hp = l.length * HT, tr = suma(l, (t) => t.tr), es = suma(l, (t) => t.es), at = suma(l, (t) => t.at), rh = tr + es + at, km = suma(l, (t) => t.km), and = suma(l, (t) => t.and), cog = suma(l, (t) => t.cog), prev = suma(l, (t) => t.previstos), serv = suma(l, (t) => t.robots);
  return { turnos: l.length, ped, act, hp, ritmo: act ? ped / act : 0, porPersona: hp ? ped / hp : 0, porMil: ped ? (hp / ped) * 1000 : 0, kmTurno: l.length ? km / l.length / PERSONAS : 0, mPedido: ped ? (km * 1000) / ped : 0, andar: act ? (and / act / PERSONAS) * 60 : 0, coger: act ? (cog / act / PERSONAS) * 60 : 0,
    rTr: rh ? (tr / rh) * 60 : 0, rEs: rh ? (es / rh) * 60 : 0, rAt: rh ? (at / rh) * 60 : 0, hTr: tr, hEs: es, hAt: at, disp: prev ? serv / prev : 0, enServicio: l.length ? serv / l.length : 0, previstos: l.length ? prev / l.length : 0, porRobot: rh ? ped / rh : 0 };
}
export const mesDe = (f) => f.slice(0, 7);
export function servicio(dias) { const e = suma(dias, (d) => d.entran); return e ? suma(dias, (d) => Math.max(0, d.entran - d.quedan)) / e : 0; }

// Dinero, mes a mes, desde que entran los primeros robots
export function dinero(datos, s = SUPUESTOS) {
  const inv = inversion(s), previsto = suma(inv, (i) => i[1]), gastado = suma(inv, (i) => i[2]), T = datos.turnos, meses = [...new Set(T.map((t) => mesDe(t.f)))], de = (m) => T.filter((t) => mesDe(t.f) === m), r25 = mide(T.filter((t) => t.f < '2026')), hpp = r25.hp / r25.ped, ini = datos.caso.tandas[0][0].slice(0, 7);
  const enSitio = (m) => datos.caso.tandas.reduce((a, [d, n]) => (d.slice(0, 7) <= m ? n : a), 0), gastos = (n) => (n * s.robot * s.mantiene) / 100 / 12 + s.camaras + s.luz;
  const fila = (m, ped, hp, invT) => { const n = enSitio(m), bruto = m >= ini ? (ped * hpp - hp) * s.hora : 0, gasto = n ? gastos(n) : 0, amort = n ? invT / s.vida / 12 : 0; return { m, ped, hp, n, evitadas: m >= ini ? ped * hpp - hp : 0, bruto, gasto, neto: bruto - gasto, gente: (hp * s.hora) / ped, robots: (gasto + amort) / ped, coste: (hp * s.hora + gasto + amort) / ped }; };
  const real = meses.map((m) => { const q = mide(de(m)); return fila(m, q.ped, q.hp, gastado); }), plan = meses.filter((m) => m >= ini).map((m) => { const l = datos.plan.filter((p) => mesDe(p[0]) === m); return fila(m, suma(l, (p) => p[1]), suma(l, (p) => p[2]) * HT, previsto); });
  const curva = (filas, inv0, k = 60) => { const l = filas.filter((f) => f.m >= ini), ult = l.slice(-6), media = suma(ult, (f) => f.neto) / ult.length, pts = [{ m: masMeses(ini, -1), v: -inv0, real: true }]; let v = -inv0; for (let i = 0; i < k; i++) { const m = masMeses(ini, i), r = l.find((f) => f.m === m); v += r ? r.neto : media; pts.push({ m, v, real: !!r }); }
    const cruce = pts.findIndex((p, i) => i && p.v >= 0), meses0 = cruce > 0 ? cruce - pts[cruce].v / (pts[cruce].v - pts[cruce - 1].v) : media > 0 ? k - pts[k].v / media : null, f = [-inv0, ...pts.slice(1).map((p, i) => p.v - pts[i].v)];
    const van = (r) => f.reduce((a, x, i) => a + x / (1 + r) ** (i / 12), 0); let a = -0.9, b = 3; if (van(a) * van(b) < 0) for (let i = 0; i < 80; i++) { const c = (a + b) / 2; if (van(a) * van(c) <= 0) b = c; else a = c; } else a = b = null;
    return { pts, media, meses: meses0, cuando: meses0 === null ? null : masMeses(ini, Math.ceil(meses0) - 1), tir: a === null ? null : (a + b) / 2, a: (n) => pts[n].v, hoy: [...pts].reverse().find((p) => p.real).v }; };
  const R = curva(real, gastado), P = curva(plan, previsto);
  return { s, inv, previsto, gastado, hpp, ini, real, plan, R, P, recuperado: gastado + R.hoy, gastoMes: gastos(ROBOTS) };
}
export const horizonte = (d, n) => { const l = d.real.filter((f) => f.m >= d.ini), ult = l.slice(-6), med = (k) => suma(ult, (f) => f[k]) / ult.length, val = (k) => { let v = 0; for (let i = 0; i < n; i++) v += l[i] ? l[i][k] : med(k); return v; }; return { n, bruto: val('bruto'), gasto: val('gasto'), inv: d.gastado, saldo: val('bruto') - val('gasto') - d.gastado }; };
// Demanda esperada por día laborable y primer mes, fuera de campaña, en que dos turnos no llegan
const BASE = { base: 5500, crece: 0.07, mes: [1.03, 0.94, 0.96, 0.96, 0.98, 0.99, 1.0, 0.86, 0.99, 1.02, 1.13, 1.07] };
export const demandaDia = (m, crece = BASE.crece) => { const [a, b] = m.split('-').map(Number), t = (a - 2025) * 12 + b - 0.5; return BASE.base * (1 + BASE.crece) ** (Math.min(t, 23) / 12) * (1 + crece) ** (Math.max(0, t - 23) / 12) * BASE.mes[b - 1]; };
export const llegaHasta = (porDia, crece) => { for (let k = 1; k < 72; k++) { const m = masMeses('2026-11', k), q = +m.slice(5); if (q === 11 || q === 12 || q === 1) continue; if (demandaDia(m, crece) > porDia) return m; } return null; };
// Formas de sacar más pedidos: lo que cuesta cada una y hasta cuándo aguanta. Los robots nuevos, a lo que han costado los primeros con su cargador y su parte del programa.
export function crecer(datos, s = SUPUESTOS, crece = 0.07) {
  const o = datos.opciones, busca = (r, p) => o.find((q) => q.robots === r && q.personas === p && !q.unico).x, b = mide(datos.turnos.filter((t) => t.f >= '2026-06' && t.f < '2026-12')), fr = b.ritmo / busca(20, 6), H = 2 * JORNADA, DIAS = 21, hoy = b.ritmo * H, inv = inversion(s), porRobot = (inv[0][2] + inv[1][2] + inv[2][2]) / ROBOTS;
  const una = (k, n, invT, mes, mas) => ({ k, n, inv: invT, mes, mas, cada: (mes + invT / s.vida / 12) / (mas * DIAS), dia: hoy + mas, hasta: llegaHasta(hoy + mas, crece) }), rob = (n) => una('robot', n, n * porRobot, (n * s.robot * s.mantiene) / 1200, (busca(20 + n, 6) * fr - b.ritmo) * H);
  return { hoy, ritmo: b.ritmo, hasta: llegaHasta(hoy, crece), porRobot, lista: [una('noche', 1, 0, (HT * s.hora * 52) / 12, (b.ritmo * JORNADA) / 5), una('persona', 1, 0, H * DIAS * s.hora, (busca(20, 7) * fr - b.ritmo) * H), rob(5), rob(10)] };
}
