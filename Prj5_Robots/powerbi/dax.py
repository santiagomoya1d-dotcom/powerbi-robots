"""Piezas para escribir medidas DAX desde Python: textos, números con formato español y tarjetas HTML.

Las tarjetas las pinta HTML Content Secure (visual certificado). El texto fijo va en literales de DAX y lo que cambia, en
expresiones (clase D). Los números que se leen usan el formato de España, con la unidad pegada por un espacio que no se parte; los que van dentro de
un estilo, punto decimal.
"""
from __future__ import annotations

import json
from pathlib import Path

ICONOS = json.loads((Path(__file__).resolve().parent / "iconos.json").read_text(encoding="utf-8"))
MESES = "enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre"


class D(str):
    """Trozo de DAX dentro de una plantilla (lo demás es texto fijo)."""


def lit(s: str) -> str:
    trozos = [s[i:i + 500] for i in range(0, len(s), 500)] or [""]
    return " & ".join('"' + t.replace('"', '""') + '"' for t in trozos)


def html(*partes) -> str:
    """Une texto fijo (str) y expresiones (D) en una sola expresión DAX."""
    trozos, fijo = [], ""
    for p in partes:
        if isinstance(p, D):
            if fijo:
                trozos.append(lit(fijo))
                fijo = ""
            trozos.append(f"( {p} )")
        else:
            fijo += p
    if fijo:
        trozos.append(lit(fijo))
    return "\n& ".join(trozos) or '""'


def num(x: str, d: int = 0) -> D:
    """Número a la española; si no hay dato, una raya."""
    f = "#,0" + ("." + "0" * d if d else "")
    return D(f'IF ( ISBLANK ( {x} ), "–", SUBSTITUTE ( FORMAT ( {x}, "{f}", "es-ES" ), "-", "−" ) )')


def eur(x: str, d: int = 0) -> D:
    return D(f'{num(x, d)} & " €"')


def pct(x: str, d: int = 0) -> D:
    return D(f'IF ( ISBLANK ( {x} ), "–", SUBSTITUTE ( FORMAT ( 100 * {x}, "#,0{"." + "0" * d if d else ""}", "es-ES" ), "-", "−" ) & " %" )')


def ancho(x: str) -> D:
    """Tanto por ciento para un estilo de CSS, entre 0 y 100."""
    return D(f'FORMAT ( 100 * MAX ( 0, MIN ( 1, {x} ) ), "0.0", "en-US" ) & "%"')


def mes_corto(f: str) -> D:
    return D(f'MID ( "enefebmarabrmayjunjulagosepoctnovdic", 3 * MONTH ( {f} ) - 2, 3 ) & " " & YEAR ( {f} )')


def mes_largo(f: str) -> D:
    return D(f'PATHITEM ( "{MESES}", MONTH ( {f} ) ) & " de " & YEAR ( {f} )')


def ico(n: str) -> str:
    return ("<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='1.7' stroke-linecap='round' stroke-linejoin='round'>"
            + ICONOS[n].replace('"', "'") + "</svg>")
