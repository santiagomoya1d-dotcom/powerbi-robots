"""Medidas DAX del informe. Hacen las mismas cuentas que la web (web/cuentas_caso.js).

Carpetas: 1 La nave · 2 El dinero · 3 El estudio · 4 Los robots · 5 Qué hacer · 6 Gráficas · 7 Textos · 8 Tarjetas.
Las que terminan en 2026 o 2025 son la misma medida en cada año, con los mismos meses y turnos: ahora y antes.
Cada tarjeta HTML es una medida y un visual: la caja (fondo, borde, esquinas) la pone el visual y la medida, el contenido.
"""
from __future__ import annotations

from typing import NamedTuple

from dax import MESES, D, ancho, eur, html, ico, lit, mes_corto, mes_largo, num, pct


class Medida(NamedTuple):
    nombre: str
    expr: str
    carpeta: str
    formato: str | None = None
    descripcion: str = ""
    oculta: bool = False


MEDIDAS: list[Medida] = []
NAVE, DINERO, ESTUDIO, ROBOTS, HACER, GRAFICAS, TEXTOS, TARJETAS = "1 La nave", "2 El dinero", "3 El estudio", "4 Los robots", "5 Qué hacer", "6 Gráficas", "7 Textos", "8 Tarjetas"
VERDE, AMBAR, ROJO = "#0DA97A", "#F8A408", "#E0392E"


def medida(nombre, expr, carpeta, formato=None, descripcion="", oculta=False):
    MEDIDAS.append(Medida(nombre, expr.strip("\n"), carpeta, formato, descripcion, oculta))


# =================================================================== 1 · La nave
medida("Pedidos", "SUM ( Registro[Pedidos] )", NAVE, "#,0", "Pedidos servidos.")
medida("Número de turnos", "COUNTROWS ( Registro )", NAVE, "#,0", "Turnos trabajados.")
medida("Horas de persona", "48 * COUNTROWS ( Registro )", NAVE, "#,0", "Horas trabajadas por el equipo: seis personas por turno y ocho horas cada una.")
medida("Pedidos por hora", "DIVIDE ( SUM ( Registro[Pedidos] ), SUM ( Registro[Horas activas] ) )", NAVE, "#,0", "Pedidos que saca la nave en una hora con pedidos por hacer.")
medida("Pedidos por persona y hora", "DIVIDE ( [Pedidos], [Horas de persona] )", NAVE, "#,0.0", "Pedidos entre todas las horas pagadas del equipo.")
medida("Kilómetros por persona y turno", "DIVIDE ( SUM ( Registro[Kilómetros] ), 6 * COUNTROWS ( Registro ) )", NAVE, "#,0.0", "Lo que anda cada persona en un turno, según las cámaras.")
medida("Minutos andando", "10 * DIVIDE ( SUM ( Registro[Horas andando] ), SUM ( Registro[Horas activas] ) )", NAVE, "#,0.0", "De cada hora de una persona, los minutos que pasa andando.")
medida("Minutos cogiendo artículos", "10 * DIVIDE ( SUM ( Registro[Horas cogiendo] ), SUM ( Registro[Horas activas] ) )", NAVE, "#,0.0", "De cada hora de una persona, los minutos que pasa cogiendo artículos.")
medida("Minutos en el puesto o esperando", "IF ( NOT ISBLANK ( [Minutos andando] ), MAX ( 0, 60 - [Minutos andando] - [Minutos cogiendo artículos] ) )", NAVE, "#,0.0", "El resto de la hora de una persona.")
medida("Horas trabajadas por los robots", "SUM ( Registro[Horas de robot trabajando] )", NAVE, "#,0", "Horas que los robots han pasado moviendo pedidos, sin contar esperas ni atascos.")
medida("Servidos el mismo día", """
DIVIDE (
    SUMX ( 'Pedidos por día', MAX ( 0, 'Pedidos por día'[Pedidos que entran] - 'Pedidos por día'[Pedidos que quedan] ) ),
    SUM ( 'Pedidos por día'[Pedidos que entran] )
)""", NAVE, "0.0 %", "Parte de los pedidos que sale el mismo día que entra. No depende del turno.")

# =================================================================== 2 · El dinero
medida("Precio de la hora", "SELECTEDVALUE ( 'Hora de una persona'[Euros por hora], 26.42 )", DINERO, '#,0.00 "€"', "Supuesto elegido en el menú de Rentabilidad.")
medida("Mantenimiento elegido", "SELECTEDVALUE ( Mantenimiento[Porcentaje al año], 20 )", DINERO, "0", "Supuesto elegido en el menú de Rentabilidad: tanto por ciento del precio, al año.")
medida("Vida elegida", "SELECTEDVALUE ( 'Años de vida'[Años], 5 )", DINERO, "0", "Supuesto elegido en el menú de Rentabilidad: años que duran los robots.")
medida("Crecimiento elegido", "SELECTEDVALUE ( Crecimiento[Crecimiento al año], 7 )", DINERO, "0", "Supuesto elegido en el menú de Rentabilidad: lo que crecen los pedidos cada año.")
medida("Presupuesto", "SUM ( 'Inversión'[Presupuesto] )", DINERO, "#,0", "Lo que el estudio presupuestó.")
medida("Gastado", "SUM ( 'Inversión'[Gastado] )", DINERO, "#,0", "Lo que costó de verdad.")
medida("Inversión total", "CALCULATE ( [Gastado], REMOVEFILTERS ( 'Inversión' ) )", DINERO, '#,0 "€"', "Todo lo que costó la implantación.")
medida("Horas por pedido en 2025", "CALCULATE ( DIVIDE ( [Horas de persona], [Pedidos] ), REMOVEFILTERS ( Calendario ), REMOVEFILTERS ( Turno ), Calendario[Año] = 2025 )", DINERO, "0.0000", "Horas de persona que costaba cada pedido antes de los robots. Es la vara con la que se mide el ahorro.")
medida("Horas evitadas", """
VAR _antes = [Horas por pedido en 2025]
RETURN
    SUMX (
        FILTER ( Calendario, Calendario[Robots] > 0 ),
        CALCULATE ( [Pedidos] * _antes - [Horas de persona], REMOVEFILTERS ( Turno ) )
    )""", DINERO, "#,0", "Horas que esos pedidos habrían necesitado al ritmo de 2025, menos las trabajadas. Cuenta todos los turnos y puede ser negativa.", True)
medida("Horas ahorradas", "IF ( NOT ISBLANK ( [Horas evitadas] ), MAX ( 0, [Horas evitadas] ) )", DINERO, "#,0", "Horas de persona ahorradas desde que hay robots, contando todos los turnos.")
medida("Ahorro en horas", "[Horas evitadas] * [Precio de la hora]", DINERO, '#,0 "€"', "Las horas ahorradas, en dinero.")
medida("Gasto de los robots", """
VAR _mantiene = [Mantenimiento elegido]
RETURN
    SUMX (
        FILTER ( Calendario, Calendario[Robots] > 0 ),
        Calendario[Robots] * 30000 * _mantiene / 1200 + 500 + 150
    )""", DINERO, '#,0 "€"', "Mantenimiento de los robots, más 500 € al mes por las cámaras y 150 € por la luz (supuestos).")
medida("Ahorro neto", "[Ahorro en horas] - [Gasto de los robots]", DINERO, '#,0 "€"', "Ahorro en horas menos lo que cuesta mantener los robots.")
medida("Neto medio", "CALCULATE ( [Ahorro neto], REMOVEFILTERS ( Calendario ), Calendario[Mes del proyecto] >= 4 ) / 6", DINERO, '#,0 "€"', "Ahorro neto de un mes normal: la media de los seis con los 20 robots, de junio a noviembre de 2026.")
medida("Horas de robots presentes", "SUMX ( Registro, Registro[Robots en servicio] * Registro[Horas activas] )", DINERO, "#,0", "Sirve para repartir el coste de los robots entre los turnos.", True)
medida("Coste de los robots", """
VAR _mantiene = [Mantenimiento elegido]
VAR _cuota = [Inversión total] / [Vida elegida] / 12
RETURN
    SUMX (
        FILTER ( Calendario, Calendario[Robots] > 0 ),
        ( Calendario[Robots] * 30000 * _mantiene / 1200 + 650 + _cuota )
            * DIVIDE ( [Horas de robots presentes], CALCULATE ( [Horas de robots presentes], REMOVEFILTERS ( Turno ) ) )
    )""", DINERO, '#,0 "€"', "Mantenimiento y parte de la inversión que toca cada mes, repartidos entre los turnos según las horas de robot.")
medida("Coste de personas por pedido", "DIVIDE ( [Horas de persona] * [Precio de la hora], [Pedidos] )", DINERO, '#,0.00 "€"', "Lo que cuesta el equipo por cada pedido.")
medida("Coste de robots por pedido", "DIVIDE ( [Coste de los robots], [Pedidos] )", DINERO, '#,0.00 "€"', "Lo que cuestan los robots por cada pedido, con la inversión repartida en sus años de vida.")
medida("Coste por pedido", "IF ( [Pedidos] > 0, [Coste de personas por pedido] + [Coste de robots por pedido] )", DINERO, '#,0.00 "€"', "Personas y robots.")
medida("Dinero acumulado", """
VAR _k = MAX ( Caja[Mes] )
VAR _neto =
    CALCULATE ( [Ahorro neto], REMOVEFILTERS ( Calendario ), Calendario[Mes del proyecto] >= 1 && Calendario[Mes del proyecto] <= _k )
RETURN
    IF ( NOT ISBLANK ( _k ), _neto - [Inversión total] + MAX ( 0, _k - 9 ) * [Neto medio] )""", DINERO, '#,0 "€"', "Dinero acumulado desde la compra: hasta noviembre de 2026, lo real; después, lo de un mes normal.")
