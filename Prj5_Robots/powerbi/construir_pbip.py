"""Construye el proyecto de Power BI (PBIP) entero: modelo, páginas, marcadores, tema y diseño de móvil.

    python powerbi/construir_pbip.py

Con Power BI Desktop cerrado: si está abierto y se guarda, pisa estos archivos.
  modelo.py   tablas, relaciones y parámetro con la carpeta de los CSV      medidas.py        medidas y tarjetas
  paginas.py  qué hay en cada página, el menú y el diseño de móvil          piezas.py         cómo se escribe cada objeto visual
  escena_vega.py  la nave                                                   actividad_vega.py la lista de lo que va pasando
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import modelo
import paginas as pg
from modelo import escribir, escribir_json, guid
from piezas import DENEB, ESQ, HTML, O, P, en, igual

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
NOMBRE = modelo.NOMBRE
INFORME, MODELO = RAIZ / f"{NOMBRE}.Report", RAIZ / f"{NOMBRE}.SemanticModel"
TEMA, TEMA_BASE = "TemaRobots.json", "Fluent2-CY26SU09"
INICIO = f"{ESQ}/item/report/definition"


# ------------------------------------------------------------------ marcadores
def marcador(nombre: str, titulo: str, pagina: str, visuales: dict, **opciones) -> dict:
    """Solo toca los objetos que lleva dentro."""
    return {"$schema": f"{INICIO}/bookmark/2.1.0/schema.json", "displayName": titulo, "name": nombre,
            "options": {"applyOnlyToTargetVisuals": True, "targetVisualNames": list(visuales), **opciones},
            "explorationState": {"version": "1.0", "activeSection": pagina, "sections": {pagina: {"visualContainers": visuales}}}}


def abre_y_cierra(pagina: str, titulo: str, filtros: list[dict], datos: list[dict]) -> list[dict]:
    """Tres marcadores que solo enseñan u ocultan: el menú de filtros, el panel de datos o ninguno."""
    def estado(ver: list[dict]) -> dict:
        nombres = {v["name"] for v in ver}
        return {v["name"]: {"singleVisual": {"visualType": v["visual"]["visualType"], "objects": {}, **({} if v["name"] in nombres else {"display": {"mode": "hidden"}})}} for v in [*filtros, *datos]}
    return [marcador(f"{pagina}{n}", f"{titulo} · {t}", pagina, estado(ver), suppressData=True) for n, t, ver in (("Filtros", "abrir el menú", filtros), ("Datos", "de dónde salen los datos", datos), ("Cerrar", "cerrar", []))]


def elige(tipo: str, filtro: dict | None, **mas) -> dict:
    """Un segmentador con esta selección; sin filtro, vacío."""
    objetos = {"merge": {"general": [{"properties": {"filter": {"filter": filtro}}}], **mas}} if filtro else {}
    return {"singleVisual": {"visualType": tipo, "objects": objetos}}


def marcadores(todas: list) -> list[dict]:
    boton = "advancedSlicerVisual"
    meses = lambda l: elige(boton, en("Calendario", "Mes corto", l))
    sale = []
    for p, t, _, filtros, datos, _ in todas:
        sale += abre_y_cierra(p, t, filtros, datos)
        if p != "rentabilidad":
            limpio = {"mes": meses(pg.CON20), "turno": elige(boton, None), **({"pasillo": elige(boton, None), "robot": elige(boton, None)} if p == "robots" else {})}
            sale += [marcador(f"{p}Con20", f"{t} · con los 20 robots", p, {"mes": meses(pg.CON20)}, suppressDisplay=True), marcador(f"{p}Desde", f"{t} · desde el primero", p, {"mes": meses(pg.DESDE)}, suppressDisplay=True),
                     marcador(f"{p}Quitar", f"{t} · quitar los filtros", p, limpio, suppressDisplay=True)]
    partida = {n: elige("slicer", igual(c["Column"]["Expression"]["SourceRef"]["Entity"], c["Column"]["Property"], v), data=[O(P(numericStart=float(v)))]) for n, _, c, v, _ in pg.SUPUESTOS}
    sale += [marcador("rentabilidadPartida", "Rentabilidad · volver a los de partida", "rentabilidad", partida, suppressDisplay=True),
             marcador("verR07", "Robots · ver el R-07", "robots", {"robot": elige(boton, en("Robot", "Corto", ["07"]))}, suppressDisplay=True)]
    return sale


# ------------------------------------------------------------------ informe
def construir_informe() -> dict:
    shutil.rmtree(INFORME / "definition", ignore_errors=True)
    shutil.rmtree(INFORME / "StaticResources", ignore_errors=True)
    d = INFORME / "definition"
    escribir_json(INFORME / ".platform", {"$schema": f"{ESQ}/gitIntegration/platformProperties/2.0.0/schema.json", "metadata": {"type": "Report", "displayName": NOMBRE}, "config": {"version": "2.0", "logicalId": guid("informe")}})
    escribir_json(INFORME / "definition.pbir", {"$schema": f"{ESQ}/item/report/definitionProperties/2.0.0/schema.json", "version": "4.0", "datasetReference": {"byPath": {"path": f"../{NOMBRE}.SemanticModel"}}})
    escribir_json(d / "version.json", {"$schema": f"{INICIO}/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    recursos = INFORME / "StaticResources"
    (recursos / "SharedResources" / "BaseThemes").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(AQUI / f"{TEMA_BASE}.json", recursos / "SharedResources" / "BaseThemes" / f"{TEMA_BASE}.json")
    escribir(recursos / "RegisteredResources" / TEMA, (AQUI / TEMA).read_text(encoding="utf-8").rstrip("\r\n"))
    version = {"visual": "2.12.0", "report": "3.4.0", "page": "2.3.1"}
    escribir_json(d / "report.json", {
        "$schema": f"{INICIO}/report/3.3.0/schema.json",
        "themeCollection": {"baseTheme": {"name": TEMA_BASE, "reportVersionAtImport": version, "type": "SharedResources"}, "customTheme": {"name": TEMA, "reportVersionAtImport": version, "type": "RegisteredResources"}},
        "objects": {"section": [O(P(verticalAlignment="Middle"))], "outspacePane": [O(P(visible=False, expanded=False))]},
        "publicCustomVisuals": [DENEB, HTML],
        "resourcePackages": [{"name": "SharedResources", "type": "SharedResources", "items": [{"name": TEMA_BASE, "path": f"BaseThemes/{TEMA_BASE}.json", "type": "BaseTheme"}]},
                             {"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": TEMA, "path": TEMA, "type": "CustomTheme"}]}],
        "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized", "defaultDrillFilterOtherVisuals": True, "allowChangeFilterTypes": True,
                     "useEnhancedTooltips": True, "useDefaultAggregateDisplayName": True, "enableDeveloperMode": True, "queryLimitOption": "None"}})
    todas, n, m = pg.todas(), 0, 0
    fondo = [O(P(color=pg.FONDO, transparency=0.0))]
    for p, t, objetos, filtros, datos, movil in todas:
        piezas = [*objetos, *filtros, *datos]
        nombres = [v["name"] for v in piezas]
        assert len(set(nombres)) == len(nombres), f"nombres repetidos en {p}: {sorted({x for x in nombres if nombres.count(x) > 1})}"
        assert not (sueltos := set(movil) - set(nombres)), f"en el móvil de {p} sobran {sueltos}"
        escribir_json(d / "pages" / p / "page.json", {
            "$schema": f"{INICIO}/page/2.1.0/schema.json", "name": p, "displayName": t, "displayOption": "FitToPage", "height": pg.ALTO, "width": pg.ANCHO, "objects": {"background": fondo, "outspace": fondo},
            "visualInteractions": [{"source": o, "target": x, "type": "NoFilter"} for o, x in pg.sin_filtrar(p, piezas)]})
        for v in piezas:
            carpeta = d / "pages" / p / "visuals" / v["name"]
            escribir_json(carpeta / "visual.json", v)
            if v["name"] in movil:
                escribir_json(carpeta / "mobile.json", movil[v["name"]])
        n, m = n + len(piezas), m + len(movil)
    escribir_json(d / "pages" / "pages.json", {"$schema": f"{INICIO}/pagesMetadata/1.1.0/schema.json", "pageOrder": [p for p, _ in pg.PAGINAS], "activePageName": pg.PAGINAS[0][0]})
    B = marcadores(todas)
    existen = {(p, v["name"]) for p, _, a, b, c, _ in todas for v in [*a, *b, *c]}
    for b in B:
        (pagina, estado), = b["explorationState"]["sections"].items()
        assert not (sueltos := [x for x in estado["visualContainers"] if (pagina, x) not in existen]), f"{b['name']} apunta a {sueltos}"
        escribir_json(d / "bookmarks" / f"{b['name']}.bookmark.json", b)
    escribir_json(d / "bookmarks" / "bookmarks.json", {"$schema": f"{INICIO}/bookmarksMetadata/1.0.0/schema.json", "items": [{"name": b["name"]} for b in B]})
    usados = {x for p, _, a, b, c, _ in todas for x in re.findall(r'"bookmark": \{"expr": \{"Literal": \{"Value": "\'(\w+)\'"', json.dumps([*a, *b, *c]))}
    assert usados == {b["name"] for b in B}, f"marcadores que no casan con los botones: {usados ^ {b['name'] for b in B}}"
    escribir_json(RAIZ / f"{NOMBRE}.pbip", {"$schema": f"{ESQ}/pbip/pbipProperties/1.0.0/schema.json", "version": "1.0", "artifacts": [{"report": {"path": f"{NOMBRE}.Report"}}], "settings": {"enableAutoRecovery": True}})
    return {"paginas": len(todas), "visuales": n, "movil": m, "marcadores": len(B)}


def construir_modelo() -> dict:
    escribir_json(MODELO / ".platform", {"$schema": f"{ESQ}/gitIntegration/platformProperties/2.0.0/schema.json", "metadata": {"type": "SemanticModel", "displayName": NOMBRE}, "config": {"version": "2.0", "logicalId": guid("modelo")}})
    escribir_json(MODELO / "definition.pbism", {"$schema": f"{ESQ}/item/semanticModel/definitionProperties/1.0.0/schema.json", "version": "4.2", "settings": {}})
    return modelo.escribe(MODELO / "definition")


def desktop_abierto() -> bool:
    r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq PBIDesktop.exe", "/NH"], capture_output=True)
    return b"PBIDesktop" in r.stdout


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if desktop_abierto():
        print("Power BI Desktop está abierto. Ciérralo antes: si guarda, pisa estos archivos.")
        return 1
    print("Modelo:", construir_modelo())
    print("Informe:", construir_informe())
    return 0


if __name__ == "__main__":
    sys.exit(main())
