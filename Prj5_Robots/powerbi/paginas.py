"""Las cuatro páginas del informe: qué hay en cada una, dónde va en el ordenador y en el móvil, y qué filtra a qué.

Cada página es una lista de objetos visuales (piezas.py). El menú de filtros y el panel de datos están en la misma página, ocultos: los
abren y los cierran los marcadores.
"""
from __future__ import annotations

import json

import actividad_vega
import escena_vega
from piezas import (ANTES, ATASCO, AVERIA, BORDE, CLARO, ESPERA, FONDO, LETRA, MARCHA, MEDIA, NOCHE, RADIO, SABADO, TINTA, TINTA2, VERDE, O, P, Columna, Serie, a_marcador, a_pagina, boton, col, contenedor,
                    cuando, de_medida, deneb, deslizador, en_movil, es, fichas, filtro, grafica, html, igual, en, matriz, med, rotulo, tabla, tarjeta, zona)

ANCHO, ALTO, MOVIL = 1920, 1080, 324
PAGINAS = [("resumen", "Resumen"), ("robots", "Robots"), ("horas", "Horas"), ("rentabilidad", "Rentabilidad")]
CON20 = ["jun", "jul", "ago", "sep", "oct", "nov"]
DESDE = ["mar", "abr", "may", *CON20]
SUPUESTOS = [("precio", "Hora de una persona", col("Hora de una persona", "Euros por hora"), 26.42, "De 16 a 44 euros. La media de España es 26,42 (INE)"), ("mantiene", "Mantenimiento al año", col("Mantenimiento", "Porcentaje al año"), 20, "Del 5 al 40 % del precio de los robots"),
             ("vida", "Vida de los robots", col("Años de vida", "Años"), 5, "De 3 a 10 años"), ("crece", "Crecen los pedidos al año", col("Crecimiento", "Crecimiento al año"), 7, "Del 0 al 20 %")]
MES, TURNO, PASILLO, ROBOT = col("Calendario", "Mes corto"), col("Turno", "Turno"), col("Pasillo", "Pasillo"), col("Robot", "Corto")
TURNOS = {"campo": TURNO, "colores": {"Mañana": VERDE, "Tarde": CLARO, "Noche": NOCHE, "Sábado": SABADO}}
KX = (124, 482, 839, 1197, 1554)                                                    # x de las cinco tarjetas de arriba
X = {n: i for i, (n, _) in enumerate(PAGINAS)}

con = lambda n: [filtro(f"con_{n}", "Calendario", "Con robots", [1])]                # solo los meses con robots (y los mismos de 2025)
blanca = lambda alt: contenedor(alt, "#FFFFFF", RADIO, BORDE, True)
interior = lambda alt: contenedor(alt, "#FBFCFC", 12, BORDE)
gris = lambda medida, nombre="2025": Serie(medida, nombre, ANTES, trazo=None, puntos=12, forma="longDash")


def kpi(nombre, i, medida, alt, filtra=True):
    return html(nombre, (KX[i], 98, 342, 134), 1100 + 10 * i, f"Tarjeta · {medida}", alt, filtros=con(nombre) if filtra else None)


# ------------------------------------------------------------------ lo que se repite en las cuatro páginas
def comunes(pag: str) -> list[dict]:
    n = X[pag]
    titulo = dict(PAGINAS)[pag]
    return [
        html("cabecera", (124, 20, 1772, 62), 1000, f"Cabecera · {titulo}", f"Título de la página {titulo} y filtros elegidos", contenedor(f"Título de la página {titulo} y filtros elegidos"), con("cabecera")),
        html("barra", (0, 0, 100, 1080), 4000, f"Navegación · {titulo}", "Menú de páginas", contenedor("Menú de páginas", "#FFFFFF", 0, BORDE)),
        zona("verFiltros", (1316, 30, 580, 42), 4005, a_marcador(f"{pag}Filtros", "Abrir el menú"), "Abrir el menú de filtros"),
        zona("menuAbre", (8, 18, 83, 67), 4010, a_marcador(f"{pag}Filtros", "Abrir el menú"), "Abrir el menú de filtros"),
        *(zona(f"ir{t}", (8, 105 + 73 * i, 83, 67), 4020 + i, a_pagina(p, f"Ir a {t}"), f"Ir a la página {t}") for i, (p, t) in enumerate(PAGINAS) if i != n),
        zona("datosAbre", (8, 995, 83, 67), 4030, a_marcador(f"{pag}Datos", "De dónde salen los datos"), "Ver de dónde salen los datos")]


PANEL = (100, 0, 352, ALTO)                                                          # el menú, pegado a la barra


