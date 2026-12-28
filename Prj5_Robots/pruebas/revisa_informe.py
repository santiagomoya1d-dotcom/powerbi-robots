"""Revisa los archivos del informe sin abrir Power BI ni salir a internet.

    python pruebas/revisa_informe.py <carpeta con pbir_schemas.json y tema.json, sacados del propio Desktop>

  1. Cada JSON cumple su esquema.                          4. Los campos de cada visual existen en el modelo.
  2. Cada propiedad existe y su valor es del tipo debido.  5. Botones, marcadores e interacciones apuntan a algo que existe.
  3. Los selectores señalan campos del propio visual.      6. Nada se sale de la página ni, en el móvil, pisa a otro sin querer.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from jsonschema import Draft7Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT7

RAIZ = Path(__file__).resolve().parents[2]
INFORME, MODELO = RAIZ / "Prj5_Robots.Report", RAIZ / "Prj5_Robots.SemanticModel" / "definition"
DEF = INFORME / "definition"
FUENTE = Path(sys.argv[1])
fallos, n = [], 0
lee = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))


def mira(bien, sitio, que):
    global n
    n += 1
    if not bien:
        fallos.append(f"{sitio}: {que}")


# ------------------------------------------------------------------ 1 · esquemas
def esquemas():
    S = lee(FUENTE / "pbir_schemas.json")
    reg = Registry().with_resources([(k, Resource(contents=v, specification=DRAFT7)) for k, v in S.items()])
    v_de = lambda u: tuple(int(x) for x in re.search(r"/(\d+)\.(\d+)\.(\d+)/schema\.json$", u).groups())
    sin = set()
    for f in sorted(DEF.rglob("*.json")):
        j = lee(f)
        u = j["$schema"]
        base = re.sub(r"/\d+\.\d+\.\d+/schema\.json$", "/", u)
        iguales = sorted((k for k in S if k.startswith(base) and v_de(k)[0] == v_de(u)[0]), key=v_de)
        if not iguales:
            sin.add(u)
            continue
        for e in Draft7Validator(S[iguales[-1]], registry=reg).iter_errors(j):
            if list(e.path) != ["$schema"]:
                hondo = min(e.context, key=lambda c: -len(c.path), default=e) if e.context else e
                mira(False, f.relative_to(DEF), f"{'/'.join(map(str, e.absolute_path))}: {hondo.message[:220]}")
        mira(True, f, "")
    if sin:
        print("sin esquema en este PC:", sorted(sin))


# ------------------------------------------------------------------ 2 · propiedades y tipos, según el catálogo de temas de Desktop
T = lee(FUENTE / "tema.json")
D, V = T["definitions"], T["properties"]["visualStyles"]["properties"]
PROPIAS = {"syncGroup"}                       # no están en el catálogo de temas pero las guarda Desktop
FUERA = {("general", "filter"), ("general", "keepLayerOrder"), ("general", "altText"), ("general", "paragraphs"), ("visualLink", "bookmark"), ("visualLink", "navigationSection"), ("visualLink", "type"), ("visualLink", "show"), ("visualLink", "tooltip")}


def res(o):
    while isinstance(o, dict) and "$ref" in o:
        o = D[o["$ref"].split("/")[-1]]
    return o


def grupos(tipo):
    """Los grupos de propiedades de un tipo de visual; con None, los que tienen todos (fondo, borde, título…)."""
    o, L = res(V[tipo]) if tipo else D["commonCards"], {}
    q = o["properties"].get("*") if tipo and "*" in o.get("properties", {}) else o

    def rec(x):
        x = res(x)
        for y in x.get("allOf", []):
            rec(y)
        L.update(x.get("properties", {}))
    rec(q)
    return L


def props(grupo):
    it, P = res(grupo), {}

    def rec(x):
        x = res(x)
        for y in x.get("allOf", []) + x.get("oneOf", []) + x.get("anyOf", []):
            rec(y)
        P.update(x.get("properties", {}))
    rec(it.get("items", it))
    return P


def admite(p, v):
    """¿Vale este valor para esta propiedad del catálogo?"""
    q = res(p)
    if not isinstance(v, dict) or "solid" in v:
        return True
    lit = v.get("expr", {}).get("Literal", {}).get("Value")
    if lit is None:
        return True                          # sale de una medida
    ops = q.get("oneOf") or q.get("anyOf") or []
    if "enum" in q or (ops and all("const" in x for x in ops)):
        vale = [str(x) for x in q.get("enum", [])] + [str(x["const"]) for x in ops if "const" in x]
        return lit.strip("'") in vale or re.sub(r"[LD]$", "", lit) in vale
    t = q.get("type")
    if t == "boolean":
        return lit in ("true", "false")
    if t in ("number", "integer"):
        num = re.fullmatch(r"-?[\d.]+[LD]", lit)
        if not num:
            return False
        x = float(lit[:-1])
        return q.get("minimum", x) <= x <= q.get("maximum", x)
    if t == "string":
        return lit.startswith("'")
    return True


def propiedades(nombre, cuerpo, tipo, parte):
    if parte == "objects" and tipo not in V:
        return                               # visual de AppSource: se compara con los informes ya probados
    L = grupos(tipo) if tipo in V else {}
    L = {**L, **grupos(None)} if parte == "visualContainerObjects" else L
    for g, entradas in cuerpo.items():
        if g not in L:
            mira((g, "") in FUERA or g in ("general", "visualLink", "merge"), nombre, f"{tipo}: no existe el grupo «{g}»")
            continue
        P = props(L[g])
        for e in entradas:
            for p, v in e.get("properties", {}).items():
                if (g, p) in FUERA:
                    continue
                mira(p in P, nombre, f"{tipo}.{g}: no existe «{p}»")
                if p in P:
                    mira(admite(P[p], v), nombre, f"{tipo}.{g}.{p}: no admite {json.dumps(v, ensure_ascii=False)[:90]}")


# ------------------------------------------------------------------ 3 y 4 · campos
def modelo():
    campos = set()
    for f in (MODELO / "tables").glob("*.tmdl"):
        t = f.read_text(encoding="utf-8")
        tabla = re.search(r"^table (?:'((?:[^']|'')+)'|(\S+))", t, re.M)
        tabla = (tabla.group(1) or tabla.group(2)).replace("''", "'")
        for m in re.finditer(r"^\t(?:column|measure) (?:'((?:[^']|'')+)'|([^\s=]+))", t, re.M):
            campos.add((tabla, (m.group(1) or m.group(2)).replace("''", "'")))
    return campos


def campos_de(x, alias=None):
    """Todos los (tabla, campo) que aparecen dentro de un JSON."""
    alias = dict(alias or {})
    if isinstance(x, dict):
        if isinstance(x.get("From"), list):
            alias.update({a["Name"]: a["Entity"] for a in x["From"]})
        for k in ("Column", "Measure"):
            if k in x and isinstance(x[k], dict) and "Property" in x[k]:
                s = x[k]["Expression"]["SourceRef"]
                yield (s.get("Entity") or alias.get(s.get("Source")), x[k]["Property"])
        for v in x.values():
            yield from campos_de(v, alias)
    elif isinstance(x, list):
        for v in x:
            yield from campos_de(v, alias)


def selectores(x):
    if isinstance(x, dict):
        if "selector" in x:
            yield x["selector"]
        for v in x.values():
            yield from selectores(v)
    elif isinstance(x, list):
        for v in x:
            yield from selectores(v)


# ------------------------------------------------------------------ 5 y 6 · enlaces y sitio
SOLAPA = {"datosAbre": {"cabecera"}, "verFiltros": {"cabecera"}}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    esquemas()
    M = modelo()
    paginas = lee(DEF / "pages" / "pages.json")["pageOrder"]
    marcas = {x["name"]: lee(DEF / "bookmarks" / f"{x['name']}.bookmark.json") for x in lee(DEF / "bookmarks" / "bookmarks.json")["items"]}
    for p in paginas:
        pj = lee(DEF / "pages" / p / "page.json")
        vs = {f.parent.name: lee(f) for f in sorted((DEF / "pages" / p / "visuals").glob("*/visual.json"))}
        mov = {f.parent.name: lee(f) for f in sorted((DEF / "pages" / p / "visuals").glob("*/mobile.json"))}
        for i in pj["visualInteractions"]:
            mira(i["source"] in vs and i["target"] in vs, p, f"interacción sin visual: {i}")
        for k, v in vs.items():
            s, c, q = f"{p}/{k}", v["visual"], v["position"]
            tipo = c["visualType"]
            mira(v["name"] == k, s, "la carpeta no se llama como el visual")
            propiedades(s, c["objects"], tipo, "objects")
            propiedades(s, c["visualContainerObjects"], tipo, "visualContainerObjects")
            for t in campos_de(v):
                mira(t in M, s, f"el modelo no tiene {t}")
            suyos = {x["queryRef"] for r in c.get("query", {}).get("queryState", {}).values() for x in r["projections"]}
            for sel in [*selectores(c["objects"]), *(selectores(mov[k]) if k in mov else [])]:
                if "metadata" in sel:
                    mira(sel["metadata"] in suyos, s, f"selector de un campo que no lleva: {sel['metadata']}")
            if k in mov:
                propiedades(f"{s} (móvil)", mov[k].get("objects", {}), tipo, "objects")
                propiedades(f"{s} (móvil)", mov[k].get("visualContainerObjects", {}), tipo, "visualContainerObjects")
            for e in c["visualContainerObjects"].get("visualLink", []):
                t = {a: b["expr"]["Literal"]["Value"].strip("'") for a, b in e["properties"].items()}
                mira(t["navigationSection"] in paginas if t["type"] == "PageNavigation" else t["bookmark"] in marcas, s, f"enlace roto: {t}")
            mira(q["x"] >= 0 and q["y"] >= 0 and q["x"] + q["width"] <= pj["width"] + 0.5 and q["y"] + q["height"] <= pj["height"] + 0.5, s, f"se sale de la página: {q}")
            if tipo.startswith(("htmlContent", "deneb")) or "Chart" in tipo or tipo in ("tableEx", "pivotTable"):
                mira(bool(c["visualContainerObjects"]["general"][0]["properties"].get("altText")), s, "sin texto alternativo")
        # solapes: en el ordenador y en el móvil, solo lo que se ve al abrir
        for nombre, sitio in (("ordenador", {k: v["position"] for k, v in vs.items()}), ("móvil", {k: v["position"] for k, v in mov.items()})):
            abierto = {k: q for k, q in sitio.items() if not vs[k].get("isHidden")}
            solidos = [k for k in abierto if vs[k]["visual"]["visualType"] != "actionButton"]
            for i, a in enumerate(solidos):
                for b in solidos[i + 1:]:
                    A, B = abierto[a], abierto[b]
                    pisa = min(A["x"] + A["width"], B["x"] + B["width"]) - max(A["x"], B["x"]) > 0.5 and min(A["y"] + A["height"], B["y"] + B["height"]) - max(A["y"], B["y"]) > 0.5
                    mira(not pisa or {a, b} & {"decidir"}, f"{p} ({nombre})", f"«{a}» y «{b}» se pisan")
            if nombre == "móvil" and sitio:
                for k, q in sitio.items():
                    mira(q["x"] >= 0 and q["x"] + q["width"] <= 324, f"{p}/{k} (móvil)", f"se sale: {q}")
                print(f"  {p}: {len(vs)} objetos, {len(mov)} en el móvil, alto en el móvil {max(q['y'] + q['height'] for q in abierto.values()):.0f}")
        faltan = [k for k, v in vs.items() if k not in mov and not v.get("isHidden") and v["visual"]["visualType"] != "actionButton"]
        mira(not faltan, f"{p} (móvil)", f"no salen: {faltan}")
    for k, b in marcas.items():
        (p, est), = b["explorationState"]["sections"].items()
        vs = {f.parent.name for f in (DEF / "pages" / p / "visuals").glob("*/visual.json")}
        mira(p in paginas and set(est["visualContainers"]) <= vs and set(b["options"]["targetVisualNames"]) == set(est["visualContainers"]), f"marcador {k}", "apunta a algo que no existe")
        for t in campos_de(b):
            mira(t in M, f"marcador {k}", f"el modelo no tiene {t}")
    tema = lee(INFORME / "StaticResources" / "RegisteredResources" / "TemaRobots.json")
    for e in Draft7Validator(T).iter_errors(tema):
        mira(False, "tema", f"{'/'.join(map(str, e.absolute_path))}: {e.message[:200]}")
    vistos = {}
    for f in fallos:
        clave = re.sub(r"^[^:]+: ", "", f)
        vistos.setdefault(clave, []).append(f.split(":")[0])
    for k, l in vistos.items():
        print(f"  ✗ {k}  ← {len(l)}: {', '.join(l[:4])}")
    print(f"{n} comprobaciones, {len(fallos)} mal")
    return bool(fallos)


if __name__ == "__main__":
    sys.exit(main())
