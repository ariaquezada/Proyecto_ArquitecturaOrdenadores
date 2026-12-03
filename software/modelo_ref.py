"""Dueño: P3. Juego de la Vida en Python con las MISMAS reglas y el MISMO empaquetado
que el contrato (bordes muertos, celda (x,y) -> i = y*ANCHO + x, palabra i//16, bit i%16).
Sirve para comparar generaciones con lo que calcula la CPU.
"""
ANCHO = 8    # Plan B (Nano + matriz 8x8). Plan A: 32
ALTO = 8


def siguiente_generacion(celdas):
    # TODO P3
    raise NotImplementedError


if __name__ == "__main__":
    pass  # TODO P3