def menu(pag: str) -> tuple[list[dict], list[dict], dict]:
    """El menú de filtros (o de supuestos) y el panel de datos. Devuelve los dos grupos y el sitio de cada pieza en el móvil."""
    M, Z = {}, 5000
    fondo = contenedor("Menú", "#FFFFFF", 0, "#D5DEE1")
    fondo["dropShadow"] = [O(P(show=True, color="#0A2A24", preset="Custom", angle=0, shadowDistance=8, shadowBlur=24, shadowSpread=0, transparency=84))]
    cab = lambda grupo, t: [rotulo(f"{grupo}Fondo", PANEL, Z, [[(" ", 8, TINTA, False)]], fondo, True), rotulo(f"{grupo}Titulo", (117, 22, 260, 42), Z + 1, [[(t, 16.5, TINTA, True)]], oculto=True),
                            boton(f"{grupo}Cierra", (389, 24, 38, 38), Z + 2, a_marcador(f"{pag}Cerrar", "Cerrar el menú"), "✕", "Cerrar el menú", 12.0, False, oculto=True)]
    nombre = lambda n, y, t, extra="": rotulo(n, (117, y, 318, 30), Z + 3, [[(t, 11.5, TINTA, True), *([("  " + extra, 11, TINTA2, False)] if extra else [])]], oculto=True)
    f = cab("filtros", "Supuestos" if pag == "rentabilidad" else "Filtros") + [zona("menuCierra", (8, 18, 83, 67), Z + 4, a_marcador(f"{pag}Cerrar", "Cerrar el menú"), "Cerrar el menú de filtros", True)]
    dentro = MOVIL - 28
    M.update(filtrosTitulo=(9, 8, 240, 40), filtrosCierra=(278, 8, 38, 38))
    if pag == "rentabilidad":
        for i, (n, t, campo, valor, alt) in enumerate(SUPUESTOS):
            f += [nombre(f"{n}Rotulo", 80 + 104 * i, t, {"mantiene": "% del precio", "crece": "%", "vida": "años", "precio": "euros"}[n]), deslizador(n, (121, 110 + 104 * i, 310, 62), Z + 10 + i, campo, valor, f"{t}. {alt}", f"Supuesto {n}", True)]
            M[f"{n}Rotulo"], M[n] = (9, 54 + 88 * i, 306, 28), (14, 80 + 88 * i, dentro, 58)
        f += [rotulo("supuestosNota", (117, 504, 318, 120), Z + 20, [[("Cambian la rentabilidad, el coste por pedido y hasta cuándo aguanta la nave. La inversión es lo que se gastó y no se mueve.", 11, TINTA2, False)]], oculto=True),
              boton("quitar", (124, 1016, 304, 44), Z + 21, a_marcador("rentabilidadPartida", "Volver a los de partida"), "Volver a los de partida", oculto=True)]
        M.update(supuestosNota=(9, 408, 306, 104), quitar=(14, 520, dentro, 44)); fin = 578
    else:
        f += [nombre("mesRotulo", 78, "Periodo", "2026"), fichas("mes", (121, 108, 310, 134), Z + 10, MES, 3, 3, "Meses de 2026", "Mes", CON20, filtros=con("mes"), oculto=True),
              boton("con20", (124, 246, 148, 38), Z + 11, a_marcador(f"{pag}Con20", "De junio a noviembre"), "Con los 20", "De junio a noviembre, con los 20 robots", radio=9, oculto=True),
              boton("desde", (279, 246, 149, 38), Z + 12, a_marcador(f"{pag}Desde", "De marzo a noviembre"), "Desde el primero", "De marzo a noviembre, desde que llegó el primero", radio=9, oculto=True),
              nombre("turnoRotulo", 300, "Turno"), fichas("turno", (121, 330, 310, 90), Z + 13, TURNO, 2, 2, "Turnos", "Turno", oculto=True)]
        M.update(mesRotulo=(9, 52, 306, 28), mes=(11, 80, dentro + 6, 128), con20=(14, 212, 144, 38), desde=(166, 212, 144, 38), turnoRotulo=(9, 260, 306, 28), turno=(11, 288, dentro + 6, 88)); fin = 440
        if pag == "robots":
            f += [nombre("pasilloRotulo", 436, "Pasillo"), fichas("pasillo", (121, 466, 310, 44), Z + 14, PASILLO, 1, 6, "Pasillos", None, filtros=[filtro("es_pasillo", "Pasillo", "Es pasillo", [1])], oculto=True),
                  nombre("robotRotulo", 526, "Robot", "uno, o ninguno para verlos todos"), fichas("robot", (121, 556, 310, 164), Z + 15, ROBOT, 4, 5, "Robots", None, varios=False, tam=10.5, oculto=True)]
            M.update(pasilloRotulo=(9, 386, 306, 28), pasillo=(11, 414, dentro + 6, 44), robotRotulo=(9, 468, 306, 28), robot=(11, 496, dentro + 6, 160)); fin = 720
        f += [boton("quitar", (124, 1016, 304, 44), Z + 21, a_marcador(f"{pag}Quitar", "Quitar los filtros"), "Quitar filtros", oculto=True)]
        M["quitar"] = (14, fin - 58, dentro, 44)
    M["filtrosFondo"] = (0, 0, MOVIL, fin)
    d = cab("datos", "Los datos") + [zona("datosBarra", (8, 995, 83, 67), Z + 4, a_marcador(f"{pag}Cerrar", "Cerrar"), "Cerrar el panel de datos", True),
                                     html("datosTexto", (124, 78, 304, 940), Z + 5, "De dónde sale todo", "De dónde salen los datos, cómo se mide y las fuentes", contenedor("De dónde salen los datos, cómo se mide y las fuentes"), oculto=True)]
    M.update(datosFondo=(0, 0, MOVIL, 1010), datosTitulo=(9, 8, 240, 40), datosCierra=(278, 8, 38, 38), datosTexto=(14, 54, dentro, 946))
    return f, d, M


