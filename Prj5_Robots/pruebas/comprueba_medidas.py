"""Comprueba las medidas del informe con el motor de Power BI, sin abrir Desktop.

Carga la variante de prueba del modelo (los datos van dentro), pone los filtros de los diez casos leídos de la web
(web_leida.json) y compara lo que dice cada tarjeta, tabla y gráfica con lo que dice la web.
Antes hay que arrancar el motor:  arranca_motor.ps1 -Puerto 52901 -Carpeta <carpeta temporal>
Uso:  python comprueba_medidas.py <carpeta temporal> [puerto]
      python comprueba_medidas.py <carpeta temporal> <puerto> <base>   → el informe ya abierto en Desktop: solo pregunta, no carga nada
"""
from __future__ import annotations

import html as H
import json
import re
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "powerbi"))
import modelo  # noqa: E402
from medidas import MEDIDAS  # noqa: E402

TMP, PUERTO = Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "52901"
ABIERTO = sys.argv[3] if len(sys.argv) > 3 else None
CORTO = [m[:3] for m in modelo.MES]
TURNOS = {"M": "Mañana", "T": "Tarde", "N": "Noche", "S": "Sábado"}
nbsp = lambda t: re.sub(r"\s+", " ", t.replace("\xa0", " ").replace("\u202f", " ")).strip()


def nf(v, d=0):
    if v is None:
        return "–"
    v = 0 if abs(v) < 0.5 / 10 ** d else v
    e = f"{abs(v) + 1e-9:,.{d}f}".replace(",", "¿").replace(".", ",").replace("¿", ".")
    return ("−" if v < 0 else "") + e


# ------------------------------------------------------------------ filtros de cada caso
def filtros(c, *quita):
    f = []
    if "meses" not in quita:
        f.append("TREATAS ( { " + ", ".join(f'"{CORTO[int(m) - 1]}"' for m in c["meses"]) + " }, Calendario[Mes corto] )")
    if "turnos" not in quita and len(c["turnos"]) < 4:
        f.append("TREATAS ( { " + ", ".join(f'"{TURNOS[t]}"' for t in c["turnos"]) + " }, Turno[Turno] )")
    if "robot" not in quita and c["robot"]:
        f.append(f'TREATAS ( {{ "{c["robot"]:02d}" }}, Robot[Corto] )')
    s = c["sup"]
    for k, col in (("hora", "'Hora de una persona'[Euros por hora]"), ("mantiene", "Mantenimiento[Porcentaje al año]"), ("vida", "'Años de vida'[Años]"), ("crece", "Crecimiento[Crecimiento al año]")):
        if k in s:
            f.append(f"TREATAS ( {{ {s[k]} }}, {col} )")
    return f


def consulta(grupos, medidas, f):
    """La misma forma de consulta que lanza un visual: SUMMARIZECOLUMNS con los filtros puestos."""
    return "EVALUATE SUMMARIZECOLUMNS ( " + ", ".join([*grupos, *f, *(f'"m{i}", [{m}]' for i, m in enumerate(medidas))]) + " )"


CON = "TREATAS ( { 1 }, Calendario[Con robots] )"
TARJETAS = {
    "resumen": ["Pedidos por hora", "Pedidos por persona y hora", "Horas de persona", "Coste por pedido", "Inversión recuperada"],
    "robots": ["Pedidos por robot y hora", "Robots en servicio"],
    "horas": ["Horas de persona", "Horas ahorradas", "Horas trabajadas por los robots", "Kilómetros por persona y turno", "Pedidos servidos el mismo día"],
    "renta": ["Inversión", "Ahorro neto al mes", "Recuperado hasta noviembre", "Se recupera en", "Resultado a cinco años"]}
DEC = ["Decisión · Más robots", "Decisión · R-07", "Decisión · La noche"]
MES = ["Calendario[Mes corto]", "Calendario[Número de mes]"]