medida("Meses hasta recuperar", """
VAR _hoy = CALCULATE ( [Dinero acumulado], REMOVEFILTERS ( Caja ), Caja[Mes] = 9 )
VAR _mes = [Neto medio]
RETURN
    IF (
        _hoy >= 0,
        MINX ( FILTER ( ALL ( Caja ), Caja[Mes] >= 1 && Caja[Mes] <= 9 && [Dinero acumulado] >= 0 ), Caja[Mes] ),
        IF ( _mes > 0, 9 + ROUNDUP ( - _hoy / _mes, 0 ) )
    )""", DINERO, "0", "Meses desde febrero de 2026 hasta recuperar la inversión. En blanco, si no se recupera nunca.")
medida("Recuperado", """
VAR _hasta = MAX ( Calendario[Mes del proyecto] )
RETURN
    CALCULATE ( [Ahorro neto], REMOVEFILTERS ( Calendario ), Calendario[Mes del proyecto] >= 1 && Calendario[Mes del proyecto] <= _hasta )""", DINERO, '#,0 "€"', "Lo ahorrado desde la compra hasta el último mes elegido.")
medida("Resultado a cinco años", "CALCULATE ( [Dinero acumulado], REMOVEFILTERS ( Caja ), Caja[Mes] = 60 )", DINERO, "+#,0 €;−#,0 €;0 €", "Lo que queda a los 60 meses, después de pagar la inversión.")
medida("TIR", """
VAR _inversion = [Inversión total]
VAR _mes = [Neto medio]
VAR _netos =
    SELECTCOLUMNS ( FILTER ( ALL ( Calendario ), Calendario[Mes del proyecto] >= 1 ), "@k", Calendario[Mes del proyecto], "@n", [Ahorro neto] )
VAR _tasas =
    ADDCOLUMNS (
        SELECTCOLUMNS ( GENERATESERIES ( -90, 300 ), "@r", [Value] / 100 ),
        "@van",
            VAR _q = POWER ( 1 + [@r], - 1 / 12 )
            RETURN
                SUMX ( _netos, [@n] * POWER ( _q, [@k] ) ) - _inversion
                    + _mes * IF ( [@r] = 0, 51, POWER ( _q, 10 ) * ( 1 - POWER ( _q, 51 ) ) / ( 1 - _q ) )
    )
VAR _r = MAXX ( FILTER ( _tasas, [@van] > 0 ), [@r] )
VAR _a = MAXX ( FILTER ( _tasas, ROUND ( 100 * ( [@r] - _r ), 0 ) = 0 ), [@van] )
VAR _b = MAXX ( FILTER ( _tasas, ROUND ( 100 * ( [@r] - _r ), 0 ) = 1 ), [@van] )
RETURN
    IF ( NOT ISBLANK ( _r ) && _r < 3, _r + 0.01 * DIVIDE ( _a, _a - _b ) )""", DINERO, "0.0 %", "Rentabilidad anual de la inversión a cinco años (tasa interna de retorno).")
medida("Resultado por plazo", """
VAR _n = MAX ( Plazos[Meses] )
VAR _ahorro =
    CALCULATE ( [Ahorro en horas], REMOVEFILTERS ( Calendario ), Calendario[Mes del proyecto] >= 1 )
        + ( _n - 9 ) * CALCULATE ( [Ahorro en horas], REMOVEFILTERS ( Calendario ), Calendario[Mes del proyecto] >= 4 ) / 6
VAR _gasto =
    CALCULATE ( [Gasto de los robots], REMOVEFILTERS ( Calendario ), Calendario[Mes del proyecto] >= 1 )
        + ( _n - 9 ) * CALCULATE ( [Gasto de los robots], REMOVEFILTERS ( Calendario ), Calendario[Mes del proyecto] >= 4 ) / 6
VAR _inversion = [Inversión total]
RETURN
    IF ( ISINSCOPE ( Conceptos[Concepto] ), SWITCH ( MAX ( Conceptos[Orden] ), 1, _ahorro, 2, - _gasto, 3, - _inversion ), _ahorro - _gasto - _inversion )""", DINERO, "#,0;−#,0;0", "Ahorro, gastos e inversión a uno, tres y cinco años. El total es el resultado.")
medida("Color del resultado", 'IF ( ISINSCOPE ( Conceptos[Concepto] ), "#15211E", IF ( [Resultado por plazo] < 0, "#A3261D", "#00684F" ) )', DINERO, None, "En la fila del resultado, verde si queda dinero y rojo si aún no se ha recuperado.", True)
medida("Diferencia con el presupuesto", "[Gastado] - [Presupuesto]", DINERO, "+#,0;−#,0;0", "Lo gastado de más o de menos en cada partida.")
medida("Semáforo de la inversión", 'IF ( NOT ISBLANK ( [Gastado] ), "●" )', DINERO, None, "Punto de color de la tabla de la inversión.")
medida("Color de la inversión", f'VAR _q = DIVIDE ( [Gastado], [Presupuesto] ) RETURN IF ( _q > 1.1, "{ROJO}", IF ( _q > 1, "{AMBAR}", "{VERDE}" ) )', DINERO, None, "Verde si no se pasó del presupuesto, ámbar si se pasó y rojo si fue más de un 10 %.", True)

# =================================================================== 3 · El estudio previo
medida("Pedidos por hora del estudio", """
CALCULATE (
    DIVIDE ( SUM ( Estudio[Pedidos previstos] ), SUMX ( Estudio, DIVIDE ( Estudio[Pedidos previstos], RELATED ( Curva[Pedidos por hora calculados] ) ) ) ),
    Calendario[Robots] > 0
)""", ESTUDIO, "#,0", "Ritmo que calculó el estudio con los robots que había cada día.")
medida("Pedidos por robot y hora del estudio", """
CALCULATE (
    DIVIDE ( SUM ( Estudio[Pedidos previstos] ), SUMX ( Estudio, DIVIDE ( Estudio[Pedidos previstos] * Estudio[Robots], RELATED ( Curva[Pedidos por hora calculados] ) ) ) ),
    Calendario[Robots] > 0
)""", ESTUDIO, "#,0.0", "Lo que el estudio esperaba de cada robot.")
medida("Horas de persona del estudio", "CALCULATE ( 48 * SUM ( Estudio[Turnos previstos] ), Calendario[Robots] > 0 )", ESTUDIO, "#,0", "Horas de persona que preveía el estudio.")
medida("Presupuesto total", "CALCULATE ( [Presupuesto], REMOVEFILTERS ( 'Inversión' ) )", ESTUDIO, '#,0 "€"', "Inversión que preveía el estudio.")
medida("Ahorro neto del estudio", """
VAR _antes = [Horas por pedido en 2025]
VAR _hora = [Precio de la hora]
RETURN
    SUMX (
        FILTER ( Calendario, Calendario[Robots] > 0 ),
        CALCULATE ( SUM ( Estudio[Pedidos previstos] ) * _antes - 48 * SUM ( Estudio[Turnos previstos] ) ) * _hora
    ) - [Gasto de los robots]""", ESTUDIO, '#,0 "€"', "El ahorro neto que preveía el estudio.")
medida("Neto medio del estudio", "CALCULATE ( [Ahorro neto del estudio], REMOVEFILTERS ( Calendario ), Calendario[Mes del proyecto] >= 4 ) / 6", ESTUDIO, '#,0 "€"', "Ahorro neto de un mes normal, según el estudio.")
medida("Coste por pedido del estudio", """
VAR _hora = [Precio de la hora]
VAR _cuota = [Presupuesto total] / [Vida elegida] / 12
VAR _meses = COUNTROWS ( FILTER ( Calendario, Calendario[Robots] > 0 ) )
RETURN
    DIVIDE (
        [Horas de persona del estudio] * _hora + [Gasto de los robots] + _cuota * _meses,
        CALCULATE ( SUM ( Estudio[Pedidos previstos] ), Calendario[Robots] > 0 )
    )""", ESTUDIO, '#,0.00 "€"', "Coste de cada pedido que preveía el estudio, con personas y robots.")
medida("Dinero según el estudio", """
VAR _k = MAX ( Caja[Mes] )
VAR _neto =
    CALCULATE ( [Ahorro neto del estudio], REMOVEFILTERS ( Calendario ), Calendario[Mes del proyecto] >= 1 && Calendario[Mes del proyecto] <= _k )
RETURN
    IF ( NOT ISBLANK ( _k ), _neto - [Presupuesto total] + MAX ( 0, _k - 9 ) * [Neto medio del estudio] )""", ESTUDIO, '#,0 "€"', "Dinero acumulado que preveía el estudio.")
medida("Meses hasta recuperar del estudio", """
VAR _hoy = CALCULATE ( [Dinero según el estudio], REMOVEFILTERS ( Caja ), Caja[Mes] = 9 )
VAR _mes = [Neto medio del estudio]
RETURN
    IF (
        _hoy >= 0,
        MINX ( FILTER ( ALL ( Caja ), Caja[Mes] >= 1 && Caja[Mes] <= 9 && [Dinero según el estudio] >= 0 ), Caja[Mes] ),
        IF ( _mes > 0, 9 + ROUNDUP ( - _hoy / _mes, 0 ) )
    )""", ESTUDIO, "0", "Meses que el estudio decía que haría falta para recuperar la inversión.")