# ------------------------------------------------------------------ gráficas que salen en más de una página
def dinero(nombre, caja, grande: bool) -> dict:
    n = (("Real, hasta noviembre de 2026", "Previsión, si todo sigue igual", "Estudio previo", "Momentos clave") if grande else ("Real", "Previsión", "Estudio", "Se recupera"))
    v = [Serie("Dinero según el estudio", n[2], ANTES, 2.0, "dotted", rotulo="Etiqueta del estudio" if grande else None, letra=TINTA2), Serie("Previsión", n[1], VERDE, 2.5, "dashed"), Serie("Real", n[0], VERDE, 3.5),
         Serie("Hitos del dinero" if grande else "Punto de recuperación", n[3], VERDE, trazo=None, puntos=9, rotulo="Etiqueta de los hitos" if grande else "Etiqueta de la recuperación", tapa=True)]
    t = "Dinero acumulado desde que se pagaron los robots" if grande else "Dinero acumulado"
    return grafica("lineChart", nombre, caja, 1600, tarjeta(f"{t}: lo real hasta noviembre de 2026, la previsión y lo que decía el estudio. Se recupera en junio de 2029", t), v, [col("Caja", "Fecha")], cero=True,
                   x=dict(axisType="Scalar"), vertical=dict(start=-1000000.0 if grande else -900000.0, end=700000.0 if grande else 600000.0, labelDisplayUnits=1000.0, labelPrecision=0), valores=dict(fontSize=11.5) if grande else None)


# ------------------------------------------------------------------ las páginas
def resumen() -> list[dict]:
    z = 1200
    tres = [("dec1", "Más robots", 549, a_pagina("rentabilidad", "Ver la rentabilidad"), "No comprar más robots por ahora"), ("dec2", "R-07", 631, a_marcador("verR07", "Ver el R-07"), "Llevar el R-07 al servicio técnico"),
            ("dec3", "La noche", 712, a_pagina("horas", "Ver las horas"), "Dejar la noche solo para los picos")]
    return [
        kpi("kpiPedidos", 0, "Pedidos por hora", "Pedidos por hora, antes y ahora"), kpi("kpiPersona", 1, "Pedidos por persona y hora", "Pedidos por persona y hora, antes y ahora"), kpi("kpiHoras", 2, "Horas de persona", "Horas de persona, antes y ahora"),
        kpi("kpiCoste", 3, "Coste por pedido", "Coste por pedido, antes y ahora"), kpi("kpiRecuperado", 4, "Inversión recuperada", "Parte de la inversión que ya se ha recuperado", False),
        nave("escena", False),
        tabla("estudio", (1316, 248, 580, 236), z + 10, tarjeta("Lo que decía el estudio previo y lo que ha pasado", de_medida("Título de la comparativa"), relleno=(14, 14, 8, 10)), [
            Columna(col("Comparativa", "Indicador"), "\u00a0", "Left"), Columna(med("Según el estudio"), "Estudio", letra=TINTA2), Columna(med("Lo que ha pasado"), "Real"), Columna(med("Diferencia"), "Diferencia", letra=TINTA2),
            Columna(med("Semáforo del estudio"), "\u00a0", "Left", tinte="Color de la diferencia")], 2, orden=[col("Comparativa", "Indicador")], filtros=con("estudio")),
        rotulo("decidir", (1316, 500, 580, 304), z + 20, [[("Qué decidir ahora", 13.5, TINTA, True)]], contenedor("Qué decidir ahora", "#FFFFFF", RADIO, BORDE, True, (10, 10, 0, 13))),
        *(html(n, (1335, y, 542, 74), z + 21 + i, f"Decisión · {m}", t, interior(t)) for i, (n, m, y, _, t) in enumerate(tres)), *(zona(f"{n}Ir", (1335, y, 542, 74), 3000 + i, a, t) for i, (n, _, y, a, t) in enumerate(tres)),
        grafica("lineChart", "ritmo", (124, 820, 431, 238), z + 30, tarjeta("Pedidos por hora de cada mes, en 2025 y en 2026", "Pedidos por hora"),
                [Serie("Pedidos por hora 2026", "2026", VERDE, 3.0, puntos=6, rotulo="Etiqueta del ritmo 2026"), Serie("Pedidos por hora 2025", "2025", ANTES, rotulo="Etiqueta del ritmo 2025", letra=TINTA2)], [MES], vertical=dict(end=500.0)),
        grafica("lineStackedColumnComboChart", "horasMes", (571, 820, 431, 238), z + 31, tarjeta("Horas de persona de cada mes de 2026 por turno, frente a las de 2025", "Horas de persona"),
                [Serie("Horas de persona 2026", "2026", VERDE)], [MES], [gris("Horas de persona 2025")], TURNOS),
        grafica("lineStackedColumnComboChart", "costeMes", (1018, 820, 431, 238), z + 32, tarjeta("Coste de cada pedido en 2026, personas y robots, frente al de 2025", "Coste por pedido, en euros"),
                [Serie("Personas", "Personas", VERDE), Serie("Robots", "Robots", CLARO)], [MES], [gris("Coste por pedido 2025")], vertical=dict(end=0.9, labelPrecision=1)),
        dinero("dineroMini", (1465, 820, 431, 238), False),
        *(deslizador(n, (1900, 1070, 10, 10), 90 + i, campo, valor, t, f"Supuesto {n}", True) for i, (n, t, campo, valor, _) in enumerate(SUPUESTOS))]


