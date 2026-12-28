# Comprueba lo que enseña el panel contra un cálculo aparte, hecho desde los datos en bruto y sin usar el código del panel.
# node ../web/lee.mjs leido.json  y después  python comprueba_panel.py leido.json
import json, sys, math, pathlib
from decimal import Decimal, ROUND_HALF_UP
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')
RAIZ = pathlib.Path(__file__).resolve().parent.parent
B = json.loads((RAIZ / 'motor/datos/implantacion.json').read_text(encoding='utf-8')); OP = json.loads((RAIZ / 'motor/datos/opciones.json').read_text(encoding='utf-8')); L = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8'))
MES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']; LARGO = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
def f(v, d=0):
    if v is None or not math.isfinite(v): return '–'
    q = Decimal(repr(round(float(v), 6))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP); s = f'{abs(q):,.{d}f}'.replace(',', '_').replace('.', ',').replace('_', '.'); return ('−' if q < 0 else '') + s
grupo = lambda t: 'S' if t == 'R' else t
T = [dict(t, m=t['f'][:7], g=grupo(t['t'])) for t in B['turnos']]
def mira(ano, meses, tur): return [t for t in T if t['f'][:4] == ano and t['f'][5:7] in meses and t['g'] in tur]
S = lambda l, k: math.fsum(t[k] for t in l)
def pedidos_hora(l): return S(l, 'hechos') / S(l, 'act') if l else None
HORAS_TURNO = 6 * 8
def tanda(m, partes=B['caso']['tandas']):
    n = 0
    for d, k in partes:
        if d[:7] <= m: n = k
    return n
def tanda_dia(d):
    n = 0
    for q, k in B['caso']['tandas']:
        if q <= d: n = k
    return n
PRE = {'robots': 600000, 'programa': 90000, 'cargadores': 40000, 'suelo': 25000, 'camaras': 36000, 'formacion': 15000}; GAS = {'robots': 600000, 'programa': 108000, 'cargadores': 41500, 'suelo': 37000, 'camaras': 36000, 'formacion': 13500}
def suma_mes(m, k): a, b = map(int, m.split('-')); n = a * 12 + b - 1 + k; return f'{n // 12}-{n % 12 + 1:02d}'
def dinero(sup):
    l25 = [t for t in T if t['f'] < '2026']; hpp = len(l25) * HORAS_TURNO / S(l25, 'hechos')
    def linea(m, ped, hp, inv):
        n = tanda(m); bruto = (ped * hpp - hp) * sup['hora'] if m >= '2026-03' else 0; gasto = n * 30000 * sup['mantiene'] / 1200 + 650 if n else 0; am = inv / sup['vida'] / 12 if n else 0
        return dict(m=m, ped=ped, hp=hp, horas=ped * hpp - hp if m >= '2026-03' else 0, bruto=bruto, gasto=gasto, neto=bruto - gasto, coste=(hp * sup['hora'] + gasto + am) / ped, maq=gasto + am)
    real = {}; plan = {}
    for m in sorted({t['m'] for t in T}): l = [t for t in T if t['m'] == m]; real[m] = linea(m, S(l, 'hechos'), len(l) * HORAS_TURNO, sum(GAS.values()))
    for m in sorted({p[0][:7] for p in B['plan'] if p[0] >= '2026-03'}): l = [p for p in B['plan'] if p[0][:7] == m]; plan[m] = linea(m, sum(p[1] for p in l), sum(p[2] for p in l) * HORAS_TURNO, sum(PRE.values()))
    def camino(q, inv):
        ms = [m for m in sorted(q) if m >= '2026-03']; media = math.fsum(q[m]['neto'] for m in ms[-6:]) / 6; v = -inv; pts = [v]; flujo = [-inv]
        for i in range(60): m = suma_mes('2026-03', i); x = q[m]['neto'] if m in q else media; v += x; pts.append(v); flujo.append(x)
        k = next((i for i in range(1, 61) if pts[i] >= 0), None); cuando = suma_mes('2026-03', k - 1) if k else (suma_mes('2026-03', math.ceil(60 - pts[60] / media) - 1) if media > 0 else None); nmes = k if k else (math.ceil(60 - pts[60] / media) if media > 0 else None)
        van = lambda r: math.fsum(x / (1 + r) ** (i / 12) for i, x in enumerate(flujo)); a, b = -0.9, 3.0
        if van(a) * van(b) < 0:
            for _ in range(200): c = (a + b) / 2; a, b = (a, c) if van(a) * van(c) <= 0 else (c, b)
            tir = (a + b) / 2
        else: tir = None
        return dict(pts=pts, media=media, cuando=cuando, n=nmes, tir=tir, hoy=pts[9])
    return dict(real=real, plan=plan, hpp=hpp, R=camino(real, sum(GAS.values())), P=camino(plan, sum(PRE.values())))
