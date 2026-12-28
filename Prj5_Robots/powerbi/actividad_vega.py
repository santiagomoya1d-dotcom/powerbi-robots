"""Lo que va pasando en la nave, como especificación de Vega 6 para Deneb. Usa el mismo reloj que la nave (escena_vega.py), así que van a la vez.

Datos: la tabla Actividad, con las columnas Segundo, Hora, Tipo (0 normal, 1 aviso, 2 atasco), Qué y Detalle.
"""
import json

from escena_vega import ESTADO, LETRA, PAUSA, POR, TINTA, TINTA2, VUELTA, s, v

CAMPOS = ["Segundo", "Hora", "Tipo", "Qué", "Detalle"]


def especificacion() -> dict:
    y = lambda mas: s(f"(datum.i - 1) * paso + {mas}")
    # en el móvil la hora va encima de cada suceso, porque al lado no cabe
    texto = lambda campo, x, alto, en_movil, tam, peso, color, lado="left", limite="ancho - 104": {"type": "text", "from": {"data": "visto"}, "encode": {"enter": {"font": v(LETRA), "baseline": v("middle")}, "update": {
        "x": s(f"movil ? 24 : {x}"), "y": y(f"(movil ? {en_movil} : {alto})"), "align": s(f"movil ? 'left' : '{lado}'"), "text": s(f"datum['{campo}']"), "fontSize": s(f"movil ? {tam - 1.5} : {tam}"), "fontWeight": v(peso), "fill": v(color), "limit": s(f"movil ? ancho - 26 : {limite}")}}}
    return {
        "$schema": "https://vega.github.io/schema/vega/v6.json", "description": "Los últimos sucesos de la nave, del más nuevo al más antiguo. Datos ficticios, de una simulación.",
        "background": "#FFFFFF", "padding": 0, "autosize": "none", "width": s("denebContainer.width"), "height": s("denebContainer.height"),
        "signals": [
            {"name": "ancho", "update": "denebContainer.width"}, {"name": "alto", "update": "denebContainer.height"}, {"name": "movil", "update": "ancho < 420"},
            {"name": "filas", "update": "clamp(floor(alto / (movil ? 58 : 50)), 3, 7)"}, {"name": "paso", "update": "alto / filas"},
            {"name": "reloj", "init": "now()", "on": [{"events": {"type": "timer", "throttle": 250}, "update": "now()"}]},
            {"name": "ts", "update": f"min((reloj / 1000) % {VUELTA + PAUSA}, {VUELTA} - 0.001) * {POR}"}],
        "data": [{"name": "dataset"}, {"name": "visto", "source": "dataset", "transform": [
            {"type": "filter", "expr": "datum.Segundo <= ts"}, {"type": "window", "sort": {"field": "Segundo", "order": "descending"}, "ops": ["row_number"], "as": ["i"]}, {"type": "filter", "expr": "datum.i <= filas"}]}],
        "marks": [
            {"type": "rule", "from": {"data": "visto"}, "encode": {"update": {"x": v(8), "x2": v(8), "y": y(20), "y2": y("paso + 2"), "stroke": v("#DCE3E5"), "strokeWidth": v(1.5), "opacity": s("datum.i < filas ? 1 : 0")}}},
            {"type": "symbol", "from": {"data": "visto"}, "encode": {"update": {"x": v(8), "y": y(11), "size": v(100), "fill": s(f"{json.dumps(ESTADO)}[datum.Tipo]")}}},
            texto("Qué", "26", 11, 26, 15.5, 600, TINTA), texto("Detalle", "26", 32, 43, 15, 400, TINTA2, limite="ancho - 30"), texto("Hora", "ancho - 2", 11, 9, 15, 400, TINTA2, "right", "90")]}


if __name__ == "__main__":
    print(json.dumps(especificacion(), ensure_ascii=False)[:400])