def nave(nombre, robots: bool) -> dict:
    alt = "La nave en isométrica durante cinco minutos del 11 de noviembre: los robots y las personas, el reloj, los pedidos servidos y el atasco de cada pasillo" + (". Toca un robot para ver solo sus datos" if robots else "")
    spec = escena_vega.especificacion(IMAGENES, robots, FONDO)
    return deneb(nombre, (124, 248, 1176, 556), 1200, spec, [*(col("Escena", c) for c in ("Nave", "Tipo", "Número", "Paso", "Ruta")), med("Valor en la escena")], contenedor(alt, "#C9CBCB", RADIO, BORDE, True), con(nombre), robots)


def robots() -> list[dict]:
    z = 1200
    estados = [Serie("Horas trabajando", "Trabajando", MARCHA), Serie("Horas esperando", "Esperando a una persona", ESPERA), Serie("Horas atascado", "Atascado", ATASCO), Serie("Horas averiado", "Averiado", AVERIA)]
    minutos = [Serie("Minutos trabajando", "Trabajando", MARCHA, valores=True, letra="#04241B", lado="InsideCenter", formato='#,0.0 "min"'), Serie("Minutos esperando", "Esperando a una persona", ESPERA, valores=True, letra="#3A2500", lado="InsideCenter", formato='#,0.0 "min"'),
               Serie("Minutos atascado", "Atascado", ATASCO, valores=True, letra="#FFFFFF", lado="InsideCenter", formato='#,0.0 "min"')]
    lista = tarjeta("Lo último que ha pasado en la nave, a la vez que en la imagen", "Qué va pasando en la nave", "11 de noviembre de 2026", aire=8)
    return [
        kpi("kpiRobotPedidos", 0, "Pedidos por robot y hora", "Pedidos por robot y hora"), kpi("kpiServicio", 1, "Robots en servicio", "Parte de los turnos en los que los robots han estado en servicio"),
        grafica("barChart", "horaRobot", (839, 98, 1057, 134), 1120, tarjeta("Minutos de cada hora que un robot pasa trabajando, esperando a una persona y atascado", de_medida("Título de la hora del robot"), relleno=(10, 18, 8, 18), tam=11.5, aire=0, letra=LETRA, tinta=TINTA2), minutos,
                x=dict(show=False, innerPadding=0), vertical=dict(show=False, end=60.0, gridlineShow=False), valores=dict(fontSize=12.0, labelPrecision=1), filtros=con("horaRobot"), radio=8),
        nave("escena", True),
        html("fichaRobot", (1316, 248, 580, 208), z + 10, "Ficha del robot", "Ficha del robot elegido o, si no hay ninguno, del que menos ha estado en servicio", filtros=con("fichaRobot")),
        deneb("actividad", (1316, 472, 580, 332), z + 11, actividad_vega.especificacion(), [col("Actividad", c) for c in actividad_vega.CAMPOS], lista, [filtro("actividad2026", "Actividad", "Nave", [1])]),
        grafica("columnChart", "porRobot", (124, 820, 1057, 238), z + 20, tarjeta("Horas de cada robot: trabajando, esperando, atascado y averiado", "Horas de cada robot, toca uno para ver solo ese"), estados, [ROBOT], filtros=con("porRobot")),
        matriz("atascos", (1197, 820, 699, 238), z + 21, tarjeta("Minutos de robot parado en cada pasillo y hora del día", "Atascos por pasillo y hora: minutos de robot parado", relleno=(14, 16, 8, 16), aire=6), PASILLO, col("Hora", "Hora"),
               Columna(med("Minutos parados por hora"), "Minutos", "Center", tinte="Color de la letra del atasco", fondo="Color del atasco"), 3, 10.0, rejilla=True, filtros=[filtro("solo_pasillos", "Pasillo", "Es pasillo", [1]), *con("atascos")])]