def preguntas(caso, c):
    f, p = filtros(c), {}
    for pag, l in TARJETAS.items():
        p[f"{pag}.kpis"] = consulta([], [f"Tarjeta · {t}" for t in l], [*f, CON] if pag != "renta" else filtros(c, "meses", "turnos", "robot"))
    p["dec"] = consulta([], DEC, [*filtros(c, "robot"), CON])
    p["ficha"] = consulta([], ["Ficha del robot", "Qué ha cambiado en la hora", "Frase de la comparación", "Periodo corto", "Turnos y robot elegidos"], [*f, CON])
    p["comparativa"] = consulta(["Comparativa[Orden]", "Comparativa[Indicador]"], ["Según el estudio", "Lo que ha pasado", "Diferencia", "Color de la diferencia"], [*filtros(c, "robot"), CON])
    sm = filtros(c, "meses", "robot")
    p["g1"] = consulta(MES, ["Pedidos por hora 2026", "Pedidos por hora 2025", "Etiqueta del ritmo 2026"], sm)
    p["g2"] = consulta([*MES, "Turno[Turno]"], ["Horas de persona 2026"], sm)
    p["g2b"] = consulta(MES, ["Horas de persona 2025"], sm)
    p["g3"] = consulta(MES, ["Personas", "Robots", "Coste por pedido 2025", "Coste por pedido 2026"], sm)
    dinero = filtros(c, "meses", "turnos", "robot")
    p["d1"] = consulta(["Caja[Mes]", "Caja[Fecha]"], ["Real", "Previsión", "Dinero según el estudio", "Hitos del dinero", "Etiqueta de los hitos", "Etiqueta del estudio"], dinero)
    p["d2"] = consulta(["Curva[Robots]"], ["Calculado por el estudio", "Medido con 20 robots", "Etiqueta de lo medido"], dinero)
    p["r1"] = consulta(["Robot[Corto]", "Robot[Robot]"], ["Horas trabajando", "Horas esperando", "Horas atascado", "Horas averiado"], [*filtros(c, "robot"), CON])
    p["mat"] = consulta(["Pasillo[Pasillo]", "Pasillo[Zona]", "Hora[Hora]", "Hora[Orden]"], ["Minutos parados por hora", "Color del atasco", "Color de la letra del atasco"], [*filtros(c, "robot"), CON, "TREATAS ( { 1 }, Pasillo[Es pasillo] )"])
    p["reparto"] = consulta([], ["Minutos trabajando", "Minutos esperando", "Minutos atascado"], [*f, CON])
    p["hora"] = consulta(["Calendario[Año]"], ["Minutos andando", "Minutos cogiendo artículos", "Minutos en el puesto o esperando"], [*filtros(c, "robot"), CON])
    p["h1"] = consulta(["Calendario[Periodo]", "Turno[Turno]"], ["Horas de persona"], sm)
    p["h1b"] = consulta(["Calendario[Periodo]"], ["Horas que habrían hecho falta", "Etiqueta de robots que llegan"], sm)
    p["h2"] = consulta(["Turno[Turno]", "Turno[Orden]"], ["Pedidos por persona y hora 2026", "Pedidos por persona y hora 2025"], [*filtros(c, "robot"), CON])
    p["h3"] = consulta(MES, ["Servidos el mismo día 2026", "Servidos el mismo día 2025"], sm)
    p["h4"] = consulta(MES, ["Horas ahorradas"], [*filtros(c, "meses", "robot"), "TREATAS ( { 2026 }, Calendario[Año] )"])
    p["inversion"] = consulta(["'Inversión'[Orden]", "'Inversión'[Partida]"], ["Presupuesto", "Gastado", "Diferencia con el presupuesto"], dinero)
    p["plazos"] = consulta(["Conceptos[Orden]", "Conceptos[Concepto]", "Plazos[Meses]"], ["Resultado por plazo"], dinero)
    p["plazos_total"] = consulta(["Plazos[Meses]"], ["Resultado por plazo", "Color del resultado"], dinero)
    p["opciones"] = consulta(["Opciones[Orden]", "Opciones[Opción]", "Opciones[Detalle]"], ["Pedidos de más al día", "Coste de cada pedido de más", "Aguanta hasta", "Color del coste"], dinero)
    p["titulo"] = consulta([], ["Título de las opciones", "Supuestos elegidos"], dinero)
    p["escena"] = consulta(["Escena[Nave]", "Escena[Tipo]", "Escena[Número]", "Escena[Paso]", "Escena[Ruta]"], ["Valor en la escena"], f)
    return p


