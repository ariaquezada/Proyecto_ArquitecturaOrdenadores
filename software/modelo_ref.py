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
ORDEN = ["planeador", "parpadeador", "bloque"]  # indice 0, 1, 2 (no cambian)

# ---- Modo espectaculo (lo usan vida.asm y gen_patrones.py) ----
# Cada figura se muestra POSE_N-1 cuadros quieta (la "pose") y despues se sueltan
# las reglas. Cuando la figura queda quieta, o llega a CAP_GEN generaciones, se
# muestra DWELL-1 cuadros mas y se pasa sola a la siguiente. AUTO = 0 lo apaga
# (solo cambia con el boton de reinicio).
POSE_N = 15
DWELL = 20
CAP_GEN = 40
AUTO = 1

# ---- Figuras con sentido (indice 3 en adelante) ----
# Se dibujan en texto ('#' viva, '.' muerta). Para agregar una: ponerla aqui,
# correr gen_patrones.py y luego ensamblador.py.
DIBUJOS = {
    "corazon": [
        ".##..##.",
        "#..##..#",
        "#......#",
        "#......#",
        ".#....#.",
        "..#..#..",
        "...##...",
        "........",
    ],
    "bellota": [         # 7 celdas que explotan en una nube (la "acorn")
        "........",
        ".#......",
        "...#....",
        "##..###.",
        "........",
        "........",
        "........",
        "........",
    ],
    "diamante": [        # termina en un oscilador que late
        "...##...",
        "..#..#..",
        ".#....#.",
        "#......#",
        "#......#",
        ".#....#.",
        "..#..#..",
        "...##...",
    ],
    "cruz": [
        "...##...",
        "...##...",
        "...##...",
        "########",
        "########",
        "...##...",
        "...##...",
        "...##...",
    ],
    "carita": [          # se desvanece
        "..####..",
        ".#....#.",
        "#.#..#.#",
        "#......#",
        "#.#..#.#",
        "#..##..#",
        ".#....#.",
        "..####..",
    ],
    "estrella": [
        "...##...",
        "...##...",
        "########",
        "..####..",
        "...##...",
        "..#..#..",
        ".#....#.",
        "........",
    ],
    "choque": [          # dos planeadores de frente
        "........",
        ".#......",
        "..#.....",
        "###.....",
        ".......#",
        ".....#.#",
        "......##",
        "........",
    ],
}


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


def _registrar_dibujos():
    for nombre, filas in DIBUJOS.items():
        PATRONES[nombre] = convertir_patron(filas)
        ORDEN.append(nombre)


_registrar_dibujos()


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


def espectaculo(n_frames):
    """Cuadros que debe mostrar la matriz en modo espectaculo, sin tocar botones.
    Refleja exactamente la logica de vida.asm (pose, calculo, fin, espera, avance)."""
    frames = []
    idx = 0
    while True:
        g = list(PATRONES[ORDEN[idx]])
        cont = 0
        frames.append(tuple(g))            # OUT 1 despues de INIT_PATRON
        hold, fin = POSE_N, False
        while True:
            if len(frames) >= n_frames:
                return frames[:n_frames]
            if hold:
                hold -= 1
                if hold:
                    frames.append(tuple(g))
                    continue
                if fin:
                    break                   # avanzar al siguiente patron
            sig = siguiente_generacion(g)
            if AUTO and sig == g:
                fin, hold = True, DWELL
            g = sig
            cont += 1
            if AUTO and cont == CAP_GEN:
                fin, hold = True, DWELL
            frames.append(tuple(g))
        idx = (idx + 1) % len(ORDEN)


if __name__ == "__main__":
    import sys
    nombre = sys.argv[1] if len(sys.argv) > 1 else "planeador"
    cuantas = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    for g, p in enumerate(generaciones(PATRONES[nombre], cuantas)):
        print(f"--- generacion {g}  RAM[0..3] = "
              + " ".join(f"0x{w:04X}" for w in p) + f"  poblacion={poblacion(p)}")
        imprimir(p)