CUANDO = lambda m: f'IF ( ISBLANK ( {m} ), "nunca", VAR _f = EDATE ( DATE ( 2026, 2, 1 ), {m} ) RETURN {mes_corto("_f")} )'
medida("Según el estudio", f"""
VAR _i = SELECTEDVALUE ( Comparativa[Orden] )
RETURN
    SWITCH (
        _i,
        1, VAR _v = [Pedidos por hora del estudio] RETURN {num("_v")},
        2, VAR _v = [Horas de persona del estudio] RETURN {num("_v")},
        3, VAR _v = [Coste por pedido del estudio] RETURN {eur("_v", 2)},
        4, VAR _v = [Presupuesto total] RETURN {eur("_v")},
        5, VAR _v = AVERAGEX ( FILTER ( Calendario, Calendario[Robots] > 0 ), [Ahorro neto del estudio] ) RETURN {eur("_v")},
        6, VAR _m = [Meses hasta recuperar del estudio] RETURN {CUANDO("_m")}
    )""", ESTUDIO, None, "Columna «Estudio» de la tabla de Resumen.")
medida("Lo que ha pasado", f"""
VAR _i = SELECTEDVALUE ( Comparativa[Orden] )
RETURN
    SWITCH (
        _i,
        1, VAR _v = CALCULATE ( [Pedidos por hora], REMOVEFILTERS ( Turno ), Calendario[Año] = 2026 ) RETURN {num("_v")},
        2, VAR _v = CALCULATE ( [Horas de persona], REMOVEFILTERS ( Turno ), Calendario[Robots] > 0 ) RETURN {num("_v")},
        3, VAR _v = CALCULATE ( [Coste por pedido], REMOVEFILTERS ( Turno ), Calendario[Robots] > 0 ) RETURN {eur("_v", 2)},
        4, VAR _v = [Inversión total] RETURN {eur("_v")},
        5, VAR _v = AVERAGEX ( FILTER ( Calendario, Calendario[Robots] > 0 ), [Ahorro neto] ) RETURN {eur("_v")},
        6, VAR _m = [Meses hasta recuperar] RETURN {CUANDO("_m")}
    )""", ESTUDIO, None, "Columna «Real» de la tabla de Resumen. Cuenta todos los turnos.")
medida("Diferencia numérica", """
VAR _i = SELECTEDVALUE ( Comparativa[Orden] )
RETURN
    SWITCH (
        _i,
        1, DIVIDE ( CALCULATE ( [Pedidos por hora], REMOVEFILTERS ( Turno ), Calendario[Año] = 2026 ), [Pedidos por hora del estudio] ) - 1,
        2, DIVIDE ( CALCULATE ( [Horas de persona], REMOVEFILTERS ( Turno ), Calendario[Robots] > 0 ), [Horas de persona del estudio] ) - 1,
        3, DIVIDE ( CALCULATE ( [Coste por pedido], REMOVEFILTERS ( Turno ), Calendario[Robots] > 0 ), [Coste por pedido del estudio] ) - 1,
        4, DIVIDE ( [Inversión total], [Presupuesto total] ) - 1,
        5,
            VAR _e = AVERAGEX ( FILTER ( Calendario, Calendario[Robots] > 0 ), [Ahorro neto del estudio] )
            RETURN IF ( _e > 0, AVERAGEX ( FILTER ( Calendario, Calendario[Robots] > 0 ), [Ahorro neto] ) / _e - 1 ),
        6,
            VAR _r = [Meses hasta recuperar]
            VAR _e = [Meses hasta recuperar del estudio]
            RETURN IF ( NOT ISBLANK ( _r ) && NOT ISBLANK ( _e ), _r - _e )
    )""", ESTUDIO, None, "Lo real frente al estudio: en tanto por uno y, en la última fila, en meses.", True)
medida("Diferencia", """
VAR _i = SELECTEDVALUE ( Comparativa[Orden] )
VAR _d = [Diferencia numérica]
VAR _signo = IF ( _d > 0, "+", IF ( _d < 0, "−", "" ) )
RETURN
    IF (
        ISBLANK ( _d ),
        "–",
        IF (
            _i = 6,
            IF ( _d = 0, "igual", _signo & ABS ( _d ) & IF ( ABS ( _d ) = 1, " mes", " meses" ) ),
            _signo & FORMAT ( 100 * ABS ( _d ), "#,0.0", "es-ES" ) & " %"
        )
    )""", ESTUDIO, None, "Columna «Diferencia» de la tabla de Resumen.")
medida("Semáforo del estudio", 'IF ( NOT ISBLANK ( SELECTEDVALUE ( Comparativa[Orden] ) ), "●" )', ESTUDIO, None, "Punto de color de la tabla de Resumen.")
medida("Color de la diferencia", f"""
VAR _i = SELECTEDVALUE ( Comparativa[Orden] )
VAR _d = [Diferencia numérica]
VAR _peor = SWITCH ( _i, 1, - _d, 5, - _d, 6, _d / 40, _d )
RETURN
    IF ( _peor > 0.1, "{ROJO}", IF ( _peor > 0.03, "{AMBAR}", "{VERDE}" ) )""", ESTUDIO, None, "Verde si va como decía el estudio o mejor, ámbar si se queda más de un 3 % corto y rojo si pasa del 10 %.", True)

# =================================================================== 4 · Los robots
medida("Horas trabajando", "SUM ( 'Registro de robots'[Horas trabajando] )", ROBOTS, "#,0", "Horas de robot moviendo pedidos.")
medida("Horas esperando", "SUM ( 'Registro de robots'[Horas esperando] )", ROBOTS, "#,0", "Horas de robot parado hasta que llega una persona a ponerle el artículo.")
medida("Horas atascado", "SUM ( 'Registro de robots'[Horas atascado] )", ROBOTS, "#,0", "Horas de robot parado porque otro le corta el paso.")
medida("Horas averiado", "8 * ( SUM ( 'Registro de robots'[Turnos previstos] ) - SUM ( 'Registro de robots'[Turnos en servicio] ) )", ROBOTS, "#,0", "Horas de los turnos a los que el robot ha faltado.")
medida("Horas en servicio", "[Horas trabajando] + [Horas esperando] + [Horas atascado]", ROBOTS, "#,0", "Horas de robot en la nave: trabajando, esperando o atascado.", True)
medida("Pedidos por robot y hora", "DIVIDE ( SUM ( 'Registro de robots'[Pedidos] ), [Horas en servicio] )", ROBOTS, "#,0.0", "Pedidos que mueve un robot en una hora en servicio.")
medida("Robots en servicio", "DIVIDE ( SUM ( 'Registro de robots'[Turnos en servicio] ), SUM ( 'Registro de robots'[Turnos previstos] ) )", ROBOTS, "0.0 %", "Turnos trabajados entre los previstos.")
# Al tocar un robot en la nave, el filtro llega por la tabla Escena, que no está relacionada con Robot para que la nave se vea siempre entera
for q in ("trabajando", "esperando", "atascado"):
    medida(f"Minutos {q}", f"""
VAR _n = IF ( ISFILTERED ( Escena[Número] ), [Robot elegido] )
RETURN
    60
        * IF (
            ISBLANK ( _n ),
            DIVIDE ( [Horas {q}], [Horas en servicio] ),
            CALCULATE ( DIVIDE ( [Horas {q}], [Horas en servicio] ), Robot[Robot] = _n )
        )""", ROBOTS, "#,0.0", f"De cada hora de robot en servicio, los minutos {q}.")
medida("Robot elegido", """
IF (
    HASONEVALUE ( Robot[Robot] ),
    MAX ( Robot[Robot] ),
    IF ( ISFILTERED ( Escena[Número] ), CALCULATE ( SELECTEDVALUE ( Escena[Número] ), Escena[Tipo] = 0 ) )
)""", ROBOTS, "0", "El robot elegido en el menú, en la gráfica o en la nave. En blanco, si no hay uno solo.", True)
medida("Robot con menos servicio", """
VAR _t = CALCULATETABLE ( ADDCOLUMNS ( VALUES ( Robot[Robot] ), "@s", [Robots en servicio] ), REMOVEFILTERS ( Robot ) )
RETURN
    MAXX ( TOPN ( 1, FILTER ( _t, NOT ISBLANK ( [@s] ) ), [@s], ASC, Robot[Robot], ASC ), Robot[Robot] )""", ROBOTS, "0", "El que más turnos ha faltado con los filtros elegidos.", True)
medida("Robot destacado", "COALESCE ( [Robot elegido], [Robot con menos servicio] )", ROBOTS, "0", "El de la ficha de la página Robots.", True)
medida("Minutos parados por hora", """
VAR _h = SELECTEDVALUE ( Hora[Hora] )
VAR _dia = NOT ISEMPTY ( FILTER ( VALUES ( Turno[Turno] ), Turno[Turno] <> "Noche" ) )
RETURN
    IF (
        ISBLANK ( _h ) || NOT _dia || ( _h >= 6 && _h < 22 ),
        CALCULATE ( DIVIDE ( SUM ( Atascos[Minutos parados] ), SUM ( Atascos[Horas activas] ) ), Calendario[Año] = 2026 )
    )""", ROBOTS, "#,0", "Minutos que suman los robots atascados en un pasillo durante una hora. Con turnos de día, solo de 6 a 22.")
