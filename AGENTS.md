# Guía para agentes de IA

Este repositorio es un informe de Power BI (`Prj5_Robots.pbip`) y su versión web (`docs/`). Los dos cuentan el resultado de haber puesto 20 robots en una nave ficticia, con los mismos datos y la misma escena en 3D. Esta guía dice qué tocar para cada cambio, en qué orden y cómo comprobarlo. Para personas, el punto de entrada es el [README](README.md).

## Regla de oro

**No edites a mano lo que se genera.** Cambia la fuente y vuelve a generar:

| Archivo generado | Lo genera | A partir de |
|---|---|---|
| `Prj5_Robots.Report/` y `Prj5_Robots.SemanticModel/` (salvo `.pbi/`) | `python powerbi/construir_pbip.py` | `powerbi/*.py`, `powerbi/TemaRobots.json` y las imágenes de `escena/` |
| `datos/*.csv` | `python powerbi/exporta_datos.py` | `web/datos/panel.json` |
| `web/datos/panel.json` | `node web/empaqueta.mjs` | `motor/datos/*.json` |
| `web/datos/escena.json` | `python powerbi/escena_vega.py` | `powerbi/escena_vega.py` y `escena/imagenes/` |
| `motor/datos/implantacion.json`, `opciones.json`, `suelo.json` y `repeticion.json` | `implantacion.mjs`, `opciones.mjs` y `repeticion.mjs` | `motor/motor.js` y `motor/nave_caso.js` |
| `escena/imagenes/*.png` | `escena/lanza.sh <trabajo> …` (los trabajos son las funciones de `capas.js`) | `escena/*.js` |
| `docs/index.html` | `node web/junta.mjs ../docs/index.html` | `web/` |
| `docs/*.webp` y `docs/og.jpg` | `node web/imagenes.mjs` (usa Microsoft Edge sin ventana) | `web/` |

Los comandos se lanzan desde `Prj5_Robots/`. **Power BI Desktop, cerrado** al construir el informe: si después guarda, pisa lo escrito. `construir_pbip.py` se niega a escribir si lo ve abierto.

## Qué tocar para cada cambio

- **El caso** (fechas, tandas de robots, personas, demanda, averías): `CASO` en `motor/implantacion.mjs`. Después, por este orden: `implantacion.mjs`, `opciones.mjs`, `repeticion.mjs`, `empaqueta.mjs`, `exporta_datos.py`, `construir_pbip.py` y `junta.mjs`. La demanda está también en `web/cuentas_caso.js` y en `exporta_datos.py`.
- **Los precios:** `SUPUESTOS` e `INVERSION` en `web/cuentas_caso.js`, y lo mismo en `INVERSION` de `powerbi/exporta_datos.py` y en las medidas de `powerbi/medidas.py`. La web y el informe tienen que dar lo mismo.
- **Una medida o una tarjeta:** `powerbi/medidas.py`. Cada tarjeta es su propio visual con su medida; no juntes varias en uno.
- **Qué hay en cada página, el menú y el móvil:** `powerbi/paginas.py`. Cómo se escribe cada tipo de visual: `powerbi/piezas.py`.
- **La nave:** `powerbi/escena_vega.py`. La web y el informe salen de ella; el informe añade cuatro esquinas redondeadas.
- **La web:** `web/panel.js`, `graficas.js`, `panel.css` y `panel.html`.
- **Textos:** español de España, sin tono de anuncio. Es un panel para decidir, no un folleto. Todo lo inventado se dice.

## Trampas conocidas

- La nave pesa 877 KB dentro del visual, casi todo imágenes. Si crece, mide antes si Deneb la sigue moviendo.
- HTML Content Secure limpia el HTML: nada de scripts ni `url()` externas. Los literales de DAX van partidos en trozos de 500 caracteres como mucho.
- En el segmentador de botones, `layout.orientation` es 0 = cuadrícula, 1 = una columna y 2 = una fila.
- Al guardar, Desktop reordena algunos archivos, sube versiones de esquema y añade `cultures/`. No son cambios de nadie.
- `CarpetaDatos` lleva una ruta absoluta. Solo hace falta para actualizar los datos.

## Cómo comprobarlo

```
node motor/prueba.mjs                              # mismo ajuste = mismo resultado, y ningún robot pisa a otro
node pruebas/clics.mjs                             # la web, con ratón y teclado
node web/lee.mjs leido.json
python pruebas/comprueba_panel.py leido.json       # la web, contra un cálculo aparte
python pruebas/revisa_informe.py <esquemas>        # los archivos del informe; los esquemas de Microsoft no van en el repositorio
```

Con el motor de cálculo de Power BI, sin abrir el informe:

```
pruebas/arranca_motor.ps1 -Puerto 52901 -Carpeta <temporal>
python pruebas/comprueba_medidas.py <temporal>     # el DAX, contra la web (web_leida.json)
python pruebas/previa.py <temporal>                # vista previa de cada página, en ordenador y en móvil
```

Si cambian las cifras a propósito, vuelve a guardar `pruebas/web_leida.json` con `lee.mjs` antes de comparar el DAX. Todas tienen que terminar con 0 diferencias. Pide permiso antes de abrir Power BI Desktop.
