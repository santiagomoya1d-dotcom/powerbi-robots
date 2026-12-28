"""Piezas del informe de Power BI (formato PBIR): literales, contenedores y objetos visuales, como los guarda Desktop.

P(show=True, fontSize=11.0, labelColor="#5B676B") escribe las propiedades con el tipo que espera Power BI:
  bool → true/false · int → 3L · float → 3D · "#RRGGBB" → color · texto → 'texto' · dict → tal cual
"""
from __future__ import annotations

import copy
import json
from typing import NamedTuple

ESQ = "https://developer.microsoft.com/json-schemas/fabric"
DENEB = "deneb7E15AEF80B9E4D4F8E12924291ECE89A"                    # Deneb (AppSource, certificado)
HTML = "htmlContent443BE3AD55E043BF878BED274D3A6865"               # HTML Content (AppSource, certificado)
LETRA = "'Segoe UI', wf_segoe-ui_normal, helvetica, arial, sans-serif"
MEDIA = "'Segoe UI Semibold', wf_segoe-ui_semibold, helvetica, arial, sans-serif"
TINTA, TINTA2, VERDE, CLARO, NOCHE, SABADO, ANTES = "#15211E", "#5B676B", "#005442", "#5DB894", "#6A4C93", "#D0BEE4", "#A9B4B8"
MARCHA, ESPERA, ATASCO, AVERIA = "#0DA97A", "#F8A408", "#E0392E", "#4A555A"
FONDO, BORDE, FINO, EJE = "#ECF1F2", "#E0E7E9", "#EDF1F2", "#E7ECEE"
RADIO = 16


# ------------------------------------------------------------------ expresiones
def lit(v: str) -> dict:
    return {"expr": {"Literal": {"Value": v}}}


def texto(s: str) -> dict:
    return lit("'" + s.replace("'", "''") + "'")


def color(h: str) -> dict:
    return {"solid": {"color": texto(h)}}


def P(**k) -> dict:
    def c(x):
        if isinstance(x, dict):
            return x
        if isinstance(x, bool):
            return lit("true" if x else "false")
        if isinstance(x, int):
            return lit(f"{x}L")
        if isinstance(x, float):
            return lit(f"{x:g}D")
        return color(x) if len(x) in (7, 9) and x[0] == "#" else texto(x)
    return {a: c(b) for a, b in k.items()}


def O(p: dict, sel: dict | None = None) -> dict:
    return {"properties": p, **({"selector": sel} if sel else {})}


def col(tabla: str, campo: str) -> dict:
    return {"Column": {"Expression": {"SourceRef": {"Entity": tabla}}, "Property": campo}}


def med(nombre: str) -> dict:
    return {"Measure": {"Expression": {"SourceRef": {"Entity": "Medidas"}}, "Property": nombre}}


def de_medida(nombre: str) -> dict:
    """Un texto que sale de una medida."""
    return {"expr": med(nombre)}


def color_de_medida(nombre: str) -> dict:
    return {"solid": {"color": {"expr": med(nombre)}}}


def proy(campo: dict, **extra) -> dict:
    tipo = "Column" if "Column" in campo else "Measure"
    tabla, prop = campo[tipo]["Expression"]["SourceRef"]["Entity"], campo[tipo]["Property"]
    return {"field": campo, "queryRef": f"{tabla}.{prop}", "nativeQueryRef": prop, **extra}


def ref(campo: dict) -> str:
    return proy(campo)["queryRef"]


def es(campo: dict) -> dict:
    """Selector: toda una columna o una serie."""
    return {"metadata": ref(campo)}


def cada(campo: dict, que: int = 1) -> dict:
    """Selector: cada celda de una columna. que: 0 = filas y totales, 1 = solo filas, 2 = solo totales."""
    return {"data": [{"dataViewWildcard": {"matchingOption": que}}], "metadata": ref(campo)}


