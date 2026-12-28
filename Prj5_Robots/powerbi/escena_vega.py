"""La nave en isométrica, como especificación de Vega 6 para Deneb: un visual más del panel.

Las imágenes van dentro (data URI) y los datos llegan por «dataset», con las columnas Nave, Tipo, Número, Paso, Ruta y la medida «Valor en la escena»:
  Nave   0 = 2025, sin robots · 1 = 2026, con ellos
  Tipo   0 robot · 1 persona · 2 carro · 3 pedidos servidos · 4 atascos en el suelo (Número = zona) · 5 segundos que lleva cada robot en su estado · 6 etiqueta de cada pasillo · 7 robot destacado
En la página de Robots (robots=True) arranca con el mapa de atascos puesto, señala el robot destacado y, al tocar otro, filtra la página.
python escena_vega.py   → escribe web/datos/escena.json y dice cuánto pesa cada pieza
"""
import base64, io, json
from pathlib import Path
from PIL import Image

AQUI = Path(__file__).parent; SAL = AQUI.parent / "escena" / "imagenes"
A, ISO, ALTO = 44, 0.57735, 1.1547
ALF = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ!#$%&()*+,-./:;<=>?@[]^_{|}~"[:64]
VUELTA, PAUSA, POR = 60, 4, 5            # segundos de película, pausa al final, segundos de turno por segundo de película
TINTA, TINTA2, VERDE, BORDE, LETRA = "#15211E", "#5B676B", "#005442", "#DCE3E5", "Segoe UI"
ESTADO = ["#0DA97A", "#F8A408", "#E0392E"]
VALOR = "Valor en la escena"             # la medida que trae los porcentajes y el robot destacado

def uri(im, q=74, aq=45):
    b = io.BytesIO(); im.save(b, "WEBP", quality=q, alpha_quality=aq, method=6); return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()
def png(n): return Image.open(SAL / f"{n}.png").convert("RGBA")
def une(a, b): c = Image.new("RGBA", (a.width, a.height + b.height), (0, 0, 0, 0)); c.paste(a, (0, 0)); c.paste(b, (0, a.height)); return c

def imagenes():
    f = Image.open(SAL / "fondo.png").convert("RGB"); f = f.resize((1936, 1197), Image.LANCZOS)
    ims = {"fondo": (f, 72, 80), "robots": (png("robots"), 78, 50), "gente0": (une(png("gente0a"), png("gente0b")), 72, 40), "gente1": (une(png("gente1a"), png("gente1b")), 72, 40),
           "carros": (png("carros"), 74, 45), "jaulas": (png("jaulas"), 74, 70), "puestos": (png("puestos"), 78, 40), "cabeceras": (png("cabeceras"), 80, 40), "cargadores": (png("cargadores"), 76, 45), "mancha": (Image.open(SAL / "mancha.webp").convert("RGBA"), 80, 60)}
    for k in ("izq", "d0", "d1", "d2", "der"): ims["est-" + k] = (png("est-" + k), 76, 40)
    d = {k: dict(u=uri(im, q, a), w=im.width, h=im.height) for k, (im, q, a) in ims.items()}
    d["fondo"].update(w=2420, h=1496); return d                                        # se coloca a su tamaño original

BLOQUES = [(0, 1), (3, 5), (7, 9), (11, 13), (15, 17), (19, 21), (23, 24)]            # x de cada bloque de estanterías
CUAL = ["izq", "d0", "d1", "d2", "d0", "d1", "der"]
def s(e): return {"signal": e}
def v(x): return {"value": x}

def txt(x, y, t, tam, peso=400, color=TINTA, al="left", base="middle", **k):
    return {"type": "text", "interactive": False, "encode": {"enter": {"font": v(LETRA), "align": v(al), "baseline": v(base)}, "update": {"x": s(x), "y": s(y), "text": s(t), "fontSize": s(tam), "fontWeight": v(peso) if isinstance(peso, int) else peso, "fill": color if isinstance(color, dict) else v(color), **k}}}
def caja(x, y, w, h, r=9, fill="#FFFFFF", **k):
    return {"type": "rect", "interactive": False, "encode": {"update": {"x": s(x), "y": s(y), "width": s(w), "height": s(h), "cornerRadius": s(f"{r} * u"), "fill": fill if isinstance(fill, dict) else v(fill), "stroke": v(BORDE), "strokeWidth": v(1), **k}}}

