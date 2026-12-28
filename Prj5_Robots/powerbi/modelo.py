"""El modelo semántico del informe (TMDL): tablas, relaciones y medidas.

- Los hechos son los CSV de Prj5_Robots/datos (exporta_datos.py). La carpeta está en el parámetro CarpetaDatos de Power Query.
- Las dimensiones (meses, turnos, robots…) son tablas calculadas pequeñas: van escritas en el modelo.
- Los cuatro supuestos del dinero son parámetros («What if») con su deslizador.
escribe(destino, prueba=True) deja una variante con los datos dentro (DATATABLE), para probar las medidas con el motor de
Power BI suelto, sin abrir Desktop ni Power Query (pruebas/consulta_modelo.ps1).
"""
from __future__ import annotations

import json
import re
import shutil
import uuid
from pathlib import Path

from exporta_datos import COLUMNAS, DATOS, tablas as datos_de
from medidas import MEDIDAS

ESPACIO = uuid.UUID("7c0e5b1a-2f64-4d0b-9b1d-20261223a5e1")
NOMBRE = "Prj5_Robots"
ESQ = "https://developer.microsoft.com/json-schemas/fabric"
TMDL = {"int": "int64", "num": "double", "text": "string", "date": "dateTime"}
M = {"int": "Int64.Type", "num": "type number", "text": "type text", "date": "type date"}
DAX = {"int": "INTEGER", "num": "DOUBLE", "text": "STRING", "date": "DATETIME"}
FORMATO = {"int": "0", "num": "#,0.0", "text": None, "date": "dd/mm/yyyy"}
MES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]

# tabla del modelo: (archivo, qué es)
HECHOS = {
    "Registro": ("turnos", "Una fila por turno trabajado, de enero de 2025 a noviembre de 2026: pedidos, horas, kilómetros y lo que hicieron los robots. Datos ficticios."),
    "Pedidos por día": ("dias", "Pedidos que entran cada día y los que se quedan para el siguiente. Datos ficticios."),
    "Estudio": ("estudio", "Lo que preveía el estudio previo para cada día: pedidos, turnos y robots en la nave."),
    "Registro de robots": ("robots", "Lo que ha hecho cada robot en cada mes y turno. Datos ficticios."),
    "Atascos": ("atascos", "Minutos de robot parado en cada zona de la nave, por mes, turno y hora del día. Datos ficticios."),
    "Curva": ("curva", "Pedidos por hora que calculó el estudio con cada número de robots y seis personas."),
    "Opciones": ("opciones", "Formas de sacar más pedidos y lo que calcula la simulación para cada una."),
    "Inversión": ("inversion", "Lo que se presupuestó y lo que se gastó en cada partida, en euros. Supuestos."),
    "Demanda": ("demanda", "Pedidos por día laborable que se esperan cada mes, antes de aplicar el crecimiento elegido."),
    "Escena": ("escena", "Por dónde pasan robots, personas y carros en los cinco minutos que se ven en la nave, y el dibujo de cada pasillo en el suelo."),
    "Actividad": ("actividad", "Lo que va pasando en la nave durante esos cinco minutos."),
}
OCULTAS = {"Escena", "Actividad"}


def guid(*partes) -> str:
    return str(uuid.uuid5(ESPACIO, "/".join(map(str, partes))))


def escribir(ruta: Path, texto: str) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_bytes(texto.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))


def escribir_json(ruta: Path, obj) -> None:
    escribir(ruta, json.dumps(obj, ensure_ascii=False, indent=2))


def q(n: str) -> str:
    return n if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", n) else "'" + n.replace("'", "''") + "'"


def valor(v, tipo: str) -> str:
    if v is None:
        return "BLANK ()"
    return '"' + str(v).replace('"', '""') + '"' if tipo in ("text", "date") else repr(v)


def datatable(columnas: list[tuple[str, str]], filas: list[tuple]) -> list[str]:
    cab = ", ".join(f'"{n}", {DAX[t]}' for n, t in columnas)
    return [f"DATATABLE ( {cab}, {{", *("\t{ " + ", ".join(valor(v, t) for v, (_, t) in zip(f, columnas)) + " }" + ("," if i < len(filas) - 1 else "") for i, f in enumerate(filas)), "} )"]