def cuando(campo: dict, valor) -> dict:
    """Selector: un valor de una columna (por ejemplo, el turno de noche)."""
    return {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": campo, "Right": {"Literal": {"Value": literal(valor)}}}}}]}


def literal(v) -> str:
    return f"{v}L" if isinstance(v, int) else f"{v:g}D" if isinstance(v, float) else "'" + v.replace("'", "''") + "'"


# ------------------------------------------------------------------ filtros
def en(tabla: str, campo: str, valores) -> dict:
    """El filtro «campo es uno de estos valores», tal como lo guardan segmentadores y filtros."""
    return {"Version": 2, "From": [{"Name": "t", "Entity": tabla, "Type": 0}], "Where": [{"Condition": {"In": {
        "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": campo}}], "Values": [[{"Literal": {"Value": literal(v)}}] for v in valores]}}}]}


def igual(tabla: str, campo: str, valor) -> dict:
    return {"Version": 2, "From": [{"Name": "t", "Entity": tabla, "Type": 0}], "Where": [{"Condition": {"Comparison": {
        "ComparisonKind": 0, "Left": {"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": campo}}, "Right": {"Literal": {"Value": literal(valor)}}}}}]}


def filtro(nombre: str, tabla: str, campo: str, valores) -> dict:
    return {"name": nombre, "field": col(tabla, campo), "type": "Categorical", "filter": en(tabla, campo, valores), "howCreated": "User"}


# ------------------------------------------------------------------ contenedores
def contenedor(alt: str = "", fondo: str | None = None, radio: int = 0, borde: str | None = None, sombra: bool = False, relleno=(0, 0, 0, 0)) -> dict:
    """La caja del visual. relleno: arriba, derecha, abajo, izquierda."""
    c = {k: [O(P(show=False))] for k in ("background", "border", "dropShadow", "visualHeader", "title", "subTitle")}
    c["padding"] = [O(P(top=float(relleno[0]), right=float(relleno[1]), bottom=float(relleno[2]), left=float(relleno[3])))]
    if fondo:
        c["background"] = [O(P(show=True, color=fondo, transparency=0.0))]
    if borde or radio:
        c["border"] = [O(P(show=True, color=borde or fondo or "#FFFFFF", radius=float(radio), width=1.0))]
    if sombra:
        c["dropShadow"] = [O(P(show=True, color="#0A2A24", preset="Custom", angle=90, shadowDistance=1, shadowBlur=4, shadowSpread=0, transparency=90))]
    c["general"] = [O(P(keepLayerOrder=True, **({"altText": alt} if alt else {})))]
    return c


def tarjeta(alt: str, titulo=None, sub=None, relleno=(14, 16, 12, 18), tam: float = 13.5, aire: int = 4, letra=MEDIA, tinta=TINTA) -> dict:
    """Tarjeta blanca con su título. titulo y sub admiten un texto o una medida (de_medida)."""
    c = contenedor(alt, "#FFFFFF", RADIO, BORDE, True, relleno)
    if titulo:
        c["title"] = [O(P(show=True, text=titulo, fontColor=tinta, fontSize=tam, fontFamily=letra, bold=False, alignment="left", titleWrap=False))]
        c["spacing"] = [O(P(customizeSpacing=True, verticalSpacing=0.0, spaceBelowTitle=0.0, spaceAboveSubtitle=0.0, spaceBelowSubTitle=0.0, spaceBelowTitleArea=0.0, spaceAboveDivider=0.0, spaceAbovePlotArea=float(aire)))]
    if sub:
        c["subTitle"] = [O(P(show=True, text=sub, fontColor=TINTA2, fontSize=11.0, fontFamily=LETRA, bold=False, alignment="left", titleWrap=False))]
    return c