medida("Atasco relativo", """
VAR _tope =
    CALCULATE (
        MAXX ( CROSSJOIN ( FILTER ( ALL ( Pasillo[Zona] ), Pasillo[Zona] < 6 ), ALL ( Hora[Hora] ) ), [Minutos parados por hora] ),
        REMOVEFILTERS ( Pasillo ), REMOVEFILTERS ( Hora )
    )
RETURN
    DIVIDE ( [Minutos parados por hora], MAX ( 1, _tope ) )""", ROBOTS, "0.00", "De 0 a 1, frente al peor pasillo y hora.", True)
HEX = lambda v: f'MID ( "0123456789ABCDEF", QUOTIENT ( {v}, 16 ) + 1, 1 ) & MID ( "0123456789ABCDEF", MOD ( {v}, 16 ) + 1, 1 )'
medida("Color del atasco", f"""
VAR _t = [Atasco relativo]
VAR _k = POWER ( MAX ( 0, _t ), 1.15 )
VAR _r = ROUND ( 253 - 52 * _k, 0 )
VAR _g = ROUND ( 240 - 198 * _k, 0 )
VAR _b = ROUND ( 238 - 208 * _k, 0 )
RETURN
    IF ( NOT ISBLANK ( _t ), "#" & {HEX("_r")} & {HEX("_g")} & {HEX("_b")} )""", ROBOTS, None, "Fondo de cada celda del mapa de atascos: más rojo, más minutos parados.", True)
medida("Color de la letra del atasco", 'VAR _t = [Atasco relativo] RETURN IF ( NOT ISBLANK ( _t ), IF ( _t > 0.78, "#FFFFFF", "#15211E" ) )', ROBOTS, None, "Blanca sobre los rojos fuertes.", True)

# =================================================================== 5 · Qué hacer
medida("Ritmo con los 20 robots", "CALCULATE ( [Pedidos por hora], REMOVEFILTERS ( Calendario ), REMOVEFILTERS ( Turno ), Calendario[Mes del proyecto] >= 4 )", HACER, "#,0", "Pedidos por hora medidos de junio a noviembre de 2026.")
medida("Pedidos al día con dos turnos", "16 * [Ritmo con los 20 robots]", HACER, "#,0", "Lo que puede sacar la nave en un día, sin noches.")
medida("Pedidos de más al día", """
VAR _hoy = [Ritmo con los 20 robots]
RETURN
    SUMX ( Opciones, IF ( Opciones[Tipo] = "Noche", _hoy * 8 / 5, 16 * ( Opciones[Pedidos por hora calculados] / Opciones[Calculados hoy] - 1 ) * _hoy ) )""", HACER, "+#,0;−#,0;0", "Pedidos que añade cada opción en un día laborable.")
medida("Coste de cada pedido de más", """
VAR _hora = [Precio de la hora]
VAR _mantiene = [Mantenimiento elegido]
VAR _vida = [Vida elegida]
VAR _robot = CALCULATE ( [Gastado], REMOVEFILTERS ( 'Inversión' ), 'Inversión'[Orden] <= 3 ) / 20
RETURN
    SUMX (
        Opciones,
        DIVIDE (
            SWITCH ( Opciones[Tipo], "Noche", 48 * _hora * 52 / 12, "Persona", 16 * 21 * _hora, Opciones[Robots nuevos] * ( 30000 * _mantiene / 1200 + _robot / _vida / 12 ) ),
            21 * [Pedidos de más al día]
        )
    )""", HACER, '#,0.00 "€"', "Coste al mes de la opción entre los pedidos que añade. Los robots nuevos, a lo que costaron los primeros con su cargador y su parte del programa.")
AGUANTA = lambda cap: f"""
VAR _cabe = {cap}
VAR _crece = 1 + [Crecimiento elegido] / 100
RETURN
    MINX (
        FILTER ( ALL ( Demanda ), Demanda[Campaña] = 0 && Demanda[Pedidos al día] * POWER ( _crece, ( Demanda[Meses] - 0.5 ) / 12 ) > _cabe ),
        Demanda[Meses]
    )"""
medida("Meses que aguanta la nave", AGUANTA("[Pedidos al día con dos turnos]"), HACER, "0", "Meses desde noviembre de 2026 hasta que dos turnos no lleguen un mes normal. En blanco, más de seis años.")
medida("Meses que aguanta la opción", AGUANTA("[Pedidos al día con dos turnos] + [Pedidos de más al día]"), HACER, "0", "Lo mismo, con la opción de la fila puesta.", True)
medida("Aguanta hasta", f"""
VAR _m = [Meses que aguanta la opción]
VAR _f = EDATE ( DATE ( 2026, 11, 1 ), _m )
RETURN
    IF ( NOT ISEMPTY ( Opciones ), IF ( ISBLANK ( _m ), "más de 6 años", {mes_corto("_f")} ) )""", HACER, None, "Primer mes normal en el que la nave se quedaría corta con esa opción.")
medida("Color del coste", """
VAR _este = [Coste de cada pedido de más]
VAR _menos = MINX ( ALL ( Opciones ), [Coste de cada pedido de más] )
RETURN
    IF ( _este <= _menos, "#005442", "#8C999D" )""", HACER, None, "Resalta la opción más barata.", True)

# =================================================================== ahora y antes
for nombre, formato in (("Pedidos por hora", "#,0"), ("Pedidos por persona y hora", "#,0.0"), ("Horas de persona", "#,0"), ("Kilómetros por persona y turno", "#,0.0"), ("Servidos el mismo día", "0.0 %"), ("Coste por pedido", '#,0.00 "€"')):
    grupo = DINERO if nombre.startswith("Coste") else NAVE
    medida(f"{nombre} 2026", f"CALCULATE ( [{nombre}], Calendario[Año] = 2026 )", grupo, formato, "Con los robots, en los meses y turnos elegidos.")
    medida(f"{nombre} 2025", f"CALCULATE ( [{nombre}], Calendario[Año] = 2025 )", grupo, formato, "Un año antes, sin robots, en los mismos meses y turnos.")
medida("Personas", "CALCULATE ( [Coste de personas por pedido], Calendario[Año] = 2026 )", GRAFICAS, '#,0.00 "€"', "Parte del coste de cada pedido que se va en personas, en 2026.")
medida("Robots", "CALCULATE ( [Coste de robots por pedido], Calendario[Año] = 2026 )", GRAFICAS, '#,0.00 "€"', "Parte del coste de cada pedido que se va en robots, en 2026.")

# =================================================================== 6 · Gráficas
medida("Real", "IF ( MAX ( Caja[Mes] ) <= 9, [Dinero acumulado] )", GRAFICAS, '#,0 "€"', "Dinero acumulado hasta noviembre de 2026.")
medida("Previsión", "IF ( MAX ( Caja[Mes] ) >= 9, [Dinero acumulado] )", GRAFICAS, '#,0 "€"', "Dinero acumulado a partir de noviembre de 2026, si todo sigue igual.")
medida("Horas que habrían hecho falta", """
IF (
    COUNTROWS ( VALUES ( Turno[Turno] ) ) = 4 && MAX ( Calendario[Mes del proyecto] ) >= 1,
    CALCULATE ( [Pedidos], REMOVEFILTERS ( Turno ) ) * [Horas por pedido en 2025]
)""", GRAFICAS, "#,0", "Horas de persona que habrían costado los pedidos de cada mes al ritmo de 2025. Solo con todos los turnos elegidos.")
medida("Medido con 20 robots", "IF ( MAX ( Curva[Robots] ) = 20 && COUNTROWS ( Curva ) = 1, [Ritmo con los 20 robots] )", GRAFICAS, "#,0", "El punto de la curva del estudio donde está la nave.")
medida("Calculado por el estudio", "IF ( MAX ( Curva[Robots] ) <= 40, SUM ( Curva[Pedidos por hora calculados] ) )", GRAFICAS, "#,0", "Curva del estudio, de 0 a 40 robots.")
medida("Hitos del dinero", """
VAR _k = MAX ( Caja[Mes] )
RETURN
    IF ( _k = 9 || _k = 60 || _k = [Meses hasta recuperar], [Dinero acumulado] )""", GRAFICAS, '#,0 "€"', "Los tres puntos marcados en la curva: hoy, cuándo se recupera y cinco años.", True)
medida("Etiqueta de los hitos", f"""
VAR _k = MAX ( Caja[Mes] )
VAR _m = [Meses hasta recuperar]
VAR _v = [Dinero acumulado]
VAR _f = EDATE ( DATE ( 2026, 2, 1 ), _m )
RETURN
    SWITCH (
        TRUE (),
        _k = _m, "Se recupera en " & {mes_corto("_f")},
        _k = 9, "Hoy: " & {eur("_v")},
        _k = 60, IF ( _v > 0, "+" ) & SUBSTITUTE ( FORMAT ( _v / 1000, "#,0", "es-ES" ), "-", "−" ) & " mil €"
    )""", GRAFICAS, None, "Texto de los puntos marcados.", True)
medida("Punto de recuperación", "IF ( MAX ( Caja[Mes] ) = [Meses hasta recuperar], [Dinero acumulado] )", GRAFICAS, '#,0 "€"', "El mes en el que el dinero acumulado llega a cero, para la gráfica pequeña de Resumen.", True)
medida("Etiqueta de la recuperación", f"""
VAR _m = [Meses hasta recuperar]
VAR _f = EDATE ( DATE ( 2026, 2, 1 ), _m )
RETURN
    IF ( MAX ( Caja[Mes] ) = _m, {mes_corto("_f")} )""", GRAFICAS, None, "Mes y año en que se recupera la inversión.", True)