def horas() -> list[dict]:
    z = 1200
    año = col("Calendario", "Año")
    return [
        kpi("kpiHoras", 0, "Horas de persona", "Horas de persona, antes y ahora"), kpi("kpiAhorradas", 1, "Horas ahorradas", "Horas de persona ahorradas"), kpi("kpiRobots", 2, "Horas trabajadas por los robots", "Horas trabajadas por los robots"),
        kpi("kpiKm", 3, "Kilómetros por persona y turno", "Kilómetros andados por persona y turno, antes y ahora"), kpi("kpiMismoDia", 4, "Pedidos servidos el mismo día", "Pedidos servidos el mismo día, antes y ahora"),
        grafica("lineStackedColumnComboChart", "mesAMes", (124, 248, 1176, 502), z, tarjeta("Horas de persona de cada mes por turno, de enero de 2025 a noviembre de 2026, y las que habrían hecho falta sin robots", "Horas de persona por turno, mes a mes"), [Serie("Horas de persona", "Horas", VERDE)],
                [año, MES], [Serie("Horas que habrían hecho falta", "Horas que habrían hecho falta sin robots", "#6B787D", 2.5, "dashed", rotulo="Etiqueta de robots que llegan")], TURNOS, vertical=dict(end=5000.0), radio=4),
        grafica("barChart", "horaPersona", (1316, 248, 580, 262), z + 10, tarjeta("Minutos de cada hora que una persona pasa andando, cogiendo artículos y en el puesto o esperando, en 2025 y en 2026", "En qué se le va la hora a una persona, en minutos"), [
            Serie("Minutos andando", "Andando", ANTES, valores=True, lado="InsideCenter"), Serie("Minutos cogiendo artículos", "Cogiendo artículos", VERDE, valores=True, letra="#FFFFFF", lado="InsideCenter"),
            Serie("Minutos en el puesto o esperando", "En el puesto o esperando", "#D9E1E3", valores=True, lado="InsideCenter")], [año], x=dict(labelColor=TINTA, fontFamily=MEDIA, fontSize=11.5, innerPadding=20), vertical=dict(show=False, end=60.0, gridlineShow=False),
                valores=dict(fontSize=11.5, labelPrecision=1), filtros=con("horaPersona"), radio=6),
        html("cambio", (1316, 526, 580, 224), z + 11, "Qué ha cambiado en la hora", "Lo que ha cambiado en cada hora de una persona", filtros=con("cambio")),
        grafica("clusteredColumnChart", "porTurno", (124, 766, 580, 292), z + 20, tarjeta("Pedidos por persona y hora en cada turno, en 2025 y en 2026", "Pedidos por persona y hora, por turno"), [
            Serie("Pedidos por persona y hora 2025", "2025", ANTES, valores=True, letra=TINTA2, lado="OutsideEnd"), Serie("Pedidos por persona y hora 2026", "2026", VERDE, valores=True, lado="OutsideEnd")], [TURNO], x=dict(innerPadding=45), vertical=dict(show=False, gridlineShow=False),
                valores=dict(labelPrecision=0), filtros=con("porTurno"), radio=4),
        grafica("lineChart", "mismoDia", (720, 766, 580, 292), z + 21, tarjeta("Parte de los pedidos que se sirven el mismo día, mes a mes, en 2025 y en 2026", "Pedidos servidos el mismo día"), [
            Serie("Servidos el mismo día 2026", "2026", VERDE, 3.0, rotulo="Etiqueta de servidos 2026", lado="Under"), Serie("Servidos el mismo día 2025", "2025", ANTES, rotulo="Etiqueta de servidos 2025", lado="Under", letra=TINTA2)], [MES], vertical=dict(end=1.0, labelPrecision=0)),
        grafica("columnChart", "ahorradas", (1316, 766, 580, 292), z + 22, tarjeta("Horas ahorradas cada mes desde que llegó el primer robot, contando todos los turnos", "Horas ahorradas cada mes, con todos los turnos"), [Serie("Horas ahorradas", "Horas ahorradas", VERDE, valores=True, lado="OutsideEnd")], [MES], leyenda=False,
                valores=dict(labelPrecision=0), filtros=[filtro("ahorradas2026", "Calendario", "Año", [2026]), *con("ahorradas")], tonos=[(cuando(MES, m), "#A5CDBE") for m in ("mar", "abr", "may")], radio=4)]


