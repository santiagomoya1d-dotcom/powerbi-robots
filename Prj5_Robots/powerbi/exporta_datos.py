"""Pasa los resultados de la simulación (web/datos/panel.json, que sale de motor/) a los CSV que lee el modelo de Power BI.

Todo es ficticio: la nave, los pedidos y los robots salen de motor/. Los precios son supuestos, menos la hora de una persona (INE).
Uso:  python exporta_datos.py     → escribe Prj5_Robots/datos/*.csv
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PRJ = AQUI.parent
DATOS = PRJ / "datos"
TURNO = {"M": "Mañana", "T": "Tarde", "N": "Noche", "S": "Sábado", "R": "Sábado"}      # S y R: sábado por la mañana y por la tarde

# Lo que se pagó por la implantación: partida, presupuesto del estudio, gasto real y nota
INVERSION = [("20 robots", 600000, 600000, "Supuesto: 30.000 € cada uno"), ("Programa y conexión", 90000, 108000, "Dos meses más de lo previsto"),
             ("Cargadores y electricidad", 40000, 41500, ""), ("Nivelar y pintar el suelo", 25000, 37000, "Hubo que rellenar juntas"),
             ("Cámaras 3D con IA", 36000, 36000, "Ocho, instaladas para el estudio"), ("Formación del equipo", 15000, 13500, "")]
# Demanda: 5.500 pedidos por día laborable a comienzos de 2025, un 7 % más cada año, y lo que sube o baja cada mes
BASE_DIA, CRECE, FACTOR = 5500, 0.07, [1.03, 0.94, 0.96, 0.96, 0.98, 0.99, 1.0, 0.86, 0.99, 1.02, 1.13, 1.07]
COLUMNAS = {     # archivo: [(columna, tipo de Power Query, tipo TMDL, formato)]; lo usan también el modelo y las pruebas
    "turnos": [("Fecha", "date"), ("Periodo", "int"), ("Turno", "text"), ("Robots previstos", "int"), ("Robots en servicio", "int"), ("Pedidos", "int"), ("Horas activas", "num"),
               ("Kilómetros", "num"), ("Horas andando", "num"), ("Horas cogiendo", "num"), ("Horas de robot trabajando", "num"), ("Horas de robot esperando", "num"), ("Horas de robot atascado", "num")],
    "dias": [("Fecha", "date"), ("Periodo", "int"), ("Pedidos que entran", "int"), ("Pedidos que quedan", "int")],
    "estudio": [("Fecha", "date"), ("Periodo", "int"), ("Pedidos previstos", "int"), ("Turnos previstos", "int"), ("Robots", "int")],
    "robots": [("Periodo", "int"), ("Turno", "text"), ("Robot", "int"), ("Turnos previstos", "int"), ("Turnos en servicio", "int"), ("Pedidos", "num"),
               ("Horas trabajando", "num"), ("Horas esperando", "num"), ("Horas atascado", "num"), ("Kilómetros", "num")],
    "atascos": [("Periodo", "int"), ("Turno", "text"), ("Hora", "int"), ("Zona", "int"), ("Horas activas", "num"), ("Minutos parados", "num"), ("Atascos", "num"), ("Líneas", "num")],
    "curva": [("Robots", "int"), ("Pedidos por hora calculados", "num")],
    "opciones": [("Orden", "int"), ("Opción", "text"), ("Detalle", "text"), ("Tipo", "text"), ("Robots nuevos", "int"), ("Pedidos por hora calculados", "num"), ("Calculados hoy", "num")],
    "inversion": [("Orden", "int"), ("Partida", "text"), ("Presupuesto", "int"), ("Gastado", "int"), ("Nota", "text")],
    "demanda": [("Fecha", "date"), ("Meses", "int"), ("Pedidos al día", "num"), ("Campaña", "int")],
    "escena": [("Nave", "int"), ("Tipo", "int"), ("Número", "int"), ("Paso", "int"), ("Ruta", "text"), ("Base", "num")],
    "actividad": [("Nave", "int"), ("Segundo", "int"), ("Hora", "text"), ("Tipo", "int"), ("Qué", "text"), ("Detalle", "text")],
}


def periodo(f: str) -> int:
    return int(f[:4]) * 100 + int(f[5:7])


def mas_meses(k: int, ano=2026, mes=11) -> str:
    n = ano * 12 + mes - 1 + k
    return f"{n // 12}-{n % 12 + 1:02d}-01"


def tablas() -> dict[str, list[tuple]]:
    d = json.loads((PRJ / "web" / "datos" / "panel.json").read_text(encoding="utf-8"))
    tandas = d["caso"]["tandas"]
    en_sitio = lambda f: max([n for desde, n in tandas if desde <= f], default=0)
    calc = lambda r, p: next(o["x"] for o in d["opciones"] if o["robots"] == r and o["personas"] == p and not o["unico"])
    hoy = calc(20, 6)
    por_robot = sum(g for q, _, g, _ in INVERSION[:3]) / 20                      # cada robot nuevo, con su cargador y su parte del programa
    euros = lambda v: f"{v:,.0f}".replace(",", ".") + " €"
    sucesos = [(0 if k == "antes" else 1, s["s"], s["hora"], s["tipo"], s["que"], s["det"]) for k in ("antes", "ahora") for s in d["rep"][k]["sucesos"]]
    escena = [(f[0], f[1], f[2], f[3], f[4], None) for f in d["rep"]["filas"]]
    escena += [(1, 4, s["z"], 0, s["ruta"], s["base"]) for s in d["suelo"]]                                    # mancha de atascos de cada zona
    escena += [(n, 6, z, 0, "", None) for n in (0, 1) for z in range(6)]                                       # etiqueta de cada pasillo
    escena += [(1, 7, 0, 0, "", None)]                                                                         # robot destacado
    return {
        "turnos": [(t["f"], periodo(t["f"]), TURNO[t["t"]], t["previstos"], t["robots"], t["hechos"], t["act"], t["km"], t["and"], t["cog"], t["tr"], t["es"], t["at"]) for t in d["turnos"]],
        "dias": [(q["f"], periodo(q["f"]), q["entran"], q["quedan"]) for q in d["dias"]],
        "estudio": [(f, periodo(f), ped, tur, en_sitio(f)) for f, ped, tur in d["plan"]],
        "robots": [(periodo(r[0]), TURNO[r[1]], *r[2:]) for r in d["robots"]],
        "atascos": [(periodo(a[0]), TURNO[a[1]], a[2], a[3], *a[4:]) for a in d["atascos"]],
        "curva": list(enumerate(d["curva"])),
        "opciones": [(1, "Abrir una noche a la semana", "Seis personas, ocho horas", "Noche", 0, hoy, hoy), (2, "Una persona más por turno", "Siete en vez de seis, mañana y tarde", "Persona", 0, calc(20, 7), hoy),
                     (3, "Cinco robots más", f"{euros(5 * por_robot)} de inversión", "Robots", 5, calc(25, 6), hoy), (4, "Diez robots más", f"{euros(10 * por_robot)} de inversión", "Robots", 10, calc(30, 6), hoy)],
        "inversion": [(i + 1, *f) for i, f in enumerate(INVERSION)],
        "demanda": [(f := mas_meses(k), k, round(BASE_DIA * (1 + CRECE) ** (23 / 12) * FACTOR[int(f[5:7]) - 1], 6), int(f[5:7] in ("11", "12", "01"))) for k in range(1, 72)],
        "escena": escena,
        "actividad": sucesos,
    }


def escribe(datos: dict[str, list[tuple]]) -> None:
    DATOS.mkdir(exist_ok=True)
    for nombre, filas in datos.items():
        with open(DATOS / f"{nombre}.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow([c for c, _ in COLUMNAS[nombre]])
            w.writerows([["" if v is None else v for v in fila] for fila in filas])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    t = tablas()
    escribe(t)
    print(" · ".join(f"{n} {len(f)}" for n, f in t.items()), "·", sum(p.stat().st_size for p in DATOS.glob("*.csv")) // 1024, "KB")