def visual(nombre: str, tipo: str, caja, z: int, objetos=None, cont=None, datos=None, orden=None, filtros=None, oculto=False, sinc=None) -> dict:
    """Un objeto visual. caja: x, y, ancho, alto. datos: papel → proyecciones. orden: columnas por las que se ordena."""
    cuerpo = {"visualType": tipo}
    if datos:
        cuerpo["query"] = {"queryState": {k: {"projections": v} for k, v in datos.items()}}
        if orden:
            cuerpo["query"]["sortDefinition"] = {"sort": [{"field": c, "direction": "Ascending"} for c in orden]}
    cuerpo["objects"] = objetos or {}
    cuerpo["visualContainerObjects"] = cont or contenedor()
    if sinc:
        cuerpo["syncGroup"] = {"groupName": sinc, "fieldChanges": True, "filterChanges": True}
    cuerpo["drillFilterOtherVisuals"] = True
    v = {"$schema": f"{ESQ}/item/report/definition/visualContainer/2.12.0/schema.json", "name": nombre,
         "position": {"x": caja[0], "y": caja[1], "z": z, "width": caja[2], "height": caja[3], "tabOrder": z}, **({"isHidden": True} if oculto else {}), "visual": cuerpo}
    if filtros:
        v["filterConfig"] = {"filters": filtros}
    return v


# ------------------------------------------------------------------ HTML, Deneb, textos y botones
def html(nombre, caja, z, medida, alt, cont=None, filtros=None, oculto=False) -> dict:
    """Un visual HTML Content con una sola medida. La caja (fondo, borde y esquinas) es la del propio visual."""
    return visual(nombre, HTML, caja, z, {"contentFormatting": [O(P(format="html", renderMode="rebuild", userSelect=False, noDataMessage=""))], "compatibility": [O(P(legacyRendering=True))]},
                  cont or contenedor(alt, "#FFFFFF", RADIO, BORDE, True), {"content": [proy(med(medida))]}, filtros=filtros, oculto=oculto)


def deneb(nombre, caja, z, spec: dict, campos: list[dict], cont, filtros=None, selecciona=False) -> dict:
    """Un visual de Deneb con su especificación de Vega dentro."""
    nada = {k: False for k in ("highlight", "highlightStatus", "highlightComparator", "format", "formatted", "names")}
    nombres = [proy(c)["nativeQueryRef"] for c in campos]
    return visual(nombre, DENEB, caja, z, {
        "vega": [O(P(provider="vega", jsonSpec=json.dumps(spec, ensure_ascii=False, separators=(",", ":")), jsonConfig="{}", renderMode="canvas", enableTooltips=False, enableContextMenu=False,
                     enableSelection=selecciona, **({"selectionMode": "advanced"} if selecciona else {}), enableHighlight=False, version="6.4.0"))],
        "dataLimit": [O(P(enableIncrementalDataUpdates=True))],
        "stateManagement": [O(P(viewportHeight=float(caja[3]), viewportWidth=float(caja[2]), supportFieldConfiguration=json.dumps({n: nada for n in nombres}, ensure_ascii=False, separators=(",", ":")),
                                denebMetaVersion="2", consolidateFieldParameters=False))],
        "developer": [O(P(version="2.0.1.0"))]}, cont, {"dataset": [proy(c) for c in campos]}, filtros=filtros)


def rotulo(nombre, caja, z, partes, cont=None, oculto=False) -> dict:
    """Un cuadro de texto. partes: párrafos, cada uno una lista de (texto, puntos, color, seminegrita)."""
    parrafos = [{"textRuns": [{"value": t, "textStyle": {"fontFamily": "Segoe UI Semibold" if fuerte else "Segoe UI", "fontSize": f"{tam:g}pt", "color": tinta}} for t, tam, tinta, fuerte in trozos]} for trozos in partes]
    return visual(nombre, "textbox", caja, z, {"general": [{"properties": {"paragraphs": parrafos}}]}, cont or contenedor(), oculto=oculto)


def a_pagina(destino: str, aviso: str) -> dict:
    return P(show=True, type="PageNavigation", navigationSection=destino, tooltip=aviso)


def a_marcador(marcador: str, aviso: str) -> dict:
    return P(show=True, type="Bookmark", bookmark=marcador, tooltip=aviso)


def zona(nombre, caja, z, accion: dict, alt: str, oculto=False) -> dict:
    """Botón invisible encima de algo dibujado."""
    return visual(nombre, "actionButton", caja, z, {"icon": [O(P(shapeType="blank"), {"id": "default"}), O(P(show=False))], "text": [O(P(show=False))], "fill": [O(P(show=False))], "outline": [O(P(show=False))]},
                  {**contenedor(alt), "visualLink": [O(accion)]}, oculto=oculto)


