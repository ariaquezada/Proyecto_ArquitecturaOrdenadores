#!/usr/bin/env python3
"""Modelo de referencia del Juego de la Vida 8x8 (P3).

Mismo empaquetado que el contrato: celda (x, y) -> i = y*8 + x,
palabra = i // 16, bit = i % 16. Cada palabra guarda dos filas
(fila par en el byte bajo, fila impar en el byte alto).
Bordes: fuera de la cuadricula = muerta (sin envoltura).
"""

ANCHO = ALTO = 8

PATRONES = {
    "planeador":   [0x0402, 0x0007, 0x0000, 0x0000],
    "parpadeador": [0x0000, 0x1C00, 0x0000, 0x0000],
    "bloque":      [0x0000, 0x1800, 0x0018, 0x0000],
}
ORDEN = ["planeador", "parpadeador", "bloque"]  # indice 0, 1, 2


def celda_viva(palabras, x, y):
    if not (0 <= x < ANCHO and 0 <= y < ALTO):
        return 0
    i = y * 8 + x
    return (palabras[i // 16] >> (i % 16)) & 1


def desde_celdas(celdas):
    """Lista de (x, y) vivas -> 4 palabras."""
    p = [0, 0, 0, 0]
    for x, y in celdas:
        i = y * 8 + x
        p[i // 16] |= 1 << (i % 16)
    return p


def convertir_patron(filas):
    """8 cadenas de 8 caracteres ('#' viva, '.' muerta) -> 4 palabras."""
    return desde_celdas([(x, y) for y, f in enumerate(filas)
                         for x, c in enumerate(f) if c == "#"])


def vecinos(palabras, x, y):
    return sum(celda_viva(palabras, x + dx, y + dy)
               for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dx, dy) != (0, 0))


def siguiente_generacion(palabras):
    vivas = []
    for y in range(ALTO):
        for x in range(ANCHO):
            n = vecinos(palabras, x, y)
            if celda_viva(palabras, x, y):
                if n in (2, 3):
                    vivas.append((x, y))
            elif n == 3:
                vivas.append((x, y))
    return desde_celdas(vivas)


def poblacion(palabras):
    return sum(bin(p).count("1") for p in palabras)


def a_texto(palabras):
    return "\n".join("".join("#" if celda_viva(palabras, x, y) else "."
                             for x in range(ANCHO)) for y in range(ALTO))


def imprimir(palabras):
    print(a_texto(palabras))


def generaciones(palabras, n):
    """Devuelve [gen0, gen1, ..., genN]."""
    res = [list(palabras)]
    for _ in range(n):
        res.append(siguiente_generacion(res[-1]))
    return res


if __name__ == "__main__":
    import sys
    nombre = sys.argv[1] if len(sys.argv) > 1 else "planeador"
    cuantas = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    for g, p in enumerate(generaciones(PATRONES[nombre], cuantas)):
        print(f"--- generacion {g}  RAM[0..3] = "
              + " ".join(f"0x{w:04X}" for w in p) + f"  poblacion={poblacion(p)}")
        imprimir(p)
