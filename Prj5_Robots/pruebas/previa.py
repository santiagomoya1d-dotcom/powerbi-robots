"""Vista previa del informe sin abrir Power BI: lee los archivos del .Report tal como están, consulta el modelo en el motor local
y dibuja cada página en HTML (ordenador y móvil).

    python pruebas/previa.py <carpeta de trabajo> [puerto]

Las tarjetas, la nave y la lista son las de verdad (el mismo HTML y la misma especificación de Vega). Las gráficas, las tablas y los
segmentadores nativos son una aproximación: sirven para ver que cada uno trae sus datos, sus colores y su sitio, no para afinar la letra.
"""
from __future__ import annotations

import html as H
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path.insert(0, str(AQUI.parent / "powerbi"))
import modelo                                                                       # noqa: E402

DEF = RAIZ / "Prj5_Robots.Report" / "definition"
TMP = Path(sys.argv[1])
PUERTO = sys.argv[2] if len(sys.argv) > 2 else "52901"
SALIDA = TMP / "previa"
lee = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))


# ------------------------------------------------------------------ de PBIR a DAX
def valor(l: str) -> str:
    return '"' + l[1:-1].replace("''", "'").replace('"', '""') + '"' if l.startswith("'") else re.sub(r"[LD]$", "", l)


def nombre(c: dict) -> tuple[str, str]:
    t = "Column" if "Column" in c else "Measure"
    return c[t]["Expression"]["SourceRef"].get("Entity") or c[t]["Expression"]["SourceRef"]["Source"], c[t]["Property"]


def treatas(f: dict) -> str | None:
    """Un filtro de Power BI (In o Comparison) como argumento de SUMMARIZECOLUMNS."""
    if not f:
        return None
    alias, c = {a["Name"]: a["Entity"] for a in f["From"]}, f["Where"][0]["Condition"]
    if "In" in c:
        t, p = nombre(c["In"]["Expressions"][0]); v = ", ".join(valor(x[0]["Literal"]["Value"]) for x in c["In"]["Values"])
    else:
        t, p = nombre(c["Comparison"]["Left"]); v = valor(c["Comparison"]["Right"]["Literal"]["Value"])
    return f"TREATAS ( {{ {v} }}, '{alias.get(t, t)}'[{p}] )"


def filtros_de(x):
    """Todos los filtros que hay dentro de un JSON."""
    if isinstance(x, dict):
        if "From" in x and "Where" in x:
            yield x
        for v in x.values():
            yield from filtros_de(v)
    elif isinstance(x, list):
        for v in x:
            yield from filtros_de(v)


def orden_de(tabla: str, campo: str) -> str | None:
    """La columna por la que se ordena otra (sortByColumn), según el TMDL."""
    t = (RAIZ / "Prj5_Robots.SemanticModel" / "definition" / "tables" / f"{tabla}.tmdl").read_text(encoding="utf-8")
    m = re.search(rf"^\tcolumn (?:'{re.escape(campo)}'|{re.escape(campo)})\r?\n(.*?)(?=^\tcolumn |^\tpartition |\Z)", t, re.M | re.S)
    s = m and re.search(r"sortByColumn: (?:'([^']+)'|(\S+))", m.group(1))
    return (s.group(1) or s.group(2)) if s else None


def medidas_de(v: dict) -> list[str]:
    """Las medidas de la consulta y las que se usan para títulos, colores y etiquetas."""
    return sorted({m for m in re.findall(r'"Measure": \{"Expression": \{"SourceRef": \{"Entity": "Medidas"\}\}, "Property": "([^"]+)"', json.dumps(v, ensure_ascii=False))})


