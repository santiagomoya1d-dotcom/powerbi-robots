# 20 robots en la nave · el resultado, seis meses después

**Un informe de Power BI para después de decidir. Una nave ficticia puso 20 robots en la primavera de 2026, tras un estudio previo. El informe enseña qué ha cambiado, cuánto ha costado, cuándo se recupera y qué conviene hacer ahora. La nave se ve en 3D, con cada robot en movimiento.**

La nave, los robots y sus precios son ficticios. Construido con IA (Claude) como compañero de desarrollo. Forma parte de una serie de proyectos con Power BI, tras [el almacén isométrico](https://github.com/santiagomoya1d-dotcom/powerbi-almacen-isometrico), [la torre de control global](https://github.com/santiagomoya1d-dotcom/powerbi-torre-control-global) y [Bullwhip](https://github.com/santiagomoya1d-dotcom/powerbi-bullwhip).

**Ábrelo en el navegador, sin instalar nada: [santiagomoya1d-dotcom.github.io/powerbi-robots](https://santiagomoya1d-dotcom.github.io/powerbi-robots/).** Es la versión web, con las mismas cifras y la misma nave. Funciona en el móvil y en el ordenador.

![Página Resumen: cinco cifras con el antes y el ahora, la nave en 3D con los robots en marcha, lo que decía el estudio frente a lo que ha pasado, tres decisiones y cuatro gráficas](docs/captura-resumen.webp)

> **English summary.** A Power BI report for after the decision. A fictional warehouse put 20 picking robots to work in spring 2026, following an earlier study, and this report shows the result: before and after, working hours, cost and payback. From June to November 2026, against the same months of 2025, it handles 414 orders an hour instead of 258, with 31% fewer staff hours. The €836,000 investment pays back in June 2029, and the report advises against buying more robots for now. The warehouse is an isometric 3D scene in which every robot moves with the data: working, waiting for a person or stuck in traffic. It runs inside Deneb, a Microsoft-certified visual; the models were built and pre-rendered with three.js. The KPI cards use HTML Content Secure, also certified, one visual per card, and the charts are native. All the data comes from a seeded simulation that plays out 1,350 shifts. The hourly labour cost is the Spanish average published by INE; every other price is an assumption, and you can change the ones that drive the savings. The report is stored as code (PBIP / PBIR / TMDL) and is generated entirely by a Python script. There is also a web version, in Spanish. AI agents get instructions in `AGENTS.md`.

![Tres pantallas en el móvil: resumen, robots y rentabilidad](docs/captura-movil.webp)

---

## Qué ha pasado

De junio a noviembre de 2026, ya con los 20 robots, frente a los mismos meses de 2025:

| | 2025 | 2026 | Cambio |
|---|---:|---:|---:|
| Pedidos por hora | 258 | 414 | +60 % |
| Pedidos por persona y hora | 39,5 | 62,1 | +57 % |
| Horas de persona | 18.672 | 12.960 | −31 % |
| Turnos de noche | 128 | 10 | −118 |
| Kilómetros por persona y turno | 13,9 | 9,5 | −32 % |
| Pedidos servidos el mismo día | 89,8 % | 97,7 % | +7,9 puntos |
| Coste por pedido, con la inversión repartida | 0,67 € | 0,61 € | −9 % |

- **La hora de un robot:** 33,5 minutos trabajando, 14 esperando a una persona y 12,5 en un atasco.
- **El dinero:** se han invertido 836.000 €, 30.000 más de lo presupuestado. El ahorro neto es de 23.129 € al mes y la inversión se recupera en junio de 2029; el estudio decía marzo. A cinco años deja 469.789 €.

## Qué decidir ahora

- **No comprar más robots por ahora.** La nave aguanta el crecimiento previsto hasta octubre de 2027. Cuando haga falta sacar más pedidos, hay formas más baratas:

| Opción | Pedidos de más al día | Coste de cada uno | La nave aguanta hasta |
|---|---:|---:|---|
| Abrir una noche a la semana | 662 | 0,40 € | junio de 2029 |
| Una persona más por turno | 746 | 0,57 € | julio de 2029 |
| Cinco robots más | 270 | 0,99 € | julio de 2028 |
| Diez robots más | 342 | 1,57 € | julio de 2028 |

- **Llevar el R-07 al servicio técnico.** Desde septiembre está averiado en el 24 % de sus turnos; los demás, en el 2 %.
- **Dejar la noche solo para los picos.** Cada turno de noche cuesta 1.268 €.

![Página Rentabilidad: inversión frente a presupuesto, dinero acumulado hasta 2031, resultado a uno, tres y cinco años y cuatro formas de sacar más pedidos](docs/captura-rentabilidad.webp)

## Las cuatro páginas

- **Resumen.** Las cinco cifras principales, la nave en movimiento, lo que decía el estudio frente a lo que ha pasado y qué decidir ahora.
- **Robots.** En qué se le va la hora a un robot, en qué pasillo y a qué hora se atascan, y cuál falla más.
- **Horas.** Las horas de persona por turno, lo que anda y lo que coge cada una, y los pedidos que salen el mismo día.
- **Rentabilidad.** En qué se ha ido la inversión, cuándo se recupera, cuánto deja a uno, tres y cinco años y cuánto costaría sacar más pedidos.

![Página Robots: en qué se le va la hora a un robot, el mapa de atascos sobre la nave, el robot que más falla y los atascos por pasillo y hora](docs/captura-robots.webp)

El botón «Menú» abre y cierra los filtros: mes y turno y, en Robots, también pasillo y robot. En Rentabilidad, el menú cambia los supuestos: el precio de la hora, el mantenimiento, los años de vida de los robots y cuánto crecen los pedidos.

## De dónde sale cada cifra

La actividad de la nave sale de una simulación hecha para este proyecto. En el caso, los datos los toman ocho cámaras 3D con IA que guardan posiciones, sin caras ni nombres; esas cámaras también son ficticias.

| Dato | Valor | De dónde sale |
|---|---:|---|
| Hora de una persona | 26,42 € | [INE, Encuesta Trimestral de Coste Laboral, tercer trimestre de 2026](https://www.ine.es/dyngs/Prensa/ETCL3T26.htm). Es la media de toda la economía, no la de los almacenes. Se puede cambiar. |
| Precio de un robot | 30.000 € | Supuesto. Street y otros usan 30.000 dólares en su análisis; CHG-MERIDIAN, una financiera, habla de 40.000 a 80.000 para robots de plataforma. |
| Mantenimiento | 20 % del precio al año | Supuesto, el mismo de Street y otros. Se puede cambiar. |
| Vida de los robots | 5 años | Supuesto. Se puede cambiar. |
| Crecimiento de los pedidos | 7 % al año | Supuesto. Se puede cambiar. |
| Programa, cargadores, suelo, cámaras y formación | 236.000 € | Supuesto. |
| Cámaras y electricidad | 650 € al mes | Supuesto. |

**Qué cuenta como ahorro:** las horas que esos pedidos habrían necesitado al ritmo de 2025, menos las trabajadas, al precio de la hora. Es dinero de verdad solo si esas horas dejan de pagarse o se usan en otra cosa. No incluye el plus de noche ni el valor de servir antes.

**Qué simplifica la simulación:** los robots avanzan de metro en metro, no se simula la carga de las baterías y un robot averiado falta el turno entero.

## Cómo está hecho

| Capa | Herramienta | Qué hace |
|---|---|---|
| Simulación | JavaScript sin librerías | Mueve a cada persona y a cada robot en pasos de 0,2 segundos, con semillas fijas: el mismo ajuste da siempre el mismo resultado. Se simula entero cada turno del calendario, 1.350 entre enero de 2025 y noviembre de 2026. |
| Nave en 3D | three.js y Deneb | Los modelos son propios. three.js los dibuja una vez, en isométrica, y se guardan como imágenes. En Power BI, Deneb las coloca y las mueve con los datos: cinco minutos de la tarde del 11 de noviembre, cinco veces más rápido. |
| Modelo | DAX | 25 tablas y 151 medidas sobre 11 archivos CSV (339 KB). |
| Informe | Visuales nativos, Deneb y HTML Content Secure | 4 páginas, 23 marcadores para el menú y diseño de móvil. Cada tarjeta es un visual suelto, con su medida. Deneb y HTML Content Secure están certificados por Microsoft. |
| Informe como código | PBIP / PBIR / TMDL | Lo escribe entero un script de Python: tablas, medidas, páginas y tema. |
| Web | JavaScript y Vega | Un solo archivo de 1,9 MB, sin nada que descargar aparte. La nave es la misma que la del informe. |
| Pruebas | Python y Node | La web da lo mismo que un cálculo aparte en 2.474 comprobaciones. Las medidas DAX dan lo mismo que la web en 4.406, con diez combinaciones de filtros, también en el informe abierto en Power BI Desktop. |

## Abrirlo en Power BI

Necesitas Power BI Desktop para Windows (diciembre de 2026 o posterior) y conexión a internet al abrir el informe.

1. **Descarga o clona el repositorio y abre `Prj5_Robots.pbip`.** Se abre con los datos cargados.
2. **Los botones** del menú y de las páginas se pulsan con **Ctrl + clic** en Power BI Desktop. Publicado en el servicio, con un clic normal.
3. **Para actualizar los datos**, indica antes dónde has dejado los CSV: «Transformar datos» → «Editar parámetros» → `CarpetaDatos`. Es la ruta de la carpeta `Prj5_Robots\datos\`, con la barra final.
4. **Los visuales.** Power BI descarga Deneb y HTML Content Secure de AppSource al abrir el informe. Si no se dibujan, revisa la conexión; en el trabajo, puede que tu organización bloquee los visuales de AppSource.

## Cambiar el caso y reconstruir

El calendario, las personas, los robots y las averías están en [`motor/implantacion.mjs`](Prj5_Robots/motor/implantacion.mjs); los precios, en [`web/cuentas_caso.js`](Prj5_Robots/web/cuentas_caso.js) y [`powerbi/exporta_datos.py`](Prj5_Robots/powerbi/exporta_datos.py). Con Node 22 o posterior y Python 3.11 o posterior (la nave necesita `pillow`):

```
cd Prj5_Robots
node motor/implantacion.mjs        # el calendario entero (pone el procesador al máximo)
node motor/opciones.mjs            # más personas o más robots
node motor/repeticion.mjs          # los cinco minutos que se ven en la nave
node web/empaqueta.mjs             # junta los datos para la web
python powerbi/exporta_datos.py    # los CSV que lee Power BI
python powerbi/construir_pbip.py   # el informe entero (con Power BI Desktop cerrado)
node web/junta.mjs ../docs/index.html   # la web en un solo archivo
```

Si se lo pides a un agente de IA, [`AGENTS.md`](AGENTS.md) le dice qué tocar y cómo comprobarlo.

## Estructura

```
Prj5_Robots.pbip              el informe (ábrelo con Power BI Desktop)
Prj5_Robots.Report/           las 4 páginas en PBIR, los marcadores y el tema (generado)
Prj5_Robots.SemanticModel/    el modelo en TMDL: 25 tablas y 151 medidas (generado)
Prj5_Robots/
  motor/                      la simulación: calendario, opciones y repetición
  escena/                     los modelos 3D y las imágenes que salen de ellos
  datos/                      los CSV que lee el modelo (generados)
  powerbi/                    el generador del informe: tablas, medidas, páginas y nave
  web/                        la versión web, por piezas
  pruebas/                    comprobaciones de la web, del informe y de las cifras
docs/                         la web ya montada (la publica GitHub Pages) y estas imágenes
AGENTS.md                     guía para agentes de IA (CLAUDE.md la importa)
```

## Referencias

- Street, C.; Jujjavarapu, S. S.; Nai-An Chen, M.; Paul, S. y Hawes, N. (2024). [Analysing the effects of congestion on hybrid order picking systems using a discrete-event simulator](https://ora.ox.ac.uk/objects/uuid:a8f635cf-32b1-4b4a-9601-b5048afa45ee). 18th International Conference on Intelligent Autonomous Systems (IAS18).
- CHG-MERIDIAN (2026). [AGV and AMR Adoption Costs and Financing](https://www.chg-meridian.com/us-en/insights/blog/agv-amr-adoption-financing/).
- INE (2026). [Encuesta Trimestral de Coste Laboral, tercer trimestre de 2026](https://www.ine.es/dyngs/Prensa/ETCL3T26.htm).

## Créditos

- [Deneb](https://github.com/deneb-viz/deneb) y [HTML Content](https://github.com/dm-p/powerbi-visuals-html-content), de Daniel Marsh-Patrick (licencia MIT).
- [three.js](https://threejs.org/) (licencia MIT), para dibujar los modelos.
- [Vega](https://vega.github.io/vega/) (licencia BSD de tres cláusulas), que mueve la nave en la web.

## Licencia

Código, informe y textos: [MIT](LICENSE). three.js y Vega conservan sus licencias, que van junto a sus archivos. Deneb y HTML Content Secure no van en el repositorio: Power BI los descarga de AppSource.

Autor: Santiago Moya.