def especificacion(ims, robots=False, fondo=None):
    """robots: la variante de la página de Robots. fondo: color de la página, para pintar las esquinas redondeadas."""
    IM = {k: x["u"] for k, x in ims.items()}; TAM = {k: [x["w"], x["h"]] for k, x in ims.items()}
    fijos = [dict(id="carga", im="cargadores", X=26.5, Z=12.25, w=540, h=400, ax=60, ay=330, cx=0, cy=0, z=720, op=1)]
    for i, (x0, x1) in enumerate(BLOQUES):
        e = ims["est-" + CUAL[i]]
        fijos.append(dict(id=f"e{i}", im="est-" + CUAL[i], X=x0, Z=2, w=e["w"], h=e["h"], ax=532, ay=85, cx=0, cy=0, z=100 * (i + 1), op=1))
        fijos.append(dict(id=f"c{i}", im="cabeceras", X=x0 + 0.98, Z=13.9, w=102, h=136, ax=49, ay=106, cx=i * 102, cy=0, z=100 * (i + 1) + 1, op=1))
    puestos = [dict(X=6 * i + 2.75, Z=17.42, cx=196 * i) for i in range(4)]; jaulas = [dict(j=j, X=1.575 + 3.35 * j, Z=19.4) for j in range(7)]
    px = lambda d, ax=0: f"Ox + s * ({d}.X - {d}.Z) - {ax} * q"
    py = lambda d, ay=0, y="0": f"Oy + s * (({d}.X + {d}.Z) * {ISO} - ({y}) * {ALTO}) - {ay} * q"
    hoja = lambda im, x, y: [{"type": "image", "interactive": False, "encode": {"enter": {"aspect": v(False), "url": s(f"IM[{im}]")}, "update": {"x": s(x), "y": s(y), "width": s(f"TAM[{im}][0] * q"), "height": s(f"TAM[{im}][1] * q")}}}]
    f = lambda c, e: {"type": "formula", "as": c, "expr": e}
    lee = lambda k: f"(indexof(ALF, substring(datum.Ruta, {k}, {k} + 1)) * 64 + indexof(ALF, substring(datum.Ruta, {k} + 1, {k} + 2)))"
    boton = lambda nombre, datos, **k: {"type": "rect", "name": nombre, "from": {"data": datos}, "encode": {"update": {"cornerRadius": s("7 * u"), "cursor": v("pointer"), **k}}}
    AN, MA = 2420 / 2 / A, 1496 / 2 / A                                               # medio ancho y medio alto del fondo, en metros
    return {
        "$schema": "https://vega.github.io/schema/vega/v6.json",
        "description": "Repetición de cinco minutos de la misma tarde de noviembre en la nave de preparación: en 2025, seis personas con carro; en 2026, las mismas seis personas con 20 robots. Datos ficticios, de una simulación.",
        "background": "#C9CBCB", "padding": 0, "autosize": "none", "width": s("denebContainer.width"), "height": s("denebContainer.height"),
        "signals": [
            {"name": "ALF", "value": ALF}, {"name": "VALOR", "value": VALOR}, {"name": "IM", "value": IM}, {"name": "TAM", "value": TAM},
            {"name": "ancho", "update": "denebContainer.width"}, {"name": "alto", "update": "denebContainer.height"},
            {"name": "movil", "update": "ancho < 620"}, {"name": "u", "update": "movil ? 0.86 : clamp(ancho / 1180, 0.8, 1.4)"},
            {"name": "ahora", "value": 1, "on": [{"events": "@epoca:click", "update": "datum.v"}]},
            {"name": "mapa", "value": int(robots), "on": [{"events": "@mapa:click", "update": "ahora ? 1 - mapa : mapa"}, {"events": "@epoca:click", "update": "datum.v ? mapa : 0"}]},
            {"name": "destacado", "update": "length(data('marca')) ? data('marca')[0][VALOR] : 0"},
            {"name": "elegido", "update": "destacado", "on": [{"events": "@toca:click", "update": "datum.nm == elegido ? destacado : datum.nm"}]} if robots else
            {"name": "elegido", "value": 0, "on": [{"events": "@toca:click", "update": "datum.nm == elegido ? 0 : datum.nm"}]},
            # filtro cruzado de Deneb en modo avanzado: tocar un robot filtra la página y volver a tocarlo quita el filtro
            *([{"name": "cruce", "value": 0, "on": [{"events": "@toca:click", "update": """datum.nm == cruce ? [pbiCrossFilterClear(), 0][1] : [pbiCrossFilterApply(event, "datum.Tipo == 0 && datum.Nave == 1 && datum['Número'] == " + datum.nm), datum.nm][1]"""}]}] if robots else []),
            {"name": "sobre", "value": 0, "on": [{"events": "@toca:pointerover", "update": "datum.nm"}, {"events": "@toca:pointerout", "update": "0"}]},
            {"name": "reloj", "init": "now()", "on": [{"events": {"type": "timer", "throttle": 33}, "update": "now()"}]},
            {"name": "tc", "update": f"(reloj / 1000) % {VUELTA + PAUSA}"}, {"name": "ts", "update": f"min(tc, {VUELTA} - 0.001) * {POR}"}, {"name": "tic", "update": "ts / 0.2"},
            {"name": "vela", "update": f"clamp(min(tc, {VUELTA + PAUSA} - tc) / 0.3, 0, 1)"},
            # acercar con los botones y arrastrar; el centro se guarda en metros para que acercar no lo mueva
            {"name": "zoom", "value": 1, "on": [{"events": "@lupa:click", "update": "datum.k == 2 ? 1 : clamp(zoom * (datum.k ? 1 / 1.5 : 1.5), 1, 3.4)"}]},
            {"name": "base", "update": "max(ancho / 50.4, alto / 33.5)"}, {"name": "s", "update": "base * zoom"}, {"name": "q", "update": f"s / {A}"},
            {"name": "agarre", "value": None, "on": [{"events": "pointerdown", "update": "[x() / s - centro[0], y() / s - centro[1]]"}]},
            {"name": "centro", "value": [0, 0], "on": [{"events": "[pointerdown, window:pointerup] > window:pointermove", "update": "zoom > 1.01 ? [x() / s - agarre[0], y() / s - agarre[1]] : [0, 0]"}, {"events": {"signal": "zoom"}, "update": "zoom <= 1.01 ? [0, 0] : centro"}]},
            {"name": "cX", "update": f"clamp(centro[0], ancho / 2 / s - {AN - 0.1}, {AN - 0.1} - ancho / 2 / s)"}, {"name": "cY", "update": f"clamp(centro[1], alto / 2 / s - {MA - 0.1}, {MA - 0.1} - alto / 2 / s)"},
            {"name": "Ox", "update": "ancho / 2 + (cX - 2) * s"}, {"name": "Oy", "update": f"alto / 2 + (cY - {559 / A:.4f} + (movil ? 0.4 : 0.9) / zoom) * s"},
            {"name": "cuenta", "update": "length(data('cuentas')) ? data('cuentas')[0].n : 0"},
            {"name": "hora", "update": "'18:0' + floor(ts / 60) + ':' + format(floor(ts % 60), '02d')"},
        ],
        "data": [
            {"name": "dataset"}, {"name": "marca", "source": "dataset", "transform": [{"type": "filter", "expr": "datum.Tipo == 7"}]},
            {"name": "cuentas", "source": "dataset", "transform": [{"type": "filter", "expr": "datum.Tipo == 3 && datum.Nave == ahora"}, f("n", "indexof(ALF, datum.Ruta[min(floor(tic / 4), length(datum.Ruta) - 1)])")]},
            {"name": "calor", "source": "dataset", "transform": [{"type": "filter", "expr": "datum.Tipo == 4"}, f("i", "sequence(length(datum.Ruta) / 3)"), {"type": "flatten", "fields": ["i"]}, f("c", lee("(datum.i * 3)")), f("v", "indexof(ALF, datum.Ruta[datum.i * 3 + 2]) / 63 * datum[VALOR]"), f("X", "datum.c % 24 + 0.5"), f("Z", "floor(datum.c / 24) + 0.5")]},
            {"name": "tiempos", "source": "dataset", "transform": [{"type": "filter", "expr": "datum.Tipo == 5 && datum.Nave == ahora"}, f("seg", "indexof(ALF, datum.Ruta[min(floor(tic / 4), length(datum.Ruta) - 1)])")]},
            {"name": "pasillos", "source": "dataset", "transform": [{"type": "filter", "expr": "datum.Tipo == 6 && datum.Nave == ahora && datum['Número'] < 6"}, f("a", "datum['Número']"), f("X", "4 * datum.a + 2"), f("Z", "12.7"), f("L", "'ABCDEF'[datum.a]"),
                                                               f("TX", f"Ox + s * (datum.X - datum.Z)"), f("TY", f"Oy + s * ((datum.X + datum.Z) * {ISO} - 2.35 * {ALTO})"), f("nivel", "ahora ? (datum[VALOR] >= 20 ? 2 : datum[VALOR] >= 14 ? 1 : 0) : 0")]},
            {"name": "agentes", "source": "dataset", "transform": [
                {"type": "filter", "expr": "datum.Tipo <= 2 && datum.Nave == ahora"},
                f("id", "'m' + datum.Nave + '-' + datum.Tipo + '-' + datum['Número']"), f("T", "datum.Tipo"), f("nm", "datum['Número']"), f("fin", "length(datum.Ruta) / 3 - 1"),
                f("w", "[132, 100, 130][datum.T]"), f("h", "[130, 126, 112][datum.T]"), f("ax", "[55, 36, 55][datum.T]"), f("ay", "[93, 102, 74][datum.T]"), f("im", "datum.T == 0 ? 'robots' : datum.T == 2 ? 'carros' : datum.nm % 2 ? 'gente0' : 'gente1'"),
                f("i", "min(floor(tic / datum.Paso), datum.fin - 1) * 3"), f("fr", "min(tic / datum.Paso - datum.i / 3, 1)"), f("c0", lee("datum.i")), f("c1", lee("(datum.i + 3)")), f("c", "indexof(ALF, datum.Ruta[datum.i + 5])"),
                f("X", "datum.Paso > 100 ? 27.35 : (floor(datum.c0 / 54) * (1 - datum.fr) + floor(datum.c1 / 54) * datum.fr + 0.5) / 3"), f("Z", "((datum.c0 % 54) * (1 - datum.fr) + (datum.c1 % 54) * datum.fr + 0.5) / 3"), f("op", "datum.X > 26 ? 1 : vela"),
                f("k", "datum.Z > 14 ? (datum.X >= 0) + (datum.X >= 3) + (datum.X >= 7) + (datum.X >= 11) + (datum.X >= 15) + (datum.X >= 19) + (datum.X >= 23) : (datum.X > 1) + (datum.X > 5) + (datum.X > 9) + (datum.X > 13) + (datum.X > 17) + (datum.X > 21) + (datum.X > 24)"),
                f("z", "100 * datum.k + 50 + datum.X + datum.Z + (datum.T == 0 ? 0.01 : 0)"),
                f("po", "floor(datum.c / 4)"), f("dr", "datum.c % 4"), f("ps", "floor(tc * 13 + datum.nm * 3) % 8"),
                f("ce", "datum.T != 1 ? datum.c : datum.po == 0 ? datum.dr * 8 + datum.ps : datum.po == 3 ? 32 + datum.dr * 8 + datum.ps : datum.po == 1 ? 64 + datum.dr * 2 + floor(tc * 2.6 + datum.nm * 0.4) % 2 : 72 + datum.dr"),
                f("nc", "[6, 8, 4][datum.T]"), f("cx", "(datum.ce % datum.nc) * datum.w"), f("cy", "floor(datum.ce / datum.nc) * datum.h")]},
            {"name": "robots", "source": "agentes", "transform": [{"type": "filter", "expr": "datum.T == 0"}, {"type": "lookup", "from": "tiempos", "key": "Número", "fields": ["nm"], "values": ["seg"], "as": ["seg"]}, f("est", "datum.X > 26 ? 3 : floor(datum.c / 12)")]},
            {"name": "ficha", "source": "robots", "transform": [{"type": "filter", "expr": "(datum.nm == elegido || datum.nm == sobre) && inrange(Ox + s * (datum.X - datum.Z), [0, ancho]) && inrange(Oy + s * (datum.X + datum.Z) * 0.57735, [40, alto + 20 * u])"}, f("nom", "'R-' + format(datum.nm, '02d')"), f("que", "datum.est == 3 ? (movil ? 'Averiado' : 'Averiado, en el cargador') : ['En marcha', 'Esperando, ' + datum.seg + ' s', 'Atascado, ' + datum.seg + ' s'][datum.est]"),
                                                            f("mw", "datum.est == 3 && !movil ? 86 : 64"), f("TX", "clamp(Ox + s * (datum.X - datum.Z), (datum.mw + 6) * u, ancho - (datum.mw + 6) * u)"), f("TY", f"movil && datum.est == 3 ? 112 * u : max(Oy + s * ((datum.X + datum.Z) * {ISO} - 1.75 * {ALTO}) - 8 * u, 112 * u)")]},
            {"name": "fijos", "values": fijos}, {"name": "todo", "source": ["fijos", "agentes"]}, {"name": "puestos", "values": puestos}, {"name": "jaulas", "values": jaulas},
            {"name": "epocas", "values": [{"v": 0, "t": "Antes, 2025"}, {"v": 1, "t": "Ahora, 2026"}]}, {"name": "uno", "values": [{}]}, {"name": "lupas", "values": [{"k": 0, "t": "+"}, {"k": 1, "t": "−"}, {"k": 2, "t": "1:1"}]},
            {"name": "leyenda", "values": [{"i": 0, "x": 0, "xm": 0, "t": "En marcha", "tm": "marcha"}, {"i": 1, "x": 98, "xm": 60, "t": "Esperando a una persona", "tm": "espera"}, {"i": 2, "x": 282, "xm": 118, "t": "Atascado", "tm": "atasco"}]},
        ],
        "marks": [
            {"type": "image", "interactive": False, "encode": {"enter": {"url": s("IM.fondo"), "aspect": v(False)}, "update": {"x": s("Ox - 1122 * q"), "y": s("Oy - 189 * q"), "width": s("TAM.fondo[0] * q"), "height": s("TAM.fondo[1] * q")}}},
            {"type": "image", "from": {"data": "calor"}, "interactive": False, "encode": {"enter": {"url": s("IM.mancha"), "aspect": v(False)}, "update": {"x": s(px("datum", 80)), "y": s(py("datum", 46)), "width": s("160 * q"), "height": s("92 * q"), "opacity": s("mapa && ahora ? clamp(pow(datum.v, 0.8) * 1.05, 0, 0.95) : 0")}}},
            # anillo en el suelo del robot elegido
            {"type": "symbol", "from": {"data": "ficha"}, "interactive": False, "encode": {"update": {"shape": v(f"M-1,0A1,{ISO},0,1,1,1,0A1,{ISO},0,1,1,-1,0Z"), "x": s(px("datum")), "y": s(py("datum")), "size": s("pow(1.7 * s, 2)"), "fill": v("rgba(0,84,66,.16)"), "stroke": v(VERDE), "strokeWidth": s("2 * u")}}},
            {"type": "group", "from": {"data": "todo"}, "key": "id", "interactive": False, "encode": {"enter": {"clip": v(True)}, "update": {"x": s(px("datum", "datum.ax")), "y": s(py("datum", "datum.ay")), "width": s("datum.w * q"), "height": s("datum.h * q"), "zindex": s("datum.z")}},
             "marks": [{"type": "image", "interactive": False, "encode": {"enter": {"aspect": v(False), "url": s("IM[parent.im]")}, "update": {"x": s("-(tic * 0 + parent.cx) * q"), "y": s("-(tic * 0 + parent.cy) * q"), "width": s("TAM[parent.im][0] * q"), "height": s("TAM[parent.im][1] * q"), "opacity": s("tic * 0 + parent.op")}}}]},
            {"type": "group", "from": {"data": "puestos"}, "interactive": False, "encode": {"enter": {"clip": v(True)}, "update": {"x": s(px("datum", 98)), "y": s(py("datum", 112)), "width": s("196 * q"), "height": s("168 * q")}}, "marks": hoja("'puestos'", "-parent.cx * q", "0")},
            {"type": "group", "from": {"data": "jaulas"}, "interactive": False, "encode": {"enter": {"clip": v(True)}, "update": {"x": s(px("datum", 46)), "y": s(py("datum", 100)), "width": s("130 * q"), "height": s("134 * q")}}, "marks": hoja("'jaulas'", "-(clamp(cuenta - 8 * parent.j, 0, 8) % 5) * 130 * q", "-floor(clamp(cuenta - 8 * parent.j, 0, 8) / 5) * 134 * q")},
            # zona sensible de cada robot, por encima de las estanterías
            {"type": "symbol", "name": "toca", "from": {"data": "robots"}, "encode": {"update": {"x": s(px("datum")), "y": s(py("datum", 0, "0.75")), "size": s("pow(max(1.5 * s, 34), 2)"), "fill": v("transparent"), "cursor": v("pointer")}}},
            # etiquetas de los pasillos
            {"type": "rule", "from": {"data": "pasillos"}, "interactive": False, "encode": {"update": {"x": s("datum.TX"), "x2": s("datum.TX"), "y": s("datum.TY"), "y2": s(py("datum")), "stroke": v("#36454B"), "strokeWidth": s("1.2 * u"), "strokeOpacity": v(0.55)}}},
            {"type": "rect", "from": {"data": "pasillos"}, "interactive": False, "encode": {"update": {"x": s("datum.TX - (movil ? 21 : 55 * u)"), "y": s("datum.TY - (movil ? 17 : 40 * u)"), "width": s("movil ? 42 : 110 * u"), "height": s("movil ? 17 : 40 * u"), "cornerRadius": s("movil ? 5 : 8 * u"), "fill": v("#FFFFFF"), "fillOpacity": v(0.96), "stroke": v(BORDE)}}},
            {"type": "text", "from": {"data": "pasillos"}, "interactive": False, "encode": {"update": {"x": s("datum.TX - (movil ? 16 : 45 * u)"), "y": s("datum.TY - (movil ? 8 : 27.5 * u)"), "text": s("movil ? datum.L : 'Pasillo ' + datum.L"), "font": v(LETRA), "fontSize": s("movil ? 11 : 13.5 * u"), "fontWeight": v(600), "fill": v(TINTA), "baseline": v("middle")}}},
            {"type": "text", "from": {"data": "pasillos"}, "interactive": False, "encode": {"update": {"x": s("datum.TX - (movil ? 6 : 45 * u)"), "y": s("datum.TY - (movil ? 8 : 11.5 * u)"), "text": s("ahora ? format(datum[VALOR], '.0f') + (movil ? '%' : ' % del atasco') : movil ? format(datum[VALOR], '.0f') : format(datum[VALOR], '.0f') + ' recogidas/h'"), "font": v(LETRA), "fontSize": s("movil ? 11 : 13 * u"), "fill": v(TINTA2), "baseline": v("middle")}}},
            {"type": "symbol", "from": {"data": "pasillos"}, "interactive": False, "encode": {"update": {"x": s("datum.TX + (movil ? 0 : 43 * u)"), "y": s("datum.TY - 27.5 * u"), "size": s("ahora && !movil ? 74 * u * u : 0"), "fill": s(f"{json.dumps(ESTADO)}[datum.nivel]")}}},
            # etiqueta del robot elegido o señalado, con una línea hasta el robot
            {"type": "rule", "from": {"data": "ficha"}, "interactive": False, "encode": {"update": {"x": s(px("datum")), "x2": s(px("datum")), "y": s("datum.TY"), "y2": s(f"{py('datum')} - s * 1.6 * {ALTO}"), "stroke": v(VERDE), "strokeWidth": s("1.4 * u"), "opacity": s("movil ? 1 : 0")}}},
            {"type": "rect", "from": {"data": "ficha"}, "interactive": False, "encode": {"update": {"x": s("datum.TX - datum.mw * u"), "y": s("datum.TY - 46 * u"), "width": s("2 * datum.mw * u"), "height": s("46 * u"), "cornerRadius": s("9 * u"), "fill": v("#FFFFFF"), "stroke": v(VERDE), "strokeWidth": s("1.6 * u")}}},
            {"type": "text", "from": {"data": "ficha"}, "interactive": False, "encode": {"update": {"x": s("datum.TX - (datum.mw - 11) * u"), "y": s("datum.TY - 32 * u"), "text": s("datum.nom"), "font": v(LETRA), "fontSize": s("15 * u"), "fontWeight": v(600), "fill": v(TINTA), "baseline": v("middle")}}},
            {"type": "text", "from": {"data": "ficha"}, "interactive": False, "encode": {"update": {"x": s("datum.TX - (datum.mw - 11) * u"), "y": s("datum.TY - 14 * u"), "text": s("datum.que"), "font": v(LETRA), "fontSize": s("13.5 * u"), "fill": v(TINTA2), "baseline": v("middle")}}},
            {"type": "symbol", "from": {"data": "ficha"}, "interactive": False, "encode": {"update": {"x": s("datum.TX + (datum.mw - 12) * u"), "y": s("datum.TY - 32 * u"), "size": s("84 * u * u"), "fill": s(f"{json.dumps(ESTADO + ['#4A555A'])}[datum.est]")}}},
            # mandos: antes o ahora, mapa de atascos, reloj, leyenda y lupa
            caja("(movil ? 10 : 16 * u)", "(movil ? 10 : 16 * u)", "(movil ? 178 : 248 * u)", "(movil ? 36 : 42 * u)", 10),
            boton("epoca", "epocas", x=s("(movil ? 13 : 20 * u) + datum.v * (movil ? 86 : 120 * u)"), y=s("movil ? 13 : 20 * u"), width=s("movil ? 86 : 120 * u"), height=s("movil ? 30 : 34 * u"), fill=s(f"datum.v == ahora ? '{VERDE}' : 'transparent'")),
            {"type": "text", "from": {"data": "epocas"}, "interactive": False, "encode": {"update": {"x": s("(movil ? 56 : 80 * u) + datum.v * (movil ? 86 : 120 * u)"), "y": s("movil ? 28.5 : 37.5 * u"), "text": s("datum.t"), "font": v(LETRA), "fontSize": s("movil ? 12.5 : 15 * u"), "fontWeight": v(600), "align": v("center"), "baseline": v("middle"), "fill": s(f"datum.v == ahora ? '#FFFFFF' : '{TINTA2}'")}}},
            {"type": "rect", "name": "mapa", "from": {"data": "uno"}, "encode": {"update": {"x": s("movil ? 196 : 274 * u"), "y": s("movil ? 10 : 16 * u"), "width": s("movil ? 82 : 168 * u"), "height": s("movil ? 36 : 42 * u"), "cornerRadius": s("10 * u"), "cursor": v("pointer"), "fill": s("mapa ? '#FCE4E4' : '#FFFFFF'"), "stroke": s(f"mapa ? '#E0392E' : '{BORDE}'"), "opacity": s("ahora ? 1 : 0")}}},
            {"type": "symbol", "interactive": False, "encode": {"update": {"x": s("movil ? 210 : 294 * u"), "y": s("movil ? 28 : 37 * u"), "size": s("90 * u * u"), "fill": s("mapa ? '#E0392E' : 'transparent'"), "stroke": s("mapa ? '#E0392E' : '#8B969A'"), "strokeWidth": s("1.6 * u"), "opacity": s("ahora ? 1 : 0")}}},
            txt("movil ? 221 : 308 * u", "movil ? 28.5 : 37.5 * u", "movil ? 'Atascos' : 'Mapa de atascos'", "movil ? 12.5 : 15 * u", 600, s(f"mapa ? '#A3261D' : '{TINTA}'"), opacity=s("ahora ? 1 : 0")),
            caja("ancho - (movil ? 10 : 16 * u) - (movil ? 44 : 226 * u)", "movil ? 10 : 16 * u", "movil ? 44 : 226 * u", "movil ? 36 : 62 * u", 10, opacity=s("movil ? 0 : 1")),
            txt("ancho - 228 * u", "36 * u", "'11 de noviembre, ' + hora", "15 * u", 600, opacity=s("movil ? 0 : 1")),
            txt("ancho - 228 * u", "58 * u", "cuenta + ' pedidos desde las 18:00'", "14 * u", 400, TINTA2, opacity=s("movil ? 0 : 1")),
            caja("movil ? 10 : 16 * u", "alto - (movil ? 38 : 52 * u)", "movil ? 72 : ahora ? 372 * u : 296 * u", "movil ? 28 : 36 * u", 9),
            txt("46", "alto - 23.5", "movil ? hora : ''", "12.5", 600, al="center"),
            caja("88", "alto - 38", "ahora ? 182 : 170", "28", 9, opacity=s("movil ? 1 : 0")),
            {"type": "symbol", "from": {"data": "leyenda"}, "interactive": False, "encode": {"update": {"x": s("movil ? 101 + datum.xm : (34 + datum.x) * u"), "y": s("alto - (movil ? 24 : 34 * u)"), "size": s("ahora ? (movil ? 52 : 84 * u * u) : 0"), "fill": s(f"{json.dumps(ESTADO)}[datum.i]")}}},
            {"type": "text", "from": {"data": "leyenda"}, "interactive": False, "encode": {"update": {"x": s("movil ? 108 + datum.xm : (44 + datum.x) * u"), "y": s("alto - (movil ? 23.5 : 33.5 * u)"), "text": s("ahora ? (movil ? datum.tm : datum.t) : ''"), "font": v(LETRA), "fontSize": s("movil ? 12 : 14 * u"), "fill": v(TINTA), "baseline": v("middle")}}},
            caja("((ahora ? 372 : 296) + 26) * u", "alto - 52 * u", "308 * u", "36 * u", 9, opacity=s("ancho > 900 ? 1 : 0")),
            txt("((ahora ? 372 : 296) + 40) * u", "alto - 33.5 * u", "ancho > 900 ? '8 cámaras 3D con IA, 5 lecturas por segundo' : ''", "14 * u", 400, TINTA2),
            txt("movil ? 98 : 30 * u", "alto - (movil ? 23.5 : 33.5 * u)", "ahora ? '' : movil ? '6 personas, sin robots' : 'Seis personas con carro, sin robots'", "movil ? 12 : 14 * u"),
            {"type": "rect", "name": "lupa", "from": {"data": "lupas"}, "encode": {"update": {"x": s("ancho - 54 * u"), "y": s("alto - (138 - 40 * datum.k) * u"), "width": s("38 * u"), "height": s("38 * u"), "cornerRadius": s("9 * u"), "fill": v("#FFFFFF"), "stroke": v(BORDE), "cursor": v("pointer"), "opacity": s("movil ? 0 : 1")}}},
            {"type": "text", "from": {"data": "lupas"}, "interactive": False, "encode": {"update": {"x": s("ancho - 35 * u"), "y": s("alto - (138 - 40 * datum.k - 19) * u"), "text": s("datum.t"), "font": v(LETRA), "fontSize": s("(datum.k == 2 ? 13 : 21) * u"), "fontWeight": v(600), "align": v("center"), "baseline": v("middle"), "fill": v(TINTA), "opacity": s("movil ? 0 : 1")}}},
            # las esquinas, del color de la página: el contenedor no siempre recorta lo que hay dentro
            *([{"type": "path", "interactive": False, "encode": {"update": {"x": s(x), "y": s(y), "path": v(d), "fill": v(fondo)}}} for x, y, d in (
                ("0", "0", "M0,0H16A16,16,0,0,0,0,16Z"), ("ancho", "0", "M0,0V16A16,16,0,0,0,-16,0Z"), ("ancho", "alto", "M0,0H-16A16,16,0,0,0,0,-16Z"), ("0", "alto", "M0,0V-16A16,16,0,0,0,16,0Z"))] if fondo else []),
        ],
    }

if __name__ == "__main__":
    ims = imagenes(); e = json.dumps(especificacion(ims), ensure_ascii=False, separators=(",", ":"))
    (AQUI.parent / "web" / "datos" / "escena.json").write_text(e, encoding="utf-8")
    print(" · ".join(f"{k} {len(x['u']) // 1024}" for k, x in ims.items())); print(f"escena: {len(e) // 1024} KB, de ellos {sum(len(x['u']) for x in ims.values()) // 1024} de imágenes")