medida("Etiqueta del estudio", """
VAR _v = [Dinero según el estudio]
RETURN
    IF ( MAX ( Caja[Mes] ) = 60, IF ( _v > 0, "+" ) & SUBSTITUTE ( FORMAT ( _v / 1000, "#,0", "es-ES" ), "-", "−" ) & " mil €" )""", GRAFICAS, None, "Texto al final de la línea del estudio.", True)
medida("Etiqueta del ritmo 2026", """
VAR _p = MAX ( Calendario[Mes corto] )
RETURN
    SWITCH ( _p, "mar", "8", "abr", "14", "may", "20 robots", "nov", FORMAT ( [Pedidos por hora 2026], "#,0", "es-ES" ) )""", GRAFICAS, None, "Los robots que había al empezar y el último valor.", True)
medida("Etiqueta del ritmo 2025", 'IF ( MAX ( Calendario[Mes corto] ) = "dic", FORMAT ( [Pedidos por hora 2025], "#,0", "es-ES" ) )', GRAFICAS, None, "El último valor.", True)
medida("Etiqueta de servidos 2026", 'IF ( MAX ( Calendario[Mes corto] ) = "nov", FORMAT ( 100 * [Servidos el mismo día 2026], "#,0", "es-ES" ) & " %" )', GRAFICAS, None, "El último valor.", True)
medida("Etiqueta de servidos 2025", 'IF ( MAX ( Calendario[Mes corto] ) = "dic", FORMAT ( 100 * [Servidos el mismo día 2025], "#,0", "es-ES" ) & " %" )', GRAFICAS, None, "El último valor.", True)
medida("Etiqueta de robots que llegan", 'SWITCH ( MAX ( Calendario[Mes del proyecto] ), 1, "8 robots", 2, "14", 3, "20" )', GRAFICAS, None, "Los robots que había cada mes hasta completar los 20.", True)
medida("Etiqueta de lo medido", 'IF ( NOT ISBLANK ( [Medido con 20 robots] ), "20 robots: " & FORMAT ( [Medido con 20 robots], "#,0", "es-ES" ) )', GRAFICAS, None, "Texto del punto medido.", True)
medida("Valor en la escena", """
VAR _nave = SELECTEDVALUE ( Escena[Nave] )
VAR _tipo = SELECTEDVALUE ( Escena[Tipo] )
VAR _z = SELECTEDVALUE ( Escena[Número] )
VAR _seVe = _z > 5 || _z IN VALUES ( Pasillo[Zona] )
RETURN
    SWITCH (
        TRUE (),
        _tipo = 4,
            VAR _m = CALCULATE ( DIVIDE ( SUM ( Atascos[Minutos parados] ), SUM ( Atascos[Horas activas] ) ), REMOVEFILTERS ( Pasillo ), Pasillo[Zona] = _z, Calendario[Año] = 2026 )
            RETURN IF ( _seVe, DIVIDE ( _m, SELECTEDVALUE ( Escena[Base] ), 0 ) ),
        _tipo = 6 && _nave = 1,
            VAR _todo = CALCULATE ( SUM ( Atascos[Minutos parados] ), REMOVEFILTERS ( Pasillo ), Calendario[Año] = 2026 )
            RETURN IF ( _seVe && NOT ISBLANK ( _todo ), 100 * DIVIDE ( CALCULATE ( SUM ( Atascos[Minutos parados] ), REMOVEFILTERS ( Pasillo ), Pasillo[Zona] = _z, Calendario[Año] = 2026 ), _todo, 0 ) ),
        _tipo = 6 && _nave = 0,
            IF ( _seVe, CALCULATE ( DIVIDE ( SUM ( Atascos[Líneas] ), SUM ( Atascos[Horas activas] ) ), REMOVEFILTERS ( Pasillo ), Pasillo[Zona] = _z, Calendario[Año] = 2025 ) ),
        _tipo = 7, COALESCE ( [Robot destacado], 0 ),
        NOT ISBLANK ( _tipo ), 0
    )""", GRAFICAS, "#,0.00", "Lo que la nave necesita saber de los datos: el color del suelo, las etiquetas de los pasillos y el robot destacado.", True)

# =================================================================== 7 · Textos
medida("Periodo", f"""
VAR _l = CALCULATETABLE ( VALUES ( Calendario[Número de mes] ), KEEPFILTERS ( Calendario[Con robots] = 1 ) )
VAR _n = COUNTROWS ( _l )
VAR _a = MINX ( _l, Calendario[Número de mes] )
VAR _b = MAXX ( _l, Calendario[Número de mes] )
VAR _nombres = "{MESES}"
VAR _t =
    SWITCH (
        TRUE (),
        ISBLANK ( _n ), "sin meses",
        _n = 1, PATHITEM ( _nombres, _a ) & " de 2026",
        _b - _a + 1 = _n, PATHITEM ( _nombres, _a ) & " a " & PATHITEM ( _nombres, _b ) & " de 2026",
        CONCATENATEX ( FILTER ( _l, Calendario[Número de mes] < _b ), PATHITEM ( _nombres, Calendario[Número de mes] ), ", ", Calendario[Número de mes] ) & " y " & PATHITEM ( _nombres, _b ) & " de 2026"
    )
RETURN
    UPPER ( LEFT ( _t, 1 ) ) & MID ( _t, 2, 200 )""", TEXTOS, None, "Los meses elegidos, con palabras.")
medida("Periodo corto", """
VAR _t = [Periodo]
RETURN
    IF ( LEN ( _t ) <= 34, _t, COUNTROWS ( CALCULATETABLE ( VALUES ( Calendario[Número de mes] ), KEEPFILTERS ( Calendario[Con robots] = 1 ) ) ) & " meses de 2026" )""", TEXTOS, None, "Texto del botón de los meses.")
medida("Turnos elegidos", """
VAR _l = VALUES ( Turno[Turno] )
VAR _n = COUNTROWS ( _l )
VAR _ultimo = MAXX ( VALUES ( Turno[Orden] ), Turno[Orden] )
VAR _t =
    IF (
        _n = 4,
        "todos los turnos",
        IF ( _n = 1, LOWER ( MAX ( Turno[Turno] ) ), CONCATENATEX ( FILTER ( VALUES ( Turno ), Turno[Orden] < _ultimo ), LOWER ( Turno[Turno] ), ", ", Turno[Orden] ) & " y " & CALCULATE ( LOWER ( MAX ( Turno[Turno] ) ), Turno[Orden] = _ultimo ) )
    )
RETURN
    UPPER ( LEFT ( _t, 1 ) ) & MID ( _t, 2, 100 )""", TEXTOS, None, "Los turnos elegidos, con palabras.")
medida("Turnos y robot elegidos", 'VAR _r = [Robot elegido] RETURN [Turnos elegidos] & IF ( NOT ISBLANK ( _r ), ", R-" & FORMAT ( _r, "00" ) )', TEXTOS, None, "Texto del botón de los turnos en la página Robots.")
medida("Supuestos elegidos", f'VAR _h = [Precio de la hora] RETURN {eur("_h", 2)} & " la hora, " & [Vida elegida] & " años de vida, +" & [Crecimiento elegido] & " % de pedidos al año"', TEXTOS, None, "Texto del botón de los supuestos.")
medida("Frase de la comparación", """
VAR _n = COUNTROWS ( CALCULATETABLE ( VALUES ( Calendario[Número de mes] ), KEEPFILTERS ( Calendario[Con robots] = 1 ) ) )
RETURN
    [Periodo] & IF ( _n > 1, " frente a los mismos meses", " frente al mismo mes" ) & " de 2025. Nave y cifras ficticias"
""", TEXTOS, None, "Lo que se compara, debajo del título de cada página.")
medida("Título de la comparativa", 'IF ( COUNTROWS ( VALUES ( Turno[Turno] ) ) < 4, "El estudio y lo que ha pasado, con todos los turnos", "Lo que decía el estudio y lo que ha pasado" )', TEXTOS, None, "Título de la tabla de Resumen.")
medida("Título de la hora del robot", 'VAR _r = [Robot elegido] RETURN "En qué se le va la hora " & IF ( ISBLANK ( _r ), "a un robot", "al R-" & FORMAT ( _r, "00" ) )', TEXTOS, None, "Título de la barra de la página Robots.")
medida("Título de las opciones", f"""
VAR _m = [Meses que aguanta la nave]
VAR _f = EDATE ( DATE ( 2026, 11, 1 ), _m )
RETURN
    "Hoy la nave aguanta " & IF ( ISBLANK ( _m ), "más de seis años", "hasta " & {mes_largo("_f")} )""", TEXTOS, None, "Subtítulo de la tabla de opciones.")