# ------------------------------------------------------------------ dimensiones y tablas de apoyo, escritas en el modelo
def calendario() -> list[tuple]:
    filas = []
    for k in range(23):
        a, m = 2025 + k // 12, k % 12 + 1
        proyecto = k - 13 if k >= 14 else None                                    # marzo de 2026 es el mes 1
        filas.append((a * 100 + m, f"{a}-{m:02d}-01", a, m, MES[m - 1], MES[m - 1][:3], f"{MES[m - 1][:3]} {a}", 0 if proyecto is None else {1: 8, 2: 14}.get(proyecto, 20), proyecto, int(3 <= m <= 11)))
    return filas


# nombre: (descripción, [(columna, tipo, formato, ordenada por, oculta)], partición DAX)
def dimensiones() -> dict[str, tuple]:
    dt = lambda col, filas: (col, datatable([(c[0], c[1]) for c in col], filas))
    c = lambda n, t="text", f=None, orden=None, oculta=False: (n, t, f if f else ("0" if t == "int" else None), orden, oculta)
    mas = lambda k: f"{2026 + (1 + k) // 12}-{(1 + k) % 12 + 1:02d}-01"
    parametro = lambda col, formato, dax: ([(col, "num" if "DIVIDE" in dax else "int", formato, None, False, True)], [dax])
    d = {
        "Calendario": ("Los meses, de enero de 2025 a noviembre de 2026, con los robots que había en la nave en cada uno.", *dt(
            [c("Periodo", "int", oculta=True), c("Fecha", "date", "mmmm yyyy"), c("Año", "int"), c("Número de mes", "int", oculta=True), c("Mes", orden="Número de mes"), c("Mes corto", orden="Número de mes"),
             c("Mes y año", orden="Periodo"), c("Robots", "int"), c("Mes del proyecto", "int", oculta=True), c("Con robots", "int", oculta=True)], calendario())),
        "Turno": ("Los turnos de la nave. El sábado se trabaja por la mañana y por la tarde.", *dt([c("Turno", orden="Orden"), c("Orden", "int", oculta=True)], [("Mañana", 1), ("Tarde", 2), ("Noche", 3), ("Sábado", 4)])),
        "Robot": ("Los 20 robots.", *dt([c("Robot", "int", oculta=True), c("Nombre", orden="Robot"), c("Corto", orden="Robot")], [(n, f"R-{n:02d}", f"{n:02d}") for n in range(1, 21)])),
        "Pasillo": ("Las zonas de la nave: seis pasillos, el cruce y los puestos de empaquetado.", *dt([c("Zona", "int", oculta=True), c("Pasillo", orden="Zona"), c("Es pasillo", "int", oculta=True)],
                                                                                              [*((i, l, 1) for i, l in enumerate("ABCDEF")), (6, "Cruce", 0), (7, "Puestos", 0)])),
        "Hora": ("Las horas del día, ordenadas desde las seis de la mañana.", *dt([c("Hora", "int", orden="Orden"), c("Orden", "int", oculta=True)], [(h, (h + 18) % 24) for h in range(24)])),
        "Caja": ("Los 60 meses que siguen a la compra. El mes 0 es el del pago.", *dt([c("Mes", "int"), c("Fecha", "date", "mmmm yyyy")], [(k, mas(k)) for k in range(61)])),
        "Comparativa": ("Las filas de la tabla que compara el estudio con lo ocurrido.", *dt([c("Indicador", orden="Orden"), c("Orden", "int", oculta=True)],
                        [(n, i + 1) for i, n in enumerate(["Pedidos por hora", "Horas de persona", "Coste por pedido", "Inversión", "Ahorro neto al mes", "Se recupera"])])),
        "Plazos": ("Los plazos de la tabla de rentabilidad.", *dt([c("Plazo", orden="Meses"), c("Meses", "int", oculta=True)], [("1 año", 12), ("3 años", 36), ("5 años", 60)])),
        "Conceptos": ("Las filas de la tabla de rentabilidad. El total es el resultado.", *dt([c("Concepto", orden="Orden"), c("Orden", "int", oculta=True)], [("Ahorro en horas", 1), ("Mantener los robots", 2), ("Inversión", 3)])),
        "Hora de una persona": ("Supuesto: lo que cuesta una hora de trabajo. 26,42 € es la media de España en el tercer trimestre de 2026 (INE).", *parametro("Euros por hora", '#,0.00 "€"', 'SELECTCOLUMNS ( GENERATESERIES ( 1600, 4400, 2 ), "Euros por hora", DIVIDE ( [Value], 100 ) )')),
        "Mantenimiento": ("Supuesto: mantenimiento de los robots al año, en tanto por ciento de su precio.", *parametro("Porcentaje al año", '0 "%"', 'SELECTCOLUMNS ( GENERATESERIES ( 5, 40, 1 ), "Porcentaje al año", [Value] )')),
        "Años de vida": ("Supuesto: años que duran los robots.", *parametro("Años", '0 "años"', 'SELECTCOLUMNS ( GENERATESERIES ( 3, 10, 1 ), "Años", [Value] )')),
        "Crecimiento": ("Supuesto: lo que crecen los pedidos cada año, en tanto por ciento.", *parametro("Crecimiento al año", '0 "%"', 'SELECTCOLUMNS ( GENERATESERIES ( 0, 20, 1 ), "Crecimiento al año", [Value] )')),
    }
    return d