def coste(D, ano, meses, tur, sup):
    l = mira(ano, meses, tur); ped = S(l, 'hechos')
    if not ped: return None
    maq = 0
    if ano == '2026':
        for m in meses:
            q = D['real'].get(f'2026-{m}'); todo = math.fsum(t['robots'] * t['act'] for t in mira('2026', {m}, 'MTNS')); mio = math.fsum(t['robots'] * t['act'] for t in mira('2026', {m}, tur)); maq += q['maq'] * (mio / todo if todo else 0) if q else 0
    return (len(l) * HORAS_TURNO * sup['hora'] + maq) / ped
def servicio(ano, meses): l = [d for d in B['dias'] if d['f'][:4] == ano and d['f'][5:7] in meses]; return sum(max(0, d['entran'] - d['quedan']) for d in l) / sum(d['entran'] for d in l)
def robots(meses, tur, cual): return [r for r in B['robots'] if r[0][:4] == '2026' and r[0][5:] in meses and grupo(r[1]) in tur and cual(r[2])]
def flota(l): h = math.fsum(r[6] + r[7] + r[8] for r in l); pv = sum(r[3] for r in l); sv = sum(r[4] for r in l); q = lambda k: 60 * math.fsum(r[k] for r in l) / h if h else None; return dict(por=math.fsum(r[5] for r in l) / h if h else None, disp=100 * sv / pv if pv else None, prev=pv, serv=sv, tr=q(6), es=q(7), at=q(8))
def demanda(m, crece):
    a, b = map(int, m.split('-')); t = (a - 2025) * 12 + b - .5; mes = [1.03, .94, .96, .96, .98, .99, 1, .86, .99, 1.02, 1.13, 1.07]; return 5500 * 1.07 ** (min(t, 23) / 12) * (1 + crece) ** (max(0, t - 23) / 12) * mes[b - 1]
def hasta(dia, crece):
    for k in range(1, 72):
        m = suma_mes('2026-11', k)
        if m[5:] in ('11', '12', '01'): continue
        if demanda(m, crece) > dia: return m
corto = lambda m: f"{MES[int(m[5:]) - 1]} {m[:4]}"; largo = lambda m: f"{LARGO[int(m[5:]) - 1]} de {m[:4]}"
n = mal = 0
def es(caso, que, dice, toca):
    global n, mal; n += 1; dice = str(dice).replace('\u00a0', ' ').strip(); toca = str(toca).strip()
    if dice != toca: mal += 1; print(f'  MAL [{caso}] {que}: el panel dice «{dice}» y sale «{toca}»')