# =================================================================== 8 · Tarjetas (HTML)
RAIZ = "html,body{margin:0;padding:0;overflow:hidden;background:transparent}.k{position:fixed;left:0;top:0;width:100vw;height:100vh;overflow:hidden;font-family:'Segoe UI',sans-serif;color:#15211E}.k,.k *{box-sizing:border-box;margin:0}"
ESTILO = "<style>" + RAIZ + """
.p{font-size:15px;line-height:1.3}
.p{display:grid;grid-template-columns:46px 1fr;column-gap:14px;align-content:space-between;padding:14px 17px 13px}
.ic{width:46px;height:46px;border-radius:12px;background:#E4F4EE;color:#005442;display:grid;place-items:center;margin-top:3px}.ic svg{width:25px;height:25px}
.t{font-size:16px;color:#5B676B;line-height:1.2}
.v{display:flex;align-items:baseline;gap:10px;margin-top:1px;white-space:nowrap}.v b{font-size:36px;font-weight:600;line-height:1.15;letter-spacing:-.6px}.v u{text-decoration:none;font-size:20px;letter-spacing:0;margin-left:4px}
.d{font-weight:600;padding:2px 8px;border-radius:7px;background:#EEF2F3;color:#5B676B}.ok{background:#E4F4EE;color:#00684F}.mal{background:#FCE4E4;color:#A3261D}.avi{background:#FCF0DE;color:#7A4F00}
.dos{grid-column:1/3;display:grid;grid-template-columns:1fr auto;gap:4px 10px;align-items:center;color:#5B676B;line-height:1}.dos i{height:6px;border-radius:3px;background:#A9B4B8;display:block;min-width:3px}.dos i.b{background:#005442}.dos span{grid-row:1/3;grid-column:2}
.uno{grid-column:1/3}.uno i{display:block;height:8px;border-radius:4px;background:#E3EAEB;overflow:hidden}.uno i i{background:#005442}
.n{color:#5B676B;white-space:nowrap}
@media (max-width:300px){.p{grid-template-columns:1fr;padding:11px 12px}.ic{display:none}.t{font-size:14px}.v{flex-wrap:wrap;gap:3px 8px}.v b{font-size:clamp(23px,17vw,28px)}.v u{font-size:16px}.d{font-size:13.5px}.dos,.uno{grid-column:1}.dos{font-size:14px}.n{font-size:14px;white-space:normal;line-height:1.2}}
</style>""".replace("\n", "")
medida("Estilo de las tarjetas", lit(ESTILO), TARJETAS, None, "La hoja de estilo de las tarjetas de cifras. Cambiarla aquí las cambia todas.", True)


def con_vars(variables: str, cuerpo: str) -> str:
    return f"{variables.strip()}\nRETURN\n{cuerpo}" if variables.strip() else cuerpo


def tarjeta(nombre, variables, *partes, descripcion=""):
    medida(nombre, con_vars(variables, html(*partes)), TARJETAS, None, descripcion)


def cifra(nombre, icono, titulo, variables, valor, unidad="", cambio="", dos=None, uno=None, nota=None, descripcion=""):
    """Tarjeta de cifra: icono, título, valor, cambio y, debajo, dos barras (antes y ahora), una barra o una nota."""
    pie = []
    if dos:                                                                              # texto con lo de antes; _a y _b son las cifras
        pie = ["<div class='dos'><i style='width:", ancho("DIVIDE ( _a, MAX ( _a, _b ) )"), "'></i><i class='b' style='width:", ancho("DIVIDE ( _b, MAX ( _a, _b ) )"), "'></i><span>antes ", dos, "</span></div>"]
    elif uno:
        pie = ["<div class='uno'><i><i style='width:", ancho(uno), "'></i></i></div>"]
    elif nota:
        pie = ["<div class='uno n'>", nota, "</div>"]
    tarjeta(nombre, variables, D("[Estilo de las tarjetas]"), "<div class='k p'><div class='ic'>" + ico(icono) + "</div><div><div class='t'>", titulo, "</div><div class='v'><b>", valor,
            f"<u>{unidad}</u>" if unidad else "", "</b>", cambio, "</div></div>", *pie, "</div>", descripcion=descripcion)


def cambio(sube_es_bueno: bool) -> D:
    """Etiqueta con lo que ha cambiado _b frente a _a: verde si es a mejor, roja si es a peor."""
    bueno = "_q > 0" if sube_es_bueno else "_q < 0"
    return D(f"""
IF (
    ISBLANK ( _a ) || ISBLANK ( _b ),
    "",
    VAR _q = DIVIDE ( _b, _a ) - 1
    VAR _igual = ABS ( _q ) < 0.005
    RETURN
        "<span class='d " & IF ( _igual, "", IF ( {bueno}, "ok", "mal" ) ) & "'>"
            & IF ( _igual, "igual", IF ( _q > 0, "▲ ", "▼ " ) & FORMAT ( 100 * ABS ( _q ), "#,0", "es-ES" ) & " %" ) & "</span>"
)""".strip())


AB = lambda m: f"VAR _b = [{m} 2026]\nVAR _a = [{m} 2025]"
cifra("Tarjeta · Pedidos por hora", "ritmo", "Pedidos por hora", AB("Pedidos por hora"), num("_b"), cambio=cambio(True), dos=num("_a"), descripcion="Resumen.")
cifra("Tarjeta · Pedidos por persona y hora", "persona", "Pedidos por persona y hora", AB("Pedidos por persona y hora"), num("_b", 1), cambio=cambio(True), dos=num("_a", 1), descripcion="Resumen.")
cifra("Tarjeta · Horas de persona", "horas", "Horas de persona", AB("Horas de persona").replace("[Horas de persona 2026]", "COALESCE ( [Horas de persona 2026], 0 )"), num("_b"), cambio=cambio(False), dos=num("_a"), descripcion="Resumen y Horas.")
cifra("Tarjeta · Coste por pedido", "caja", "Coste por pedido", AB("Coste por pedido"), num("_b", 2), "€", cambio(False), dos=eur("_a", 2), descripcion="Resumen.")
cifra("Tarjeta · Inversión recuperada", "vuelta", "Inversión recuperada", "VAR _r = [Recuperado]\nVAR _i = [Inversión total]\nVAR _p = 100 * DIVIDE ( _r, _i )", num("_p"), "%",
      D(f'"<span class=\'n\'>" & {num("_r")} & " de " & {eur("_i")} & "</span>"'), uno="DIVIDE ( _r, _i )", descripcion="Resumen. Hasta el último mes elegido.")
R = lambda x: f'"R-" & FORMAT ( {x}, "00" )'
UNO = lambda m, n="_n": f"IF ( ISBLANK ( {n} ), CALCULATE ( [{m}], REMOVEFILTERS ( Robot ), REMOVEFILTERS ( Escena ) ), CALCULATE ( [{m}], REMOVEFILTERS ( Robot ), REMOVEFILTERS ( Escena ), Robot[Robot] = {n} ) )"
RESTO = lambda m, n="_n": f"CALCULATE ( [{m}], REMOVEFILTERS ( Robot ), REMOVEFILTERS ( Escena ), Robot[Robot] <> {n} )"
SUMAR = lambda c, n: f"CALCULATE ( SUM ( 'Registro de robots'[{c}] ), REMOVEFILTERS ( Robot ){f', Robot[Robot] = {n}' if n else ''} )"
cifra("Tarjeta · Pedidos por robot y hora", "caja", D(f'IF ( ISBLANK ( _n ), "Pedidos por robot y hora", "Pedidos por hora del " & {R("_n")} )'),
      f"VAR _n = [Robot elegido]\nVAR _b = {UNO('Pedidos por robot y hora')}\nVAR _o = {RESTO('Pedidos por robot y hora')}\nVAR _e = [Pedidos por robot y hora del estudio]", num("_b", 1),
      nota=D(f'IF ( ISBLANK ( _n ), "El estudio decía " & {num("_e", 1)}, "Los demás robots: " & {num("_o", 1)} )'), descripcion="Robots.")
cifra("Tarjeta · Robots en servicio", "enchufe", D(f'IF ( ISBLANK ( _n ), "Robots en servicio", {R("_n")} & " en servicio" )'),
      f"VAR _n = [Robot elegido]\nVAR _b = 100 * {UNO('Robots en servicio')}\nVAR _prev = IF ( ISBLANK ( _n ), {SUMAR('Turnos previstos', '')}, {SUMAR('Turnos previstos', '_n')} )\nVAR _serv = IF ( ISBLANK ( _n ), {SUMAR('Turnos en servicio', '')}, {SUMAR('Turnos en servicio', '_n')} )\n"
      "VAR _turnos = CALCULATE ( [Número de turnos], Calendario[Año] = 2026 )\nVAR _s = DIVIDE ( _serv, _turnos )\nVAR _p = DIVIDE ( _prev, _turnos )", D(f'IF ( _prev > 0, {num("_b", 1)}, "–" )'), "%",
      nota=D(f'IF ( NOT _prev > 0, "Sin turnos con estos filtros", IF ( ISBLANK ( _n ), {num("_s", 1)} & " de " & IF ( ABS ( _p - ROUND ( _p, 0 ) ) < 0.00001, {num("_p")}, {num("_p", 1)} ) & " en un turno normal", _serv & " de " & _prev & " turnos" ) )'), descripcion="Robots.")
cifra("Tarjeta · Horas ahorradas", "alza", "Horas ahorradas", "VAR _h = COALESCE ( [Horas ahorradas], 0 )\nVAR _meses = COUNTROWS ( FILTER ( Calendario, Calendario[Robots] > 0 ) )\nVAR _p = _h / MAX ( 1, _meses ) / 152", num("_h"),
      nota=D(f'IF ( COUNTROWS ( VALUES ( Turno[Turno] ) ) = 4, "Equivalen a " & {num("_p")} & " personas a jornada completa", "Contando todos los turnos" )'), descripcion="Horas. Una jornada completa son 152 horas al mes.")