RELACIONES = [("Registro", "Periodo", "Calendario", "Periodo"), ("Pedidos por día", "Periodo", "Calendario", "Periodo"), ("Estudio", "Periodo", "Calendario", "Periodo"),
              ("Registro de robots", "Periodo", "Calendario", "Periodo"), ("Atascos", "Periodo", "Calendario", "Periodo"), ("Registro", "Turno", "Turno", "Turno"),
              ("Registro de robots", "Turno", "Turno", "Turno"), ("Atascos", "Turno", "Turno", "Turno"), ("Registro de robots", "Robot", "Robot", "Robot"),
              ("Atascos", "Zona", "Pasillo", "Zona"), ("Atascos", "Hora", "Hora", "Hora"), ("Estudio", "Robots", "Curva", "Robots")]


# ------------------------------------------------------------------ TMDL
def tabla(nombre, desc, columnas, particion, calculada, oculta=False) -> str:
    """columnas: (nombre, tipo, formato, ordenada por, oculta[, parámetro])."""
    L = [f"/// {desc}", f"table {q(nombre)}", *(["\tisHidden"] if oculta else []), f"\tlineageTag: {guid('tabla', nombre)}", ""]
    for c, tipo, formato, orden, tapada, *resto in columnas:
        L += [f"\tcolumn {q(c)}", f"\t\tdataType: {TMDL[tipo]}", *(["\t\tisHidden"] if tapada else []), *([f"\t\tformatString: {formato}"] if formato else []), f"\t\tlineageTag: {guid('columna', nombre, c)}",
              "\t\tsummarizeBy: none", *(["\t\tisNameInferred"] if calculada else []), f"\t\tsourceColumn: {f'[{c}]' if calculada else c}", *([f"\t\tsortByColumn: {q(orden)}"] if orden else []), ""]
        if resto and resto[0]:
            L += ["\t\textendedProperty ParameterMetadata =", "\t\t\t\t{", '\t\t\t\t  "version": 0', "\t\t\t\t}", ""]
        L += ["\t\tannotation SummarizationSetBy = User", ""]
    L += [f"\tpartition {q(nombre)} = {'calculated' if calculada else 'm'}", "\t\tmode: import", "\t\tsource =", *("\t\t\t\t" + x for x in particion), ""]
    if not calculada:
        L += ["\tannotation PBI_ResultType = Table", ""]
    return "\n".join(L) + "\n"


def lectura(archivo: str) -> list[str]:
    """Power Query de un CSV: leer, poner cabeceras, los huecos como nulos y cada columna con su tipo."""
    col = COLUMNAS[archivo]
    lista = "{" + ", ".join(f'"{c}"' for c, _ in col) + "}"
    return ["let", f'    Origen = Csv.Document(File.Contents(CarpetaDatos & "{archivo}.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),',
            "    Cabeceras = Table.PromoteHeaders(Origen, [PromoteAllScalars = true]),", f'    Huecos = Table.ReplaceValue(Cabeceras, "", null, Replacer.ReplaceValue, {lista}),',
            f'    Tipos = Table.TransformColumnTypes(Huecos, {{{", ".join(f"{{{chr(34)}{c}{chr(34)}, {M[t]}}}" for c, t in col)}}}, "en-US")', "in", "    Tipos"]