def boton(nombre, caja, z, accion: dict, texto_: str, alt: str = "", tam: float = 11.0, borde=True, tinta=TINTA, radio=11, oculto=False) -> dict:
    """Botón blanco con su texto. «show» va en su propia entrada, sin selector de estado: con selector, Desktop lo ignora."""
    estados = {"default": "#FFFFFF", "hover": "#F1F6F5", "press": "#E3EFEB"}
    margen = dict(leftMargin=4, rightMargin=4, topMargin=0, bottomMargin=0)
    return visual(nombre, "actionButton", caja, z, {
        "icon": [O(P(shapeType="blank"), {"id": "default"}), O(P(show=False))],
        "text": [O(P(show=True)), *(O(P(text=texto_, fontColor=tinta, fontSize=tam, fontFamily=MEDIA, bold=False, horizontalAlignment="center", verticalAlignment="middle", **margen), {"id": e}) for e in estados)],
        "fill": [O(P(show=True)), *(O(P(fillColor=f, transparency=0.0), {"id": e}) for e, f in estados.items())],
        "outline": [O(P(show=borde)), O(P(lineColor="#DCE3E5", weight=1.0), {"id": "default"})],
        "shape": [O(P(tileShape="rectangleRoundedByPixel", rectangleRoundedCurve=radio))]},
        {**contenedor(alt or texto_), "visualLink": [O(accion)]}, oculto=oculto)


# ------------------------------------------------------------------ segmentadores
def fichas(nombre, caja, z, campo: dict, filas: int, columnas: int, alt: str, grupo: str, elegidos=None, varios=True, tam: float = 11.0, filtros=None, oculto=False) -> dict:
    """Segmentador de botones. Con varios=True cada clic pone o quita uno, sin tener que pulsar Ctrl."""
    tabla, prop = campo["Column"]["Expression"]["SourceRef"]["Entity"], campo["Column"]["Property"]
    estados = {"default": ("#FFFFFF", "#DCE3E5", TINTA2), "selection:selected": (VERDE, VERDE, "#FFFFFF"), "interaction:hover": ("#E3F3EE", "#BFD9D1", TINTA)}
    return visual(nombre, "advancedSlicerVisual", caja, z, {
        "selection": [O(P(singleSelect=not varios, strictSingleSelect=False, selectAllCheckboxEnabled=False))],
        "layout": [O(P(style="Cards", orientation=2 if filas == 1 else 1 if columnas == 1 else 0, rowCount=filas, columnCount=columnas, autoGrid=False, cellPadding=3, maxTiles=filas * columnas))],
        "shapeCustomRectangle": [O(P(tileShape="rectangleRoundedByPixel", rectangleRoundedCurve=9))],
        "fillCustom": [O(P(show=True, fillColor=f, transparency=0.0), {"id": e}) for e, (f, _, _) in estados.items()],
        "outline": [O(P(show=True, lineColor=b, weight=1.0, transparency=0.0), {"id": e}) for e, (_, b, _) in estados.items()],
        "value": [O(P(show=True, fontColor=t, fontSize=tam, fontFamily=MEDIA, horizontalAlignment="center", verticalAlignment="middle", textWrap=False), {"id": e}) for e, (_, _, t) in estados.items()],
        "padding": [O(P(paddingSelection="Custom", leftMargin=2, rightMargin=2, topMargin=0, bottomMargin=0), {"id": "default"})],
        "glowCustom": [O(P(show=False))], "label": [O(P(show=False))],
        "general": [{"properties": {"filter": {"filter": en(tabla, prop, elegidos)}} if elegidos else {}}]},
        contenedor(alt), {"Values": [proy(campo, active=True)]}, filtros=filtros, oculto=oculto, sinc=grupo)