cifra("Tarjeta · Horas trabajadas por los robots", "robots", "Horas trabajadas por los robots", "VAR _b = COALESCE ( CALCULATE ( [Horas trabajadas por los robots], Calendario[Año] = 2026 ), 0 )\nVAR _p = DIVIDE ( _b, [Horas de persona 2026] )", num("_b"),
      nota=D(f'IF ( ISBLANK ( _p ), "Sin turnos con estos filtros", {num("_p", 1)} & " por cada hora de persona" )'), descripcion="Horas.")
cifra("Tarjeta · Kilómetros por persona y turno", "pasos", "Kilómetros por persona y turno", AB("Kilómetros por persona y turno"), num("_b", 1), cambio=cambio(False), dos=num("_a", 1), descripcion="Horas.")
cifra("Tarjeta · Pedidos servidos el mismo día", "camion", "Pedidos servidos el mismo día", AB("Servidos el mismo día") + "\nVAR _p = 100 * _b\nVAR _d = 100 * ( _b - _a )\nVAR _dd = ABS ( _d )", num("_p", 1), "%",
      D(f'IF ( ISBLANK ( _a ) || ISBLANK ( _b ), "", "<span class=\'d " & IF ( _d >= 0, "ok\'>▲ ", "mal\'>▼ " ) & {num("_dd", 1)} & " puntos</span>" )'), dos=pct("_a", 1), descripcion="Horas. No depende del turno.")
cifra("Tarjeta · Inversión", "renta", "Inversión", "VAR _i = [Inversión total]\nVAR _p = [Presupuesto total]\nVAR _d = 100 * ( DIVIDE ( _i, _p ) - 1 )", num("_i"), "€",
      D(f'"<span class=\'d " & IF ( _d > 10, "mal", "avi" ) & "\'>+" & {num("_d", 1)} & " %</span>"'), nota=D(f'"Presupuesto: " & {eur("_p")}'), descripcion="Rentabilidad.")
cifra("Tarjeta · Ahorro neto al mes", "alza", "Ahorro neto al mes", "VAR _b = [Neto medio]\nVAR _e = [Neto medio del estudio]", num("_b"), "€", nota=D(f'"El estudio decía " & {eur("_e")}'), descripcion="Rentabilidad. Media de junio a noviembre de 2026.")
cifra("Tarjeta · Recuperado hasta noviembre", "vuelta", "Recuperado hasta noviembre", "VAR _r = CALCULATE ( [Recuperado], REMOVEFILTERS ( Calendario ) )\nVAR _i = [Inversión total]\nVAR _p = 100 * DIVIDE ( _r, _i )", num("_p"), "%",
      D(f'"<span class=\'n\'>" & {eur("_r")} & "</span>"'), uno="DIVIDE ( _r, _i )", descripcion="Rentabilidad.")
cifra("Tarjeta · Se recupera en", "cal", "Se recupera en", "VAR _m = [Meses hasta recuperar]\nVAR _e = [Meses hasta recuperar del estudio]\nVAR _f = EDATE ( DATE ( 2026, 2, 1 ), _e )", D(CUANDO("_m").replace("_f", "_g")),
      nota=D(f'IF ( ISBLANK ( _e ), "El estudio tampoco lo recupera", "El estudio decía " & {mes_largo("_f")} )'), descripcion="Rentabilidad.")
cifra("Tarjeta · Resultado a cinco años", "meta", "Resultado a cinco años", "VAR _b = [Resultado a cinco años]\nVAR _c = ABS ( _b )\nVAR _t = [TIR]", D(f'IF ( _b > 0, "+", "−" ) & {num("_c")}'), "€",
      nota=D(f'IF ( ISBLANK ( _t ), "No se recupera en cinco años", "Rentabilidad del " & {pct("_t")} & " al año (TIR)" )'), descripcion="Rentabilidad.")

# ------------------------------------------------------------------ decisiones, ficha del robot, cambios en la hora, cabeceras y navegación
CSS_DECISION = ("<style>" + RAIZ + ".k{display:grid;grid-template-columns:38px 1fr 20px;gap:13px;align-items:center;padding:4px 11px}"
                ".i{width:38px;height:38px;border-radius:10px;display:grid;place-items:center;background:#E4F4EE;color:#005442}.i svg{width:21px}.i.a{background:#FCF0DE;color:#8A5A00}.k>svg{width:18px;color:#7A868A}"
                "b{font-weight:600;font-size:16.5px;display:block;line-height:1.25}span{font-size:15px;color:#5B676B;line-height:1.28;display:block;text-wrap:balance}"
                "@media (max-width:450px){.k{grid-template-columns:1fr 16px;gap:8px;padding:6px 10px 6px 13px}.i{display:none}b{font-size:15px}span{font-size:13.5px;text-wrap:pretty}}</style>")


def decision(nombre, icono, aviso, variables, titulo, texto, descripcion):
    tarjeta(nombre, variables, CSS_DECISION + f"<div class='k'><div class='i{' a' if aviso else ''}'>" + ico(icono) + "</div><div><b>", titulo, "</b><span>", texto, "</span></div>" + ico("ir") + "</div>", descripcion=descripcion)


decision("Decisión · Más robots", "robots", False, f"""
VAR _t = ADDCOLUMNS ( ALL ( Opciones ), "@c", [Coste de cada pedido de más] )
VAR _mejor = TOPN ( 1, _t, [@c], ASC, Opciones[Orden], ASC )
VAR _tipo = MAXX ( _mejor, Opciones[Tipo] )
VAR _n = MAXX ( _mejor, Opciones[Robots nuevos] )
VAR _m = [Meses que aguanta la nave]
VAR _f = EDATE ( DATE ( 2026, 11, 1 ), _m )""", D('IF ( _tipo = "Robots", "Estudiar " & _n & " robots más", "No comprar más robots por ahora" )'),
         D(f'"La nave aguanta " & IF ( ISBLANK ( _m ), "más de seis años", "hasta " & {mes_largo("_f")} ) & ". Después, " & SWITCH ( _tipo, "Robots", "con estos supuestos, comprar robots", "Noche", "abrir una noche a la semana", "poner una persona más por turno" ) & " sale más barato"'),
         "Resumen. Cambia con los supuestos de Rentabilidad.")
FALTAS = lambda op: f"1 - CALCULATE ( [Robots en servicio], REMOVEFILTERS ( Calendario ), REMOVEFILTERS ( Turno ), REMOVEFILTERS ( Robot ), Calendario[Periodo] >= 202609, Robot[Robot] {op} 7 )"
decision("Decisión · R-07", "llave", True, f"VAR _a = {FALTAS('=')}\nVAR _b = {FALTAS('<>')}", "Llevar el R-07 al servicio técnico",
         D(f'"Averiado en el " & {pct("_a")} & " de sus turnos desde septiembre; el resto, en el " & {pct("_b")}'), "Resumen. No depende de los filtros.")
NOCHES = lambda a: f'CALCULATE ( [Número de turnos], REMOVEFILTERS ( Calendario ), REMOVEFILTERS ( Turno ), Calendario[Año] = {a}, Calendario[Número de mes] >= 6 && Calendario[Número de mes] <= 11, Turno[Turno] = "Noche" )'
decision("Decisión · La noche", "luna", False, f"VAR _b = {NOCHES(2026)}\nVAR _a = {NOCHES(2025)}\nVAR _c = 48 * [Precio de la hora]", "Dejar la noche solo para los picos",
         D(f'_b & " noches entre junio y noviembre; en 2025 fueron " & _a & ". Cada una cuesta " & {eur("_c")}'), "Resumen. No depende de los filtros.")
CSS_FICHA = ("<style>" + RAIZ + ".k{padding:15px 17px}h2{font-size:18.5px;font-weight:600;line-height:1.25;display:flex;justify-content:space-between;align-items:baseline}"
             ".e{font-size:14px;font-weight:600;padding:3px 10px;border-radius:8px;background:#E4F4EE;color:#00684F}.e.a{background:#FCF0DE;color:#7A4F00}p{font-size:15.5px;line-height:1.45;color:#5B676B;margin-top:4px!important}"
             ".f{display:grid;grid-template-columns:.92fr 1.2fr 1.02fr 1.02fr;gap:1px;background:#EDF1F2;border:1px solid #E0E7E9;border-radius:12px;overflow:hidden;margin-top:11px!important}.f.t{grid-template-columns:.8fr 1fr 1.25fr}.f div{background:#fff;padding:9px 12px 10px}.f span{display:block;font-size:15px;color:#5B676B}.f b{font-size:22px;font-weight:600;line-height:1.25;display:block}.f small{font-size:14.5px;color:#5B676B;display:block}"
             "@media (max-width:450px){.k{padding:12px 13px}h2{font-size:16.5px}p{font-size:14.5px}.f{grid-template-columns:1fr 1fr}.f.t{grid-template-columns:1fr}.f div{padding:7px 10px}.f span{font-size:14px}.f small{font-size:13.5px}.f.t div{display:flex;justify-content:space-between;align-items:baseline;gap:8px}.f.t b{font-size:18px;white-space:nowrap}}</style>")
