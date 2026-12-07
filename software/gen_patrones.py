#!/usr/bin/env python3
"""Genera en vida.asm la carga de los patrones iniciales (INIT_PATRON) a partir
de modelo_ref.ORDEN / modelo_ref.PATRONES, para que el programa y el modelo
nunca se desincronicen.

Uso:  python gen_patrones.py            (reescribe vida.asm)
Despues: python ensamblador.py vida.asm  y  python simulador_cpu.py
"""
import re
import modelo_ref as ref

ARCHIVO = "vida.asm"
INI = "; ---BEGIN_PATRONES (generado por gen_patrones.py, no editar a mano)---"
FIN = "; ---END_PATRONES---"


def push_valor(w):
    """Instrucciones que dejan la palabra w (0..65535) en la pila."""
    mejor = None
    for s in range(0, 16):
        if w & ((1 << s) - 1):
            break
        if (w >> s) <= 2047:
            mejor = s
            break
    if mejor is not None:
        lineas = [f"    PUSH {w >> mejor}"] + ["    SHL"] * mejor
        return lineas
    hi, lo = w >> 8, w & 0xFF           # PUSH solo admite 0..2047
    return [f"    PUSH {hi}"] + ["    SHL"] * 8 + [f"    PUSH {lo}", "    OR"]


def bloque():
    n = len(ref.ORDEN)
    L = [INI]
    L.append("    PUSH IPN")
    L.append("    STORE")
    for d in range(4):                  # limpiar la generacion actual
        L += ["    PUSH 0", f"    PUSH {d}", "    STORE"]
    for k in range(n - 1):              # despacho: patron k -> IP_k
        L += ["    PUSH IPN", "    LOAD"]
        if k:
            L += [f"    PUSH {k}", "    SUB"]
        L.append(f"    JZ IP_{k}")
    L.append(f"    JMP IP_{n - 1}")
    for k, nombre in enumerate(ref.ORDEN):
        L.append(f"IP_{k}:                  ; {nombre}")
        for d, w in enumerate(ref.PATRONES[nombre]):
            if w:
                L += push_valor(w) + [f"    PUSH {d}", "    STORE"]
        L.append("    JMP IP_FIN")
    L.append(FIN)
    return L, n


def main():
    texto = open(ARCHIVO, newline="").read().replace("\r\n", "\n")
    lineas, n = bloque()
    nuevo = "\n".join(lineas)
    if INI in texto:
        texto = re.sub(re.escape(INI) + r".*?" + re.escape(FIN), lambda m: nuevo,
                       texto, flags=re.S)
    else:  # primera vez: reemplaza desde despues de "INIT_PATRON:" hasta "IP_FIN:"
        texto = re.sub(r"(INIT_PATRON:\n).*?(IP_FIN:)",
                       lambda m: m.group(1) + nuevo + "\n" + m.group(2), texto, flags=re.S)
    # constantes del modo espectaculo (salen de modelo_ref.py)
    for nombre in ("POSE_N", "DWELL", "CAP_GEN", "AUTO"):
        texto = re.sub(r"\.equ %s\s+\d+" % nombre,
                       ".equ %s %d" % (nombre, getattr(ref, nombre)), texto)
    # cantidad de patrones (usada por el boton de reinicio)
    if ".equ N_PATRONES" in texto:
        texto = re.sub(r"\.equ N_PATRONES\s+\d+", f".equ N_PATRONES {n}", texto)
    else:
        texto = texto.replace(".equ RET_MIN",
                              f".equ N_PATRONES {n}     ; cantidad de patrones (lo escribe gen_patrones.py)\n.equ RET_MIN", 1)
    open(ARCHIVO, "w", newline="").write(texto.replace("\n", "\r\n"))
    print(f"OK: {n} patrones generados en {ARCHIVO}")


if __name__ == "__main__":
    main()
    