def deslizador(nombre, caja, z, campo: dict, valor, alt: str, grupo: str, oculto=False) -> dict:
    """Segmentador de un solo valor: casilla y barra."""
    tabla, prop = campo["Column"]["Expression"]["SourceRef"]["Entity"], campo["Column"]["Property"]
    return visual(nombre, "slicer", caja, z, {
        "data": [O(P(mode="Single", numericStart=float(valor)))], "general": [{"properties": {"filter": {"filter": igual(tabla, prop, valor)}}}], "header": [O(P(show=False))],
        "slider": [O(P(show=True, color=VERDE, handleFillColor="#FFFFFF", handleBorderColor=VERDE))],
        "numericInputStyle": [O(P(fontColor=TINTA, background="#FFFFFF", textSize=12.0, fontFamily=MEDIA))]},
        contenedor(alt), {"Values": [proy(campo, active=True)]}, oculto=oculto, sinc=grupo)


# ------------------------------------------------------------------ gráficas de ejes
class Serie(NamedTuple):
    """Una medida dibujada. rotulo: medida con el texto de cada punto. valores: escribe la cifra. trazo None = solo puntos."""
    medida: str
    nombre: str
    color: str
    grosor: float = 2.5
    trazo: str | None = "solid"
    puntos: int = 0
    forma: str = "circle"
    rotulo: str | None = None
    lado: str = "Above"
    valores: bool = False
    letra: str = TINTA
    formato: str | None = None
    tapa: bool = False                                                               # fondo blanco en el rótulo, para que la línea no lo cruce


def eje(tam: float = 11.0, **k) -> dict:
    return P(**{**dict(show=True, labelColor=TINTA2, fontSize=tam, fontFamily=LETRA, showAxisTitle=False), **k})


def grafica(tipo: str, nombre, caja, z, cont, y: list[Serie], cat: list[dict] = (), y2: list[Serie] = (), turnos: dict | None = None, x=None, vertical=None, leyenda=True, valores: dict | None = None,
            filtros=None, tonos=None, cero=False, radio=3, hueco=2) -> dict:
    """Una gráfica nativa. turnos: columna de la leyenda y color de cada valor. valores: formato de las etiquetas si alguna serie las lleva."""
    todas, m = [*y, *y2], lambda s: med(s.medida)
    linea, tam = tipo == "lineChart", (valores or {}).get("fontSize", 11.0)
    obj = {
        "legend": [O(P(show=leyenda, position="Top", showTitle=False, labelColor=TINTA2, fontSize=11.0, fontFamily=LETRA, **({"legendMarkerRendering": "lineAndMarker"} if linea or y2 else {})))],
        "categoryAxis": [O(eje(**{**dict(gridlineShow=False, concatenateLabels=False, axisType="Categorical", **({} if linea else {"innerPadding": 28})), **(x or {})}))],
        "valueAxis": [O(eje(**{**dict(start=0.0, gridlineShow=True, gridlineColor=EJE, gridlineStyle="solid", labelDisplayUnits=1.0), **({"secShow": False, "secStart": 0.0} if y2 else {}), **(vertical or {})}))],
        "dataPoint": [*([] if linea else [O(P(cornerType="rounded", cornerRadius=radio, cornerRadiusUnit="pixel", roundOuterCornersOnly=True))]),
                      *(O(P(fill=s.color), es(m(s))) for s in todas if not (turnos and s in y)), *(O(P(fill=c), cuando(turnos["campo"], v)) for v, c in (turnos or {}).get("colores", {}).items()),
                      *(O(P(fill=c), sel) for sel, c in (tonos or []))]}
    if linea or y2:
        obj["lineStyles"] = [O(P(lineChartType="linear", strokeWidth=2.5, strokeLineJoin="round", showMarker=False)),
                             *(O(P(strokeShow=s.trazo is not None, lineStyle=s.trazo or "solid", strokeWidth=s.grosor, lineChartType="linear", showMarker=s.puntos > 0,
                                   **(dict(markerShape=s.forma, markerSize=s.puntos, markerColor=s.color) if s.puntos else {})), es(m(s))) for s in (y if linea else y2))]
    if not linea and len(y) + bool(turnos) > 1:
        obj["layout"] = [O(P(clusteredGapSize=hueco) if tipo.startswith("clustered") else P(stackedGapSize=hueco))]
    if any(s.rotulo or s.valores for s in todas):
        obj["labels"] = [O(P(show=True, enableValueDataLabel=False)), *(e for s in todas if s.rotulo or s.valores for e in (
            O(P(**{**dict(enableValueDataLabel=True, color=s.letra, fontSize=tam, fontFamily=MEDIA, labelPosition=s.lado, enableBackground=s.tapa, labelDisplayUnits=1.0, **(dict(backgroundColor="#FFFFFF", backgroundTransparency=8.0) if s.tapa else {})), **(valores or {})}), es(m(s))),
            *([O(P(dynamicLabelValue=de_medida(s.rotulo)), {**cada(m(s)), "highlightMatching": 1})] if s.rotulo else [])))]
    if cero:
        obj["y1AxisReferenceLine"] = [O(P(show=True, displayName="Cero", value=0.0, lineColor="#9AA6AA", transparency=0.0, style="solid", width=1.0, position="back"), {"id": "1"})]
    serie = lambda s: proy(m(s), displayName=s.nombre, **({"format": s.formato} if s.formato else {}))
    datos = {**({"Category": [proy(c, active=True) for c in cat]} if cat else {}), **({"Series": [proy(turnos["campo"])]} if turnos else {}), "Y": [serie(s) for s in y], **({"Y2": [serie(s) for s in y2]} if y2 else {})}
    return visual(nombre, tipo, caja, z, obj, cont, datos, list(cat), filtros)