def medidas_tmdl() -> str:
    L = ["/// Las medidas del informe", "table Medidas", f"\tlineageTag: {guid('tabla', 'Medidas')}", ""]
    for m in MEDIDAS:
        lineas = [x for x in m.expr.splitlines() if x.strip()]
        L += [f"\t/// {m.descripcion}"] if m.descripcion else []
        L += [f"\tmeasure {q(m.nombre)} =" + (f" {lineas[0].strip()}" if len(lineas) == 1 else "")]
        L += ["\t\t\t" + x for x in lineas] if len(lineas) > 1 else []
        L += [*([f"\t\tformatString: {m.formato}"] if m.formato else []), *(["\t\tisHidden"] if m.oculta else []), f"\t\tdisplayFolder: {m.carpeta}", f"\t\tlineageTag: {guid('medida', m.nombre)}", ""]
    L += ["\tcolumn Oculta", "\t\tisHidden", f"\t\tlineageTag: {guid('columna', 'Medidas', 'Oculta')}", "\t\tsummarizeBy: none", "\t\tisNameInferred", "\t\tsourceColumn: [Oculta]", "",
          "\t\tannotation SummarizationSetBy = Automatic", "", "\tpartition Medidas = calculated", "\t\tmode: import", '\t\tsource = ROW ( "Oculta", BLANK () )', ""]
    return "\n".join(L) + "\n"


def escribe(destino: Path, prueba=False) -> dict:
    """Escribe la carpeta definition del modelo. prueba=True: los datos van dentro, en DATATABLE."""
    shutil.rmtree(destino, ignore_errors=True)
    escribir(destino / "database.tmdl", "database\n\tcompatibilityLevel: 1606\n\n")
    datos, tab = datos_de(), {}
    for n, (archivo, desc) in HECHOS.items():
        cols = [(c, t, FORMATO[t], "Orden" if (n, c) in {("Opciones", "Opción"), ("Inversión", "Partida")} else None, c in ("Periodo", "Orden") or (n, c) == ("Atascos", "Zona")) for c, t in COLUMNAS[archivo]]
        tab[n] = tabla(n, desc, cols, datatable(COLUMNAS[archivo], datos[archivo]) if prueba else lectura(archivo), prueba, n in OCULTAS)
    for n, (desc, cols, particion) in dimensiones().items():
        tab[n] = tabla(n, desc, cols, particion, True)
    tab["Medidas"] = medidas_tmdl()
    for n, t in tab.items():
        escribir(destino / "tables" / f"{n}.tmdl", t)
    escribir(destino / "relationships.tmdl", "".join(f"relationship {guid('relacion', a, b, c)}\n\tfromColumn: {q(a)}.{q(b)}\n\ttoColumn: {q(c)}.{q(e)}\n\n" for a, b, c, e in RELACIONES))
    if not prueba:
        carpeta = str(DATOS) + "\\"
        escribir(destino / "expressions.tmdl", f'/// Carpeta con los CSV. Si mueves el proyecto, cámbiala en Transformar datos → Editar parámetros.\nexpression CarpetaDatos = "{carpeta}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n\tlineageTag: {guid("expresion", "CarpetaDatos")}\n\n\tannotation PBI_ResultType = Text\n\n')
    escribir(destino / "model.tmdl", "\n".join([
        "/// Resultado de poner 20 robots en un almacén: antes y después, horas, coste y rentabilidad. Nave y cifras ficticias.",
        "model Model", "\tculture: es-ES", "\tdefaultPowerBIDataSourceVersion: powerBI_V3", "\tdiscourageImplicitMeasures", "\tsourceQueryCulture: es-ES",
        "\tdataAccessOptions", "\t\tlegacyRedirects", "\t\treturnErrorValuesAsNull", "",
        "annotation __PBI_TimeIntelligenceEnabled = 0", "", "annotation PBI_QueryOrder = " + json.dumps(["CarpetaDatos", *HECHOS], ensure_ascii=False), "",
        *(f"ref table {q(n)}" for n in tab), "", *([] if prueba else ["ref expression CarpetaDatos", ""])]) + "\n")
    return {"tablas": len(tab), "medidas": len(MEDIDAS)}