def rentabilidad() -> list[dict]:
    z = 1200
    nada = "Rentabilidad, no depende de los filtros"
    return [
        kpi("kpiInversion", 0, "Inversión", "Inversión total frente al presupuesto", False), kpi("kpiAhorro", 1, "Ahorro neto al mes", "Ahorro neto al mes", False), kpi("kpiHasta", 2, "Recuperado hasta noviembre", "Recuperado hasta noviembre", False),
        kpi("kpiCuando", 3, "Se recupera en", "Mes en el que se recupera la inversión", False), kpi("kpiCinco", 4, "Resultado a cinco años", "Resultado a cinco años", False),
        dinero("dinero", (124, 248, 1176, 458), True),
        tabla("partidas", (1316, 248, 580, 458), z + 10, tarjeta("Presupuesto y gasto de cada partida de la inversión, en euros", "En qué se ha ido la inversión, en euros", relleno=(14, 14, 10, 10)), [
            Columna(col("Inversión", "Partida"), "Partida", "Left"), Columna(med("Presupuesto"), "Presupuesto", letra=TINTA2), Columna(med("Gastado"), "Gastado"), Columna(med("Diferencia con el presupuesto"), "Diferencia", letra=TINTA2),
            Columna(med("Semáforo de la inversión"), "\u00a0", "Left", tinte="Color de la inversión")], 14, total="Total", orden=[col("Inversión", "Partida")]),
        matriz("plazos", (124, 722, 520, 336), z + 20, tarjeta("Resultado a uno, tres y cinco años, en euros", "A corto y a largo plazo, en euros", relleno=(14, 16, 10, 10)), col("Conceptos", "Concepto"), col("Plazos", "Plazo"), Columna(med("Resultado por plazo"), "Euros", tinte="Color del resultado"), 16, total="Resultado"),
        grafica("lineChart", "porQue20", (660, 722, 431, 336), z + 21, tarjeta("Pedidos por hora que calculó el estudio con cada número de robots y lo que se ha medido con 20", "Por qué fueron 20", "Pedidos por hora"), [
            Serie("Calculado por el estudio", "Lo que calculó el estudio", ANTES, 3.0), Serie("Medido con 20 robots", "Lo medido", VERDE, trazo=None, puntos=10, rotulo="Etiqueta de lo medido", lado="Under", tapa=True)], [col("Curva", "Robots")],
                x=dict(axisType="Scalar", start=0.0, end=40.0, showAxisTitle=True, titleText="Robots con seis personas", titleColor=TINTA2, titleFontSize=11.0, titleFontFamily=LETRA), vertical=dict(end=500.0)),
        tabla("opciones", (1107, 722, 789, 336), z + 22, tarjeta("Formas de sacar más pedidos: cuántos más al día, cuánto cuesta cada uno y hasta cuándo aguanta la nave", "Si hay que sacar más pedidos", de_medida("Título de las opciones"), relleno=(14, 16, 8, 10)), [
            Columna(col("Opciones", "Opción"), "Opción", "Left", ancho=194), Columna(col("Opciones", "Detalle"), "Cómo", "Left", TINTA2, 240), Columna(med("Pedidos de más al día"), "Más al día", ancho=100),
            Columna(med("Coste de cada pedido de más"), "Coste de cada uno", ancho=114, barras="#BFE0D4"), Columna(med("Aguanta hasta"), "Aguanta hasta", ancho=113)], 12, 10.5, corta=True, orden=[col("Opciones", "Opción")])]


# ------------------------------------------------------------------ móvil: una columna de 304, de arriba abajo
FILAS = {
    "resumen": [("cabecera", 118), ("barra", 44), ("escena", 234), ("kpiPedidos", "kpiPersona", 132), ("kpiHoras", "kpiCoste", 132), ("kpiRecuperado", 122), ("estudio", 268), ("decidir", 376), ("ritmo", 216), ("horasMes", 244), ("costeMes", 226), ("dineroMini", 244)],
    "robots": [("cabecera", 118), ("barra", 44), ("escena", 234), ("kpiRobotPedidos", "kpiServicio", 132), ("horaRobot", 150), ("fichaRobot", 292), ("actividad", 326), ("porRobot", 250), ("atascos", 236)],
    "horas": [("cabecera", 118), ("barra", 44), ("mesAMes", 326), ("kpiHoras", "kpiAhorradas", 132), ("kpiRobots", "kpiKm", 132), ("kpiMismoDia", 144), ("horaPersona", 236), ("cambio", 292), ("porTurno", 232), ("mismoDia", 226), ("ahorradas", 226)],
    "rentabilidad": [("cabecera", 118), ("barra", 44), ("dinero", 312), ("kpiInversion", "kpiAhorro", 132), ("kpiHasta", "kpiCuando", 132), ("kpiCinco", 122), ("opciones", 380), ("partidas", 330), ("plazos", 210), ("porQue20", 254)]}