for caso, q in L.items():
    ms, tur, sup = set(q['meses']), q['turnos'], {'hora': 26.42, 'mantiene': 20, 'vida': 5, 'crece': 7, **q['sup']}; D = dinero(sup); a, b = mira('2025', ms, tur), mira('2026', ms, tur); pg = q['pag']
    K = {k[0]: k for p in pg.values() for k in p['kpis']}; flecha = lambda x, y, d=0: ('igual' if abs(x / y - 1) < .005 else f"{'▲' if x > y else '▼'} {f(abs(x / y - 1) * 100, d)} %") if x is not None and y else ''
    for t, x, y, d in [('Pedidos por hora', pedidos_hora(b), pedidos_hora(a), 0), ('Pedidos por persona y hora', S(b, 'hechos') / len(b) / 48 if b else None, S(a, 'hechos') / len(a) / 48, 1), ('Kilómetros por persona y turno', S(b, 'km') / len(b) / 6 if b else None, S(a, 'km') / len(a) / 6, 1)]:
        es(caso, t, K[t][1], f(x, d)); es(caso, t + ', antes', K[t][3], 'antes ' + f(y, d)); es(caso, t + ', cambio', K[t][2], flecha(x, y))
    es(caso, 'Horas de persona', K['Horas de persona'][1], f(len(b) * 48)); es(caso, 'Horas de persona, antes', K['Horas de persona'][3], 'antes ' + f(len(a) * 48))
    ca, cb = coste(D, '2025', ms, tur, sup), coste(D, '2026', ms, tur, sup); es(caso, 'Coste por pedido', K['Coste por pedido'][1], f(cb, 2) + ('€' if cb else '')); es(caso, 'Coste, antes', K['Coste por pedido'][3], f'antes {f(ca, 2)} €'); es(caso, 'Coste, cambio', K['Coste por pedido'][2], flecha(cb, ca))
    sa, sb = servicio('2025', ms), servicio('2026', ms); es(caso, 'Mismo día', K['Pedidos servidos el mismo día'][1:4], [f(100 * sb, 1) + '%', f"{'▲' if sb >= sa else '▼'} {f(abs(sb - sa) * 100, 1)} puntos", f'antes {f(100 * sa, 1)} %'])
    todos = mira('2026', ms, 'MTNS'); ah = max(0, S(todos, 'hechos') * D['hpp'] - len(todos) * 48); es(caso, 'Horas ahorradas', K['Horas ahorradas'][1], f(ah)); es(caso, 'Horas de los robots', K['Horas trabajadas por los robots'][1], f(S(b, 'tr')))
    ult = f'2026-{max(ms)}'; i = int(ult[5:]) - 2; rec = sum(GAS.values()) + D['R']['pts'][i]; es(caso, 'Inversión recuperada', K['Inversión recuperada'][1:3], [f(100 * rec / 836000) + '%', f'{f(rec)} de 836.000 €'])
    # estudio y realidad
    t = pg['resumen']['tablas'][0]; lp = [p for p in B['plan'] if p[0][:4] == '2026' and p[0][5:7] in ms]; rp = sum(p[1] for p in lp) / math.fsum(p[1] / B['curva'][tanda_dia(p[0])] for p in lp); pl = [D['plan'][f'2026-{m}'] for m in ms]; re_ = [D['real'][f'2026-{m}'] for m in ms]; cm = lambda l: math.fsum(x['coste'] * x['ped'] for x in l) / math.fsum(x['ped'] for x in l); me = lambda l: math.fsum(x['neto'] for x in l) / len(l); sg = lambda v: ('+' if v > 0 else '−' if v < 0 else '') + f(abs(v) * 100, 1) + ' %'; rr = pedidos_hora(todos)
    dm = D['R']['n'] - D['P']['n'] if D['R']['n'] and D['P']['n'] else None
    esp = [['Pedidos por hora', f(rp), f(rr), sg(rr / rp - 1)], ['Horas de persona', f(sum(x['hp'] for x in pl)), f(sum(x['hp'] for x in re_)), sg(sum(x['hp'] for x in re_) / sum(x['hp'] for x in pl) - 1)], ['Coste por pedido', f(cm(pl), 2) + ' €', f(cm(re_), 2) + ' €', sg(cm(re_) / cm(pl) - 1)], ['Inversión', '806.000 €', '836.000 €', '+3,7 %'], ['Ahorro neto al mes', f(me(pl)) + ' €', f(me(re_)) + ' €', sg(me(re_) / me(pl) - 1) if me(pl) > 0 else '–'], ['Se recupera', corto(D['P']['cuando']) if D['P']['cuando'] else 'nunca', corto(D['R']['cuando']) if D['R']['cuando'] else 'nunca', '–' if dm is None else 'igual' if dm == 0 else f"{'+' if dm > 0 else '−'}{abs(dm)} {'mes' if abs(dm) == 1 else 'meses'}"]]
    for x, y in zip(t[1:], esp):
        for u, w, c in zip(x, y, ('fila', 'estudio', 'real', 'diferencia')): es(caso, f'{y[0]}, {c}', u, w)
    # robots
    sol = q['robot']; todosR = robots(ms, tur, lambda i: True); F = flota(todosR); U = flota([r for r in todosR if r[2] == sol]) if sol else F; kr = pg['robots']['kpis']; es(caso, 'Pedidos por robot', kr[0][1], f(U['por'], 1)); es(caso, 'En servicio', kr[1][1], f(U['disp'], 1) + ('%' if U['disp'] is not None else ''))
    if U['tr'] is not None: es(caso, 'La hora del robot', pg['robots']['reparto'], [f'{x}|{f(U[k], 1)} minutos de cada hora' for x, k in (('Trabajando', 'tr'), ('Esperando a una persona', 'es'), ('Atascado', 'at'))])
    if 'r1' not in pg['robots']['tips']:
        es(caso, 'Aviso en vez de gráfica de robots', 'sin horas', 'sin horas' if not math.fsum(r[6] + r[7] + r[8] for r in todosR) else 'hay horas')
    for i, z in enumerate(pg['robots']['tips'].get('r1', [])):
        l = [r for r in todosR if r[2] == i + 1]; v = [math.fsum(r[k] for r in l) for k in (6, 7, 8)] + [sum(r[3] - r[4] for r in l) * 8]; p = [f'{a}: {f(x)} h' for a, x in zip(('Trabajando', 'Esperando a una persona', 'Atascado', 'Averiado'), v) if x]; es(caso, f'Horas del R-{i + 1:02d}', z, '|'.join([f'R-{i + 1:02d}'] + (p + ([f'Total: {f(math.fsum(v))} h'] if len(p) > 1 else []) if p else ['Sin turnos'])))
    at = defaultdict(lambda: [0, 0])
    for r in B['atascos']:
        if r[0][:4] == '2026' and r[0][5:] in ms and grupo(r[1]) in tur and r[3] < 6: at[r[3], r[2]][0] += r[5]; at[r[3], r[2]][1] += r[4]
    for z in pg['robots']['mat']: x, y, w = z.split('|'); pas, h = 'ABCDEF'.index(x[8]), int(x.split('de ')[1].split(' a')[0]); o = at[pas, h]; es(caso, x, w, f(o[0] / o[1]) if o[1] else '–')
    # horas
    def hora(l): h = S(l, 'act') * 6; return [60 * S(l, 'and') / h, 60 * S(l, 'cog') / h]
    if a and b: ha, hb = hora(a), hora(b); es(caso, 'La hora de una persona', pg['horas']['reparto'], [f'{x}|{f(v, 1)} minutos de cada hora' for h in (ha, hb) for x, v in zip(('Andando', 'Cogiendo artículos', 'En el puesto o esperando'), h + [60 - sum(h)])])
    N = {'M': 'Mañana', 'T': 'Tarde', 'N': 'Noche', 'S': 'Sábado'}; al = tur == 'MTNS' or len(tur) == 4
    for i, z in enumerate(pg['horas']['tips']['h1']):
        an, k = ('2025', i + 1) if i < 12 else ('2026', i - 11); v = [(N[g], len(mira(an, {f'{k:02d}'}, g)) * 48) for g in 'MTNS' if g in tur]; v = [x for x in v if x[1]]; p = [f'{x}: {f(y)} h' for x, y in v] + ([f'Total: {f(sum(y for _, y in v))} h'] if len(v) > 1 else []); m = mira(an, {f'{k:02d}'}, 'MTNS')
        if al and an == '2026' and k > 2: p.append(f"Horas que habrían hecho falta sin robots: {f(S(m, 'hechos') * D['hpp'])} h")
        es(caso, f'Horas de {LARGO[k - 1]} de {an}', z, '|'.join([f'{LARGO[k - 1]} de {an}'] + (p or ['Sin turnos'])))
    for g, z in zip([g for g in 'MTNS' if g in tur], pg['horas']['tips']['h2']): v = [mira(an, ms, g) for an in ('2026', '2025')]; es(caso, f'Por persona, {N[g]}', z, '|'.join([N[g]] + [f"{an}: {f(S(l, 'hechos') / len(l) / 48) if l else 'sin turnos'}" for an, l in zip(('2026', '2025'), v)]))
    for i, z in enumerate(pg['horas']['tips']['h4']): m = f'2026-{i + 3:02d}'; h = max(0, D['real'][m]['horas']); es(caso, f'Ahorradas {m}', z, f"{LARGO[i + 2]} de 2026|Horas ahorradas: {f(h)} h, {f(h * sup['hora'])} €")
    # dinero
    k = {x[0]: x for x in pg['renta']['kpis']}; R, P = D['R'], D['P']; es(caso, 'Ahorro neto', [k['Ahorro neto al mes'][1], k['Ahorro neto al mes'][3]], [f(R['media']) + '€', f"El estudio decía {f(P['media'])} €"]); es(caso, 'Se recupera en', k['Se recupera en'][1], corto(R['cuando']) if R['cuando'] else 'nunca'); es(caso, 'A cinco años', k['Resultado a cinco años'][1], ('+' if R['pts'][60] > 0 else '−') + f(abs(R['pts'][60])) + '€'); es(caso, 'TIR', k['Resultado a cinco años'][3], 'No se recupera en cinco años' if R['tir'] is None else f"Rentabilidad del {f(100 * R['tir'])} % al año (TIR)")
    tb = pg['renta']['tablas'][1]
    for j, meses_ in enumerate((12, 36, 60), 1):
        ob = lambda c: math.fsum(D['real'][m][c] if (m := suma_mes('2026-03', i)) in D['real'] else math.fsum(D['real'][f'2026-{x:02d}'][c] for x in range(6, 12)) / 6 for i in range(meses_)); br, ga = ob('bruto'), ob('gasto'); r = br - ga - 836000
        es(caso, f'A {meses_} meses', [x[j] for x in tb[1:]], [f(br), '−' + f(ga), '−836.000', ('+' if r > 0 else '−') + f(abs(r))])
    for i, z in enumerate(pg['renta']['tips']['d1']): m = suma_mes('2026-03', i - 1); es(caso, f'Dinero {m}', z, f"{largo(m) if i else 'Al empezar'}|{'Real' if m <= '2026-11' else 'Previsión'}: {f(R['pts'][i])} €|Estudio: {f(P['pts'][i])} €")
    busca = lambda r, p: next(o['x'] for o in OP if o['robots'] == r and o['personas'] == p and not o.get('unico')); l6 = [t for t in T if '2026-06' <= t['m'] <= '2026-11']; hoy = pedidos_hora(l6); fr = hoy / busca(20, 6); por = (600000 + 108000 + 41500) / 20; H = sup['hora']; cr = sup['crece'] / 100
    op = [('Abrir una noche a la semana', 'Seis personas, ocho horas', hoy * 8 / 5, 48 * H * 52 / 12, 0), ('Una persona más por turno', 'Siete en vez de seis, mañana y tarde', (busca(20, 7) * fr - hoy) * 16, 16 * 21 * H, 0)] + [(f'{x} robots más', f'{f(c * por)} € de inversión', (busca(20 + c, 6) * fr - hoy) * 16, c * 30000 * sup['mantiene'] / 1200, c * por) for x, c in (('Cinco', 5), ('Diez', 10))]
    for x, (nom, sub, mas, mes, inv) in zip(pg['renta']['tablas'][2][1:], op): h = hasta(hoy * 16 + mas, cr); es(caso, nom, x, [f'{nom} {sub}', '+' + f(mas), f((mes + inv / sup['vida'] / 12) / mas / 21, 2) + ' €', corto(h) if h else 'más de 6 años'])
print(f'{n} comprobaciones en {len(L)} combinaciones de filtros, {mal} mal'); raise SystemExit(1 if mal else 0)