# ------------------------------------------------------------------ leer lo que pinta una tarjeta
def texto(t):
    return nbsp(H.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(style|svg).*?</\1>", "", t, flags=re.S))))


def tarjeta(t):
    t = re.sub(r"<(style|svg).*?</\1>", "", t, flags=re.S)
    titulo = re.search(r"<div class='t'>(.*?)</div>", t).group(1)
    v = re.search(r"<div class='v'><b>(.*?)</b>(.*?)</div></div>(.*)$", t, re.S)
    return [nbsp(titulo), nbsp(re.sub(r"<[^>]+>", "", v.group(1))), texto(v.group(2)), texto(v.group(3))]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    casos = json.loads((AQUI / "web_leida.json").read_text(encoding="utf-8"))
    base = TMP / "modelo_prueba" / "definition"
    if not ABIERTO:
        modelo.escribe(base, prueba=True)
    todas = [{"id": f"{n}|{k}", "query": q} for n, c in casos.items() for k, q in preguntas(n, c).items()]
    todas += [{"id": f"solo|{m.nombre}", "query": f'EVALUATE ROW ( "v", [{m.nombre}] )'} for m in MEDIDAS]                   # cada medida, sin ningún filtro
    dos_vias = {"menu": ["TREATAS ( { 5 }, Robot[Robot] )"], "nave": ["TREATAS ( { 0 }, Escena[Tipo] )", "TREATAS ( { 1 }, Escena[Nave] )", "TREATAS ( { 5 }, Escena[Número] )"]}
    en_robots = ["Tarjeta · Pedidos por robot y hora", "Tarjeta · Robots en servicio", "Minutos trabajando", "Minutos esperando", "Minutos atascado", "Título de la hora del robot", "Ficha del robot", "Cabecera · Robots"]
    todas += [{"id": f"dos vías|{v}", "query": consulta([], en_robots, [*f, CON, "TREATAS ( { \"ago\", \"sep\" }, Calendario[Mes corto] )"])} for v, f in dos_vias.items()]
    (TMP / "preguntas.json").write_text(json.dumps(todas, ensure_ascii=False), encoding="utf-8")
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(AQUI / "consulta_modelo.ps1"), "-Puerto", PUERTO, *(["-Base", ABIERTO] if ABIERTO else ["-Modelo", str(base)]), "-Entrada", str(TMP / "preguntas.json"), "-Salida", str(TMP / "respuestas.json")], capture_output=True)
    print(r.stdout.decode("cp850", "replace").strip()[:3000], r.stderr.decode("cp850", "replace").strip()[:1500])
    R = {}
    fallos = []
    lento = []
    for x in json.loads((TMP / "respuestas.json").read_text(encoding="utf-8")):
        if x["error"]:
            fallos.append(f"{x['id']}: {x['error'][:300]}")
        R[x["id"]] = [{re.sub(r"^.*\[|\]$", "", k): v for k, v in f.items()} for f in (x["rows"] or [])]
        lento.append((x["ms"], x["id"]))
    n = 0

    def mira(sitio, a, b):
        nonlocal n
        n += 1
        if a != b:
            fallos.append(f"{sitio}: informe «{a}» · web «{b}»")

    if R.get("dos vías|menu"):
        for k, v in R["dos vías|menu"][0].items():
            mira(f"tocar el R-05 en la nave · {k}", R["dos vías|nave"][0].get(k), v)
    for caso, c in casos.items():
        r_ = lambda k: R.get(f"{caso}|{k}", [])
        P = c["pag"]
        # tarjetas de cifras
        for pag, l in TARJETAS.items():
            fila = (r_(f"{pag}.kpis") or [{}])[0]
            for i, t in enumerate(l):
                maq = [nbsp(x) for x in P[pag]["kpis"][i]]
                inf = tarjeta(fila.get(f"m{i}") or "<div class='t'></div><div class='v'><b></b></div></div>")
                maq[1], inf[1] = maq[1].replace(" ", ""), inf[1].replace(" ", "")
                if maq[1].startswith("–") or inf[1].startswith("–"):                  # sin dato, la web quita la unidad y el informe la deja
                    maq[1], inf[1] = maq[1][0], inf[1][0]
                for q, a, b in zip(("título", "valor", "cambio", "pie"), inf, maq):
                    mira(f"{caso} · {pag} · {t} · {q}", a, b)
        # decisiones, ficha del robot y textos
        d = r_("dec")[0]
        for i, m in enumerate(P["resumen"]["dec"]):
            mira(f"{caso} · decisión {i + 1}", texto(d[f"m{i}"]), nbsp(m))
        f0 = r_("ficha")[0]
        ficha = texto(f0["m0"])
        for x in [*P["robots"]["ficha"], *(q for q in P["robots"]["frases"] if not q.startswith("Sin turnos"))]:
            n += 1
            if nbsp(x) not in ficha:
                fallos.append(f"{caso} · ficha del robot: falta «{nbsp(x)}» en «{ficha}»")
        for x in P["horas"]["ficha"]:
            n += 1
            if nbsp(x) not in texto(f0["m1"]):
                fallos.append(f"{caso} · hora de una persona: falta «{nbsp(x)}» en «{texto(f0['m1'])}»")
        # tablas
        filas = {int(x["Orden"]): x for x in r_("comparativa")}
        for i, m in enumerate(P["resumen"]["tablas"][0][1:]):
            x = filas[i + 1]
            for a, b in zip((x["Indicador"], x["m0"], x["m1"], x["m2"]), m):
                mira(f"{caso} · comparativa · {m[0]}", nbsp(a or ""), nbsp(b))
        inv, pla, opc = P["renta"]["tablas"]
        sg = lambda v: "0" if not v else ("+" if v > 0 else "") + nf(v)
        for x, m in zip(sorted(r_("inversion"), key=lambda q: q["Orden"]), inv[1:]):
            for a, b in zip((x["Partida"], nf(x["m0"]), nf(x["m1"]), sg(x["m2"])), m):
                mira(f"{caso} · inversión · {m[0]}", a, nbsp(b))
        pl = {(int(x["Orden"]), int(x["Meses"])): x["m0"] for x in r_("plazos")} | {(4, int(x["Meses"])): x["m0"] for x in r_("plazos_total")}
        for x in r_("plazos_total"):
            mira(f"{caso} · plazos · color {x['Meses']}", x["m1"], "#A3261D" if x["m0"] < 0 else "#00684F")
        for i, m in enumerate(pla[1:]):
            for j, me in enumerate((12, 36, 60)):
                v = pl[(i + 1, me)]
                mira(f"{caso} · plazos · {m[0]} · {me}", nf(v) if i < 3 else sg(v), nbsp(m[j + 1]))
        for x, m in zip(sorted(r_("opciones"), key=lambda q: q["Orden"]), opc[1:]):
            for a, b in zip((f"{x['Opción']} {x['Detalle']}", sg(x["m0"]), nf(x["m1"], 2) + " €", x["m2"]), m):
                mira(f"{caso} · opciones · {m[0][:20]}", nbsp(a), nbsp(b))
        mira(f"{caso} · subtítulo de las opciones", r_("titulo")[0]["m0"].lower(), nbsp(P["renta"]["sub"][-1]).lower())
        # gráficas: cada ficha de la web es «categoría|serie: valor|…»
        def fichas(pag, g, lineas):
            for t in P[pag]["tips"].get(g, []):
                k, *l = t.split("|")
                esperado = [nbsp(x) for x in l if not x.startswith(("Total", "Sin turnos"))]
                mira(f"{caso} · {g} · {k}", [nbsp(x) for x in lineas(k)], esperado)
        por = lambda k, q="Número de mes": {int(x[q]): x for x in r_(k)}
        nm = lambda k: modelo.MES.index(k.split(" ")[0]) + 1
        g1 = por("g1")
        fichas("resumen", "g1", lambda k: [f"{a}: {nf(v)}" for a, v in (("2026", g1.get(nm(k), {}).get("m0")), ("2025", g1.get(nm(k), {}).get("m1"))) if v is not None])
        g2, g2b = {(int(x["Número de mes"]), x["Turno"]): x["m0"] for x in r_("g2")}, por("g2b")
        fichas("resumen", "g2", lambda k: [*(f"{t}: {nf(g2[(nm(k), t)])} h" for t in TURNOS.values() if g2.get((nm(k), t))), f"2025: {nf((g2b.get(nm(k)) or {}).get('m0') or 0)} h"])
        g3 = por("g3")
        fichas("resumen", "g3", lambda k: [f"{a}: {nf(v, 2)} €" for a, v in (("Personas", g3.get(nm(k), {}).get("m0")), ("Robots", g3.get(nm(k), {}).get("m1")), ("2025", g3.get(nm(k), {}).get("m2"))) if v])
        d1 = {x["Fecha"][:7]: x for x in r_("d1")}

        def dinero(k):
            x = d1["2026-02" if k == "Al empezar" else f"{k[-4:]}-{nm(k):02d}"]
            return [f"Real: {nf(x['m0'])} €" if x["m0"] is not None else f"Previsión: {nf(x['m1'])} €", f"Estudio: {nf(x['m2'])} €"]
        fichas("renta", "d1", dinero)
        d2 = {int(x["Robots"]): x for x in r_("d2")}
        fichas("renta", "d2", lambda k: [f"Estudio: {nf(d2[int(k.split()[0])]['m0'])} pedidos por hora", *([f"Medido: {nf(d2[20]['m1'])}"] if k == "20 robots" else [])])
        r1 = {f"R-{x['Corto']}": x for x in r_("r1")}
        fichas("robots", "r1", lambda k: [f"{a}: {nf(r1[k][m])} h" for a, m in (("Trabajando", "m0"), ("Esperando a una persona", "m1"), ("Atascado", "m2"), ("Averiado", "m3")) if r1.get(k, {}).get(m)])
        ma = {(x["Pasillo"], int(x["Hora"])): x for x in r_("mat")}
        vistos = 0
        for t in P["robots"]["mat"]:
            q = re.match(r"Pasillo (\w), de (\d+) a \d+\|(.+?) minutos", t)
            vistos += 1
            mira(f"{caso} · atascos · {q.group(1)} {q.group(2)}", nf((ma.get((q.group(1), int(q.group(2)))) or {}).get("m0")), q.group(3))
        mira(f"{caso} · atascos · celdas", len(ma), vistos)
        rep = P["robots"]["reparto"]
        if rep:
            x = r_("reparto")[0]
            mira(f"{caso} · hora del robot", [nf(x[m], 1) for m in ("m0", "m1", "m2") if (x[m] or 0) > 0.05], [t.split("|")[1].split(" ")[0] for t in rep])
        ho = {int(x["Año"]): x for x in r_("hora")}
        mira(f"{caso} · hora de la persona", [nf(ho[a][m], 1) for a in (2025, 2026) if a in ho for m in ("m0", "m1", "m2") if (ho[a][m] or 0) > 0.05], [t.split("|")[1].split(" ")[0] for t in P["horas"]["reparto"]])
        h1, h1b = {(int(x["Periodo"]), x["Turno"]): x["m0"] for x in r_("h1")}, por("h1b", "Periodo")
        pe = lambda k: int(k[-4:]) * 100 + nm(k)
        fichas("horas", "h1", lambda k: [*(f"{t}: {nf(h1[(pe(k), t)])} h" for t in TURNOS.values() if h1.get((pe(k), t))), *([f"Horas que habrían hecho falta sin robots: {nf(h1b[pe(k)]['m0'])} h"] if h1b.get(pe(k), {}).get("m0") else [])])
        h2 = {x["Turno"]: x for x in r_("h2")}
        fichas("horas", "h2", lambda k: [f"{a}: {nf(v) if v else 'sin turnos'}" for a, v in (("2026", h2.get(k, {}).get("m0")), ("2025", h2.get(k, {}).get("m1")))])
        h3 = por("h3")
        fichas("horas", "h3", lambda k: [f"{a}: {nf(100 * v)} %" for a, v in (("2026", h3[nm(k)]["m0"]), ("2025", h3[nm(k)]["m1"])) if v is not None])
        h4, hora = por("h4"), c["sup"].get("hora", 26.42)
        fichas("horas", "h4", lambda k: [f"Horas ahorradas: {nf(h4[nm(k)]['m0'])} h, {nf(h4[nm(k)]['m0'] * hora)} €"] if h4[nm(k)]["m0"] else [])
    print(f"{n} comprobaciones, {len(fallos)} mal")
    for f in fallos[:60]:
        print("  MAL", f)
    lento.sort(reverse=True)
    print("las más lentas:", " · ".join(f"{i} {m} ms" for m, i in lento[:6]))
    return len(fallos)


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