def sitios_movil(pag: str) -> dict:
    """Sitio de cada pieza en el móvil, sin contar el menú."""
    S, y = {}, 10
    for *quien, alto in FILAS[pag]:
        w = (304 - 8 * (len(quien) - 1)) // len(quien)
        for i, n in enumerate(quien):
            S[n] = (10 + i * (w + 8), y, w, alto)
        y += alto + 8
    x, y, _, h = S["cabecera"]
    S["verFiltros"], S["datosAbre"] = (x, y + h - 41, 250, 41), (x + 258, y + h - 41, 46, 41)
    for i, (p, t) in enumerate(PAGINAS):
        if p != pag:
            S[f"ir{t}"] = (x + 76 * i, S["barra"][1], 76, 44)
    if pag == "resumen":
        y = S["decidir"][1]
        for i in range(3):
            S[f"dec{i + 1}"] = S[f"dec{i + 1}Ir"] = (18, y + 42 + 110 * i, 288, 104)
    return S


TABLAS_MOVIL = {                                                                     # columnas que tienen que caber en 298
    "estudio": ([("Comparativa.Indicador", 74), ("Medidas.Según el estudio", 67), ("Medidas.Lo que ha pasado", 67), ("Medidas.Diferencia", 66), ("Medidas.Semáforo del estudio", 24)], 1),
    "partidas": ([("Inversión.Partida", 82), ("Medidas.Presupuesto", 75), ("Medidas.Gastado", 57), ("Medidas.Diferencia con el presupuesto", 65), ("Medidas.Semáforo de la inversión", 19)], 3),
    "opciones": ([("Opciones.Opción", 75), ("Opciones.Detalle", 71), ("Medidas.Pedidos de más al día", 41), ("Medidas.Coste de cada pedido de más", 51), ("Medidas.Aguanta hasta", 60)], 3),
    "plazos": ([("Conceptos.Concepto", 82), ("Medidas.Resultado por plazo", 72)], 5)}
SIN_LEYENDA = {                                                                      # la leyenda no cabe en una línea: se explica con palabras
    "horaRobot": "Trabajando, esperando y atascado", "porRobot": "Trabajando, esperando, atascado y averiado", "horaPersona": "Andando, cogiendo artículos y en el puesto o esperando",
    "dinero": "Línea continua, lo real; de rayas, la previsión; de puntos, el estudio", "dineroMini": "Línea continua, lo real; de rayas, la previsión; de puntos, el estudio"}
CON_NOTA = {"horasMes": "Raya gris: el total de 2025", "mesAMes": "De rayas, las que habrían hecho falta sin robots"}