def consultas(p: str, vs: dict, sin: set) -> list[dict]:
    mandos = {k: treatas(v["visual"]["objects"]["general"][0]["properties"].get("filter", {}).get("filter")) for k, v in vs.items() if v["visual"]["visualType"] in ("slicer", "advancedSlicerVisual")}
    sale = []
    for k, v in vs.items():
        q = v["visual"].get("query", {}).get("queryState", {})
        if not q:
            continue
        cols = [nombre(x["field"]) for r in q.values() for x in r["projections"] if "Column" in x["field"]]
        orden = {x: (x[0], o) for x in cols if (o := orden_de(*x))}                  # columna → la que la ordena
        cols += [o for o in dict.fromkeys(orden.values()) if o not in cols]
        por = [orden.get(x, x) for x in cols if x not in orden.values()]
        propios = [treatas(f["filter"]) for f in v.get("filterConfig", {}).get("filters", [])]
        otros = [f for m, f in mandos.items() if f and m != k and (m, k) not in sin]
        meds = medidas_de(v)
        if "Series" in q and "Y2" in q:                                             # las líneas no se parten por la leyenda de las columnas
            leyenda = nombre(q["Series"]["projections"][0]["field"])
            fuera = {leyenda, orden.get(leyenda)}
            sin_leyenda = [f"'{t}'[{c}]" for t, c in cols if (t, c) not in fuera]
            sale.append({"id": f"{p}|{k}|lineas", "query": "EVALUATE SUMMARIZECOLUMNS ( " + ", ".join([*sin_leyenda, *[treatas(f["filter"]) for f in v.get("filterConfig", {}).get("filters", [])], *[f for m, f in mandos.items() if f and (m, k) not in sin], *(f'"{m}", [{m}]' for m in meds)]) + " )"})
        arg = [*(f"'{t}'[{c}]" for t, c in cols), *propios, *otros, *(f'"{m}", [{m}]' for m in meds)]
        # como en Power BI: lo que sale en blanco en todas las medidas no aparece; los títulos y colores por medida no cuentan
        sale.append({"id": f"{p}|{k}", "query": f"EVALUATE SUMMARIZECOLUMNS ( {', '.join(arg)} )" + (f" ORDER BY {', '.join(chr(39) + t + chr(39) + '[' + c + ']' for t, c in por)}" if cols else "")})
        titulos = [m for g in ("title", "subTitle") for e in v["visual"]["visualContainerObjects"].get(g, []) for m in re.findall(r'"Property": "([^"]+)"', json.dumps(e, ensure_ascii=False))]
        for m in titulos:
            sale.append({"id": f"{p}|{k}|{m}", "query": f"EVALUATE SUMMARIZECOLUMNS ( {', '.join([*propios, *otros, chr(34) + m + chr(34) + ', [' + m + ']'])} )"})
        if k == "atascos" or k == "plazos":                                          # el total de la matriz
            c = [x for x in cols if x[0] == "Plazos"]
            sale.append({"id": f"{p}|{k}|total", "query": f"EVALUATE SUMMARIZECOLUMNS ( {', '.join([*(chr(39) + t + chr(39) + '[' + x + ']' for t, x in c), *propios, *otros, *(f'{chr(34)}{m}{chr(34)}, [{m}]' for m in meds)])} )"})
        if k == "partidas":
            sale.append({"id": f"{p}|{k}|total", "query": f"EVALUATE SUMMARIZECOLUMNS ( {', '.join([*propios, *otros, *(f'{chr(34)}{m}{chr(34)}, [{m}]' for m in meds)])} )"})
    return sale


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    SALIDA.mkdir(parents=True, exist_ok=True)
    base = TMP / "modelo_prueba" / "definition"
    modelo.escribe(base, prueba=True)
    P, Q = {}, []
    for p in lee(DEF / "pages" / "pages.json")["pageOrder"]:
        carpeta = DEF / "pages" / p
        vs = {f.parent.name: lee(f) for f in sorted((carpeta / "visuals").glob("*/visual.json"))}
        pj = lee(carpeta / "page.json")
        sin = {(i["source"], i["target"]) for i in pj["visualInteractions"]}
        P[p] = {"titulo": pj["displayName"], "visuales": vs, "movil": {f.parent.name: lee(f) for f in (carpeta / "visuals").glob("*/mobile.json")}}
        Q += consultas(p, vs, sin)
    # cada valor elegido en un segmentador, un marcador o un filtro tiene que existir en su columna
    todos = [(f"{p}/{k}", v) for p, d in P.items() for k, v in d["visuales"].items()] + [(f.name, lee(f)) for f in (DEF / "bookmarks").glob("*.bookmark.json")]
    elegidos = {}
    for sitio, j in todos:
        for f in filtros_de(j):
            elegidos.setdefault(treatas(f), [sitio, len(f["Where"][0]["Condition"]["In"]["Values"]) if "In" in f["Where"][0]["Condition"] else 1])
    for t, (sitio, _) in elegidos.items():
        c = re.search(r"\}, ('.*\]) \)$", t).group(1)
        Q.append({"id": f"valores|{t}", "query": f"EVALUATE ROW ( \"n\", COUNTROWS ( CALCULATETABLE ( VALUES ( {c} ), {t} ) ) )"})
    (TMP / "previa_q.json").write_text(json.dumps(Q, ensure_ascii=False), encoding="utf-8")
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(AQUI / "consulta_modelo.ps1"), "-Puerto", PUERTO, "-Modelo", str(base), "-Entrada", str(TMP / "previa_q.json"), "-Salida", str(TMP / "previa_r.json")], capture_output=True)
    print(r.stdout.decode("cp850", "replace").strip()[:2000], r.stderr.decode("cp850", "replace").strip()[:1500])
    R, mal = {}, 0
    for x in lee(TMP / "previa_r.json"):
        if x["error"]:
            mal += 1
            print("  ✗", x["id"], x["error"][:260])
        R[x["id"]] = [{re.sub(r"^.*\[|\]$", "", k): v for k, v in f.items()} for f in (x["rows"] or [])]
    for p, d in P.items():
        filas = {k: len(R.get(f"{p}|{k}", [])) for k in d["visuales"] if f"{p}|{k}" in R}
        vacios = [k for k, n in filas.items() if not n]
        print(f"  {p}: " + " · ".join(f"{k} {n}" for k, n in filas.items() if n > 1) + (f"  ← SIN FILAS: {vacios}" if vacios else ""))
    for t, (sitio, n) in elegidos.items():
        hay = R[f"valores|{t}"][0]["n"] or 0
        if hay != n:
            mal += 1
            print(f"  ✗ {sitio}: elige {n} valores y existen {hay}: {t}")
    print(f"  {len(elegidos)} selecciones distintas, todas con valores que existen" if not mal else "  hay selecciones que no existen")
    lentas = sorted(((x["ms"], x["id"]) for x in lee(TMP / "previa_r.json")), reverse=True)[:5]
    print("  las más lentas:", " · ".join(f"{i} {m} ms" for m, i in lentas))
    (SALIDA / "datos.json").write_text(json.dumps({"paginas": P, "respuestas": R}, ensure_ascii=False), encoding="utf-8")
    shutil.copyfile(AQUI.parent / "web" / "datos" / "vega.min.js", SALIDA / "vega.min.js")
    shutil.copyfile(AQUI / "previa.html", SALIDA / "previa.html")
    return mal


if __name__ == "__main__":
    sys.exit(main())