# ------------------------------------------------------------------ tablas
class Columna(NamedTuple):
    """tinte: medida con el color de la letra · fondo: medida con el color de la celda · barras: color de la barra de datos."""
    campo: dict
    nombre: str
    lado: str = "Right"
    letra: str = TINTA
    ancho: int = 0
    tinte: str | None = None
    fondo: str | None = None
    barras: str | None = None


def _tabla(columnas: list[Columna], aire: int, tam: float, ajusta: bool, corta: bool, raya: str) -> dict:
    fijo = any(c.ancho for c in columnas)
    return {
        "grid": [O(P(gridVertical=False, gridHorizontal=True, gridHorizontalColor=raya, gridHorizontalWeight=1, outlineColor="#DCE3E5", outlineWeight=1, rowPadding=aire))],
        "columnHeaders": [O(P(fontColor=TINTA2, backColor="#FFFFFF", fontSize=tam, fontFamily=LETRA, bold=False, wordWrap=corta, autoSizeColumnWidth=not fijo, columnAdjustment="growToFit"))],
        "values": [O(P(fontColorPrimary=TINTA, backColorPrimary="#FFFFFF", fontColorSecondary=TINTA, backColorSecondary="#FFFFFF", fontSize=tam, fontFamily=LETRA, wordWrap=corta)),
                   *(O({"fontColor": color_de_medida(c.tinte)}, cada(c.campo, 0)) for c in columnas if c.tinte), *(O({"backColor": color_de_medida(c.fondo)}, cada(c.campo, 0)) for c in columnas if c.fondo)],
        "columnFormatting": [*(O(P(alignment=c.lado, styleHeader=True, styleValues=True, styleTotal=True), es(c.campo)) for c in columnas),
                             *(O({"dataBars": {**P(positiveColor=c.barras, negativeColor=c.barras, axisColor="#FFFFFF", reverseDirection=False, hideText=False)}}, es(c.campo)) for c in columnas if c.barras)],
        **({"columnWidth": [O(P(value=float(c.ancho)), es(c.campo)) for c in columnas if c.ancho]} if fijo else {})}