def movil(pag: str, objetos: list[dict], menu_: dict) -> dict:
    """nombre → mobile.json. Lo que no está aquí no sale en el móvil."""
    S, sale = {**sitios_movil(pag), **{k: v for k, v in menu_.items() if v}}, {}
    for v in objetos:
        n, z = v["name"], v["position"]["z"]
        if n not in S:
            continue
        cont, obj = {}, {}
        base = v["visual"]["visualContainerObjects"]
        if n == "barra":
            cont = {"border": [O(P(show=True, color=BORDE, radius=14.0, width=1.0))]}
        elif v["visual"]["visualType"] in ("lineChart", "barChart", "columnChart", "clusteredColumnChart", "lineStackedColumnComboChart", "tableEx", "pivotTable"):
            cont = {"padding": [O(P(top=11.0, right=10.0, bottom=8.0, left=12.0 if "Chart" in v["visual"]["visualType"] else 4.0))]}
        o = v["visual"]["objects"]
        if n in TABLAS_MOVIL:
            anchos, aire = TABLAS_MOVIL[n]
            cont = {"padding": [O(P(top=11.0, right=3.0, bottom=6.0, left=3.0))]}
            cab = {**o["columnHeaders"][0]["properties"], **P(fontSize=8.5, wordWrap=True, autoSizeColumnWidth=False)}
            val = [{**e, "properties": {**e["properties"], **(P(fontSize=9.0, wordWrap=True) if "fontSize" in e["properties"] else {})}} for e in o["values"]]
            obj = {"grid": [O({**o["grid"][0]["properties"], **P(rowPadding=aire)})], "columnHeaders": [O(cab)], "values": val, "columnWidth": [O(P(value=float(w)), {"metadata": c}) for c, w in anchos]}
        if n == "plazos":
            obj["rowHeaders"] = [O({**o["rowHeaders"][0]["properties"], **P(fontSize=9.0, wordWrap=True)})]
        if n == "atascos":                                                           # 16 horas: se desliza de lado
            obj = {"grid": [O({**o["grid"][0]["properties"], **P(rowPadding=2)})]}
        if n in ("ritmo", "horasMes", "costeMes", "mismoDia", "ahorradas", "mesAMes"):   # los doce meses, con su nombre entero; con 23, se abre por el final y se desliza
            obj["categoryAxis"] = [O({**o["categoryAxis"][0]["properties"], **P(fontSize=8.0), **(P(initialScrollPosition="end") if n == "mesAMes" else {})})]
        if n == "ahorradas":
            obj["valueAxis"] = [O({**o["valueAxis"][0]["properties"], **P(show=False, gridlineShow=False)})]
        if n == "dinero":                                                            # sin sitio para dos rótulos juntos al final
            obj["labels"] = [O({**e["properties"], **P(enableValueDataLabel=False)}, e["selector"]) if e.get("selector", {}).get("metadata") == "Medidas.Dinero según el estudio" and "data" not in e["selector"]
                             else O({**e["properties"], **(P(fontSize=9.5) if "fontSize" in e["properties"] else {})}, e.get("selector")) for e in o["labels"]]
        if n in SIN_LEYENDA:
            obj["legend"] = [O({**o["legend"][0]["properties"], **P(show=False)})]
        if base.get("title", [{}])[0].get("properties", {}).get("show", {}).get("expr", {}).get("Literal", {}).get("Value") == "true":
            cont["title"] = [O({**base["title"][0]["properties"], **P(fontSize=11.5, titleWrap=True)})]
            if "text" in base["subTitle"][0]["properties"]:
                cont["subTitle"] = [O({**base["subTitle"][0]["properties"], **P(fontSize=9.5, titleWrap=True)})]
            elif n in SIN_LEYENDA or n in CON_NOTA:
                cont["subTitle"] = [O(P(show=True, text=SIN_LEYENDA.get(n) or CON_NOTA[n], fontColor=TINTA2, fontSize=9.5, fontFamily=LETRA, bold=False, alignment="left", titleWrap=True))]
        sale[n] = en_movil(v, S[n], z, cont=cont, objetos=obj)
    return sale


# ------------------------------------------------------------------ qué no filtra a qué
def sin_filtrar(pag: str, objetos: list[dict]) -> list[tuple[str, str]]:
    """Pares (origen, destino) sin interacción. Por defecto, en Power BI todo filtra a todo."""
    tipo = {v["name"]: v["visual"]["visualType"] for v in objetos}
    datos = [n for n, t in tipo.items() if t not in ("actionButton", "textbox")]
    mandos = [n for n, t in tipo.items() if t in ("slicer", "advancedSlicerVisual")]
    vistas = [n for n in datos if n not in mandos]
    pares = set()
    fijas = {"resumen": ["kpiRecuperado", "dec1", "dec2", "dec3", "dineroMini"], "horas": ["ahorradas"], "robots": [], "rentabilidad": []}[pag]           # no dependen del periodo ni del turno
    if pag != "rentabilidad":
        pares |= {(m, f) for m in ("mes", "turno", "pasillo", "robot") if m in mandos for f in fijas}
        pares |= {("mes", g) for g in ("ritmo", "horasMes", "costeMes", "mesAMes", "mismoDia") if g in datos}                                       # enseñan todos los meses
    if pag == "robots":
        pares |= {("robot", "porRobot"), ("escena", "porRobot"), ("escena", "atascos")}
    deja = {"porRobot": {"cabecera", "kpiRobotPedidos", "kpiServicio", "horaRobot", "escena", "fichaRobot"}, "atascos": {"escena"}, "porTurno": {"cabecera", "kpiHoras", "kpiAhorradas", "kpiRobots", "kpiKm", "mesAMes", "horaPersona", "cambio"},
            "escena": {"cabecera", "kpiRobotPedidos", "kpiServicio", "horaRobot", "fichaRobot"} if pag == "robots" else set()}
    for o in vistas:                                                                 # una gráfica solo filtra lo que se ha pensado que filtre
        if tipo[o].startswith("htmlContent") or o == "actividad":
            continue
        pares |= {(o, d) for d in datos if d != o and d not in deja.get(o, set())}
    return sorted(pares)


IMAGENES = None


def todas() -> list[tuple[str, str, list[dict], list[dict], list[dict], dict]]:
    """(página, título, contenido, menú de filtros, panel de datos, móvil) de cada página."""
    global IMAGENES
    IMAGENES = IMAGENES or escena_vega.imagenes()
    sale = []
    for (p, t), f in zip(PAGINAS, (resumen, robots, horas, rentabilidad)):
        filtros_, datos_, sitios = menu(p)
        objetos = [*comunes(p), *f()]
        sale.append((p, t, objetos, filtros_, datos_, movil(p, [*objetos, *filtros_, *datos_], sitios)))
    return sale