tarjeta("Ficha del robot", f"""
VAR _n = [Robot destacado]
VAR _elegido = NOT ISBLANK ( [Robot elegido] )
VAR _prev = {SUMAR("Turnos previstos", "_n")}
VAR _faltas = _prev - {SUMAR("Turnos en servicio", "_n")}
VAR _s = {UNO("Robots en servicio")}
VAR _so = {RESTO("Robots en servicio")}
VAR _p = {UNO("Pedidos por robot y hora")}
VAR _po = {RESTO("Pedidos por robot y hora")}
VAR _e = {UNO("Minutos esperando")}
VAR _eo = {RESTO("Minutos esperando")}
VAR _x = {UNO("Minutos atascado")}
VAR _xo = {RESTO("Minutos atascado")}
VAR _mal = _s < 0.9
VAR _primero = MINX ( FILTER ( Calendario, Calendario[Robots] > 0 ), Calendario[Número de mes] )
VAR _ultimo = MAXX ( FILTER ( Calendario, Calendario[Robots] > 0 ), Calendario[Número de mes] )
VAR _frase =
    IF ( _elegido, "", "Es el que menos ha estado en servicio. " )
        & IF (
            _mal,
            "Se ha perdido " & _faltas & " de sus " & _prev & " turnos" & IF ( _n = 7 && _ultimo > 8, IF ( _primero < 9, ", casi todos desde septiembre", "" ) & ", por la batería", "" ) & ".",
            "Ha faltado a " & _faltas & " de sus " & _prev & " turnos."
        )""",
        CSS_FICHA + "<div class='k'>", D("""IF ( NOT _prev > 0, "<h2>Sin robots trabajando</h2><p>Con estos filtros no hubo ningún turno con robots. Prueba con otro mes u otro turno.</p>", """
        + html("<h2><span>", D(R("_n")), "</span><span class='e", D('IF ( _mal, " a\'>Revisar", "\'>Bien" )'), "</span></h2><p>", D("_frase"), "</p><div class='f'><div><span>En servicio</span><b>", pct("_s"), "</b><small>el resto, ", pct("_so"),
               "</small></div><div><span>Pedidos por hora</span><b>", num("_p", 1), "</b><small>el resto, ", num("_po", 1), "</small></div><div><span>Esperando</span><b>", num("_e", 1), " min</b><small>el resto, ", num("_eo", 1),
               "</small></div><div><span>Atascado</span><b>", num("_x", 1), " min</b><small>el resto, ", num("_xo", 1), "</small></div></div>") + " )"), "</div>",
        descripcion="Robots. El robot elegido o, si no hay ninguno, el que menos ha estado en servicio.")
MIN26 = lambda m: f"CALCULATE ( [{m}], Calendario[Año] = 2026 ) - CALCULATE ( [{m}], Calendario[Año] = 2025 )"
MAS = lambda x: D(f'IF ( {x} > 0, "+", "−" ) & FORMAT ( ABS ( {x} ), "#,0.0", "es-ES" ) & " min"')
tarjeta("Qué ha cambiado en la hora", f"""
VAR _hay = [Horas de persona 2026] > 0 && [Horas de persona 2025] > 0
VAR _a = {MIN26("Minutos andando")}
VAR _c = {MIN26("Minutos cogiendo artículos")}
VAR _r = {MIN26("Minutos en el puesto o esperando")}""",
        CSS_FICHA + "<div class='k'><h2>Qué ha cambiado en cada hora</h2>", D('IF ( _hay, ' + html("<div class='f t'><div><span>Andando</span><b>", MAS("_a"), "</b></div><div><span>Cogiendo artículos</span><b>", MAS("_c"), "</b></div><div><span>En el puesto o esperando</span><b>", MAS("_r"), "</b></div></div>") + ' )'),
        "<p style='margin-top:12px!important'>El trayecto hasta el puesto de empaquetado lo hacen ahora los robots.</p><p>Las personas se miden siempre en conjunto. Las cámaras guardan posiciones, sin caras ni nombres.</p></div>", descripcion="Horas. Minutos de cada hora, 2026 menos 2025.")
CSS_CAB = ("<style>" + RAIZ + ".k{display:flex;align-items:center;justify-content:space-between;gap:24px}h1{font-size:30px;font-weight:600;line-height:1.15;letter-spacing:-.2px}p{font-size:16px;color:#5B676B;margin-top:3px!important}"
           ".c{display:flex;gap:10px;flex:none}.c span{height:42px;padding:0 14px;border-radius:11px;background:#fff;border:1px solid #E0E7E9;display:flex;align-items:center;gap:9px;font-size:15.5px;white-space:nowrap}.c svg{width:18px;height:18px;color:#5B676B;flex:none}.m{display:none!important}"
           "@media (max-width:600px){.k{display:block}h1{font-size:23px}p{font-size:14px;line-height:1.35}.c{position:absolute;left:0;right:0;bottom:0;gap:8px}.c span{height:38px;padding:0 12px;font-size:14px;flex:1}.c .e{display:none}.c .m{display:flex!important}.c .q{flex:0 0 42px;justify-content:center}}</style>")
PAGINAS = {"resumen": ("Resumen", "Resultado de los 20 robots"), "robots": ("Robots", "Cómo trabajan los robots"), "horas": ("Horas", "Horas del equipo"), "renta": ("Rentabilidad", "Coste y rentabilidad")}
CSS_NAV = ("<style>" + RAIZ + ".b{position:absolute;left:8px;width:83px;height:67px;border-radius:12px;display:flex;flex-direction:column;align-items:center;gap:5px;padding:10px 0 8px;font-size:13px;line-height:1.3;color:#5B676B}"
           ".b svg{width:25px;height:25px}.si{background:#E4F4EE;color:#005442;font-weight:600}.m{background:#005442;color:#fff;font-weight:600}.c{display:none}"
           "@media (min-width:200px){.k{display:grid;grid-template-columns:repeat(4,1fr);gap:4px;padding:4px}.b{position:static;width:auto;height:auto;border-radius:9px;font-size:13.5px;justify-content:center;padding:0}.b svg,.m,.o,.l{display:none}.c{display:inline}.si{background:#005442;color:#fff}}</style>")
ROTULO = {"renta": "<span class='l'>Rentabilidad</span><span class='c'>Dinero</span>"}                    # en el móvil no cabe la palabra entera
SITIO_NAV = {"menu": 18, "resumen": 105, "robots": 178, "horas": 251, "renta": 324, "datos": 995}
for clave, (corto, largo) in PAGINAS.items():
    sub = D("[Frase de la comparación]") if clave != "renta" else "Desde marzo de 2026, cuando llegaron los primeros. Nave y cifras ficticias"
    tarjeta(f"Cabecera · {corto}", "", CSS_CAB + f"<div class='k'><div><h1>{largo}</h1><p>", sub, "</p></div><div class='c'><span>" + ico("filtro" if clave == "renta" else "cal"),
            *(["<i class='e' style='font-style:normal'>", D("[Supuestos elegidos]"), "</i><i class='m' style='font-style:normal'>Supuestos</i>"] if clave == "renta" else [D("[Periodo corto]")]), "</span>",
            *([] if clave == "renta" else ["<span class='e'>" + ico("horas"), D("[Turnos y robot elegidos]" if clave == "robots" else "[Turnos elegidos]"), "</span>"]), "<span class='m q'>" + ico("datos") + "</span></div></div>",
            descripcion="Título de la página, lo que se está comparando y los filtros elegidos.")
    tarjeta(f"Navegación · {corto}", "", CSS_NAV + f"<div class='k'><div class='b m' style='top:{SITIO_NAV['menu']}px'>{ico('menu')}Menú</div>"
            + "".join(f"<div class='b{' si' if k == clave else ''}' style='top:{SITIO_NAV[k]}px'>{ico(k)}{ROTULO.get(k, n)}</div>" for k, (n, _) in PAGINAS.items())
            + f"<div class='b o' style='top:{SITIO_NAV['datos']}px'>{ico('datos')}Datos</div></div>", descripcion="El dibujo de la barra de la izquierda. Encima van botones transparentes.")
CSS_DATOS = ("<style>" + RAIZ + ".k{overflow:auto;font-size:15.5px;line-height:1.5;color:#5B676B}.k p{margin-bottom:14px!important}b{color:#15211E;font-weight:600;display:block}</style>")
tarjeta("De dónde sale todo", "VAR _n = CALCULATE ( COUNTROWS ( Registro ), REMOVEFILTERS () )", CSS_DATOS + "<div class='k'><p><b>La nave es ficticia</b>Seis pasillos, cuatro puestos y seis personas por turno. Los pedidos, los robots y sus atascos salen de una simulación hecha para este informe, con ", num("_n"),
        " turnos entre enero de 2025 y noviembre de 2026.</p><p><b>Cómo se mide</b>Ocho cámaras 3D con IA siguen a robots y personas. Guardan cinco posiciones por segundo, sin caras ni nombres. Llevan puestas desde diciembre de 2024, para medir antes y después.</p>"
        "<p><b>Antes y después</b>Los 20 robots llegaron entre marzo y mayo de 2026. Se comparan los meses con los 20 con los mismos meses de 2025.</p>"
        "<p><b>El dinero</b>La hora cuesta 26,42 €, la media de España en el tercer trimestre de 2026 según el INE (ine.es/dyngs/Prensa/ETCL3T26.htm). Los 30.000 € por robot, el 20 % al año de mantenimiento y las demás partidas son supuestos. En Rentabilidad se pueden cambiar los que mueven el ahorro. El coste por pedido incluye la inversión repartida en los años de vida de los robots.</p>"
        "<p><b>Qué cuenta como ahorro</b>Las horas que esos pedidos habrían necesitado al ritmo de 2025, menos las trabajadas. No incluye plus de noche ni el valor de servir antes. Una jornada completa son 152 horas al mes.</p></div>", descripcion="Panel «Datos»: qué es ficticio, qué es supuesto y cómo se calcula.")