def tabla(nombre, caja, z, cont, columnas: list[Columna], aire: int, tam: float = 11.0, total: str | None = None, corta=False, orden=None, filtros=None) -> dict:
    obj = _tabla(columnas, aire, tam, True, corta, FINO)
    for c in columnas:                                                               # el color fijo de cada columna, solo en las filas
        if c.letra != TINTA and not c.tinte:
            obj["columnFormatting"].append(O(P(fontColor=c.letra, styleHeader=False, styleValues=True, styleTotal=False), es(c.campo)))
    obj["total"] = [O(P(totals=bool(total), **(dict(label=total, bold=True, fontColor=TINTA, backColor="#FFFFFF", fontSize=tam, fontFamily=LETRA) if total else {})))]
    return visual(nombre, "tableEx", caja, z, obj, cont, {"Values": [proy(c.campo, displayName=c.nombre) for c in columnas]}, orden, filtros)


def matriz(nombre, caja, z, cont, filas: dict, columnas: dict, valor: Columna, aire: int, tam: float = 11.0, total: str | None = None, rotulos=("\u00a0", "\u00a0"), rejilla=False, filtros=None) -> dict:
    obj = _tabla([valor], aire, tam, True, False, "#FFFFFF" if rejilla else FINO)
    if rejilla:                                                                      # celdas separadas por una raya blanca
        obj["grid"] = [O(P(gridVertical=True, gridVerticalColor="#FFFFFF", gridVerticalWeight=2, gridHorizontal=True, gridHorizontalColor="#FFFFFF", gridHorizontalWeight=2, outlineColor="#FFFFFF", outlineWeight=1, rowPadding=aire))]
    obj["columnHeaders"][0]["properties"].update(P(alignment=valor.lado, showExpandCollapseButtons=False))
    obj["rowHeaders"] = [O(P(fontColor=TINTA, backColor="#FFFFFF", fontSize=tam, fontFamily=MEDIA if rejilla else LETRA, bold=False, showExpandCollapseButtons=False, stepped=False, wordWrap=False, legacyStyleDisabled=True))]
    obj["subTotals"] = [O(P(rowSubtotals=bool(total), columnSubtotals=False, **(dict(rowSubtotalsLabel=total, rowSubtotalsPosition="Bottom") if total else {})))]
    if total:
        obj["rowTotal"] = [O(P(bold=True, fontColor=TINTA, backColor="#FFFFFF", fontSize=tam, fontFamily=LETRA, applyToHeaders=True))]
    return visual(nombre, "pivotTable", caja, z, obj, cont, {"Rows": [proy(filas, displayName=rotulos[0], active=True)], "Columns": [proy(columnas, displayName=rotulos[1], active=True)], "Values": [proy(valor.campo, displayName=valor.nombre)]},
                  [filas, columnas], filtros)


# ------------------------------------------------------------------ móvil
def en_movil(v: dict, caja, z: int, factor: float = 0.82, cont: dict | None = None, objetos: dict | None = None) -> dict:
    """El sitio de un visual en el diseño de móvil (324 de ancho), con la letra más pequeña si es nativo."""
    m = {"$schema": f"{ESQ}/item/report/definition/visualContainerMobileState/2.7.0/schema.json", "position": {"x": caja[0], "y": caja[1], "z": z, "width": caja[2], "height": caja[3], "tabOrder": z}}
    cuerpo = v["visual"]

    def mengua(grupo: dict) -> dict:
        sale = {}
        for k, entradas in grupo.items():
            nuevas, toca = copy.deepcopy(entradas), False
            for e in nuevas:
                for p in ("fontSize", "textSize", "titleFontSize"):
                    if p in e["properties"]:
                        n = float(e["properties"][p]["expr"]["Literal"]["Value"][:-1])
                        e["properties"][p], toca = lit(f"{round(n * factor * 2) / 2:g}D"), True
            if toca:
                sale[k] = nuevas
        return sale
    nativo = cuerpo["visualType"] not in (HTML, DENEB, "textbox", "actionButton")
    o, c = (mengua(cuerpo["objects"]), mengua(cuerpo["visualContainerObjects"])) if nativo else ({}, {})
    o.update(objetos or {}); c.update(cont or {})
    if o:
        m["objects"] = o
    if c:
        m["visualContainerObjects"] = c
    return m
