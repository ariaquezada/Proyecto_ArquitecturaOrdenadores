#!/usr/bin/env python3
"""Ensamblador del computador de 16 bits (P3).

Uso:  python ensamblador.py vida.asm [salida.h]
Por defecto escribe ../src/rom_programa.h (si existe la carpeta ../src)
o rom_programa.h en la carpeta actual.

Formato de instruccion: palabra = (opcode << 11) | operando
Sintaxis:
    ; comentario
    .equ NOMBRE valor        (valor: decimal, 0x.., o NOMBRE+N / NOMBRE-N)
    etiqueta:                (puede ir sola o antes de una instruccion)
    PUSH 5 / PUSH NOMBRE / JMP etiqueta / OUT 2 ...
"""
import os
import re
import sys

# nombre -> (opcode, lleva_operando)
OPCODES = {
    "NOP": (0x00, False), "PUSH": (0x01, True), "DROP": (0x02, False),
    "DUP": (0x03, False), "SWAP": (0x04, False), "OVER": (0x05, False),
    "ADD": (0x06, False), "SUB": (0x07, False), "AND": (0x08, False),
    "OR": (0x09, False), "XOR": (0x0A, False), "SHL": (0x0B, False),
    "SHR": (0x0C, False), "LOAD": (0x0D, False), "STORE": (0x0E, False),
    "JMP": (0x0F, True), "JZ": (0x10, True), "JNZ": (0x11, True),
    "CALL": (0x12, True), "RET": (0x13, False), "IN": (0x14, True),
    "OUT": (0x15, True), "HALT": (0x16, False),
}
MAX_OPERANDO = 2047
MAX_PALABRAS = 2048


class ErrorAsm(Exception):
    pass


def numero(txt):
    try:
        return int(txt, 0)
    except ValueError:
        return None


def evaluar(txt, simbolos, lin):
    """Evalua NUMERO, SIMBOLO, SIMBOLO+N o SIMBOLO-N."""
    txt = txt.strip()
    m = re.fullmatch(r"([A-Za-z_]\w*)\s*([+-])\s*(\w+)", txt)
    if m:
        base = evaluar(m.group(1), simbolos, lin)
        desp = evaluar(m.group(3), simbolos, lin)
        return base + desp if m.group(2) == "+" else base - desp
    n = numero(txt)
    if n is not None:
        return n
    if txt in simbolos:
        return simbolos[txt]
    raise ErrorAsm(f"linea {lin}: etiqueta o nombre no definido '{txt}'")


def ensamblar(texto):
    """Devuelve la lista de palabras de 16 bits."""
    simbolos = {}
    instrucciones = []  # (linea, mnemonico, operando_txt)
    # --- primera pasada: etiquetas y .equ
    for lin, crudo in enumerate(texto.splitlines(), 1):
        s = crudo.split(";")[0].strip()
        while True:
            m = re.match(r"([A-Za-z_]\w*)\s*:\s*(.*)", s)
            if not m:
                break
            et = m.group(1)
            if et in simbolos:
                raise ErrorAsm(f"linea {lin}: etiqueta repetida '{et}'")
            simbolos[et] = len(instrucciones)
            s = m.group(2).strip()
        if not s:
            continue
        partes = s.split(None, 1)
        mn = partes[0].upper() if not partes[0].startswith(".") else partes[0].lower()
        resto = partes[1].strip() if len(partes) > 1 else ""
        if mn == ".equ":
            p = resto.split(None, 1)
            if len(p) != 2:
                raise ErrorAsm(f"linea {lin}: .equ necesita NOMBRE y valor")
            if p[0] in simbolos:
                raise ErrorAsm(f"linea {lin}: nombre repetido '{p[0]}'")
            simbolos[p[0]] = evaluar(p[1], simbolos, lin)
            continue
        if mn not in OPCODES:
            raise ErrorAsm(f"linea {lin}: opcode desconocido '{partes[0]}'")
        instrucciones.append((lin, mn, resto))
    if len(instrucciones) > MAX_PALABRAS:
        raise ErrorAsm(f"programa de {len(instrucciones)} palabras: "
                       f"maximo {MAX_PALABRAS}")
    # --- segunda pasada: generar palabras
    palabras = []
    for lin, mn, resto in instrucciones:
        op, lleva = OPCODES[mn]
        if lleva:
            if not resto:
                raise ErrorAsm(f"linea {lin}: {mn} necesita operando")
            n = evaluar(resto, simbolos, lin)
        else:
            if resto:
                raise ErrorAsm(f"linea {lin}: {mn} no lleva operando")
            n = 0
        if not 0 <= n <= MAX_OPERANDO:
            raise ErrorAsm(f"linea {lin}: operando {n} fuera de 0..{MAX_OPERANDO}")
        palabras.append((op << 11) | n)
    return palabras


def formato_h(palabras):
    cuerpo = ", ".join(f"0x{p:04X}" for p in palabras)
    return ("#pragma once\n#include <Arduino.h>\n"
            f"const uint16_t PROGRAMA[] PROGMEM = {{ {cuerpo} }};\n"
            f"const uint16_t PROGRAMA_N = {len(palabras)};\n")


def main():
    if len(sys.argv) < 2:
        print("uso: python ensamblador.py vida.asm [salida.h]")
        return 1
    entrada = sys.argv[1]
    if len(sys.argv) > 2:
        salida = sys.argv[2]
    else:
        aqui = os.path.dirname(os.path.abspath(entrada))
        src = os.path.join(aqui, "..", "src")
        salida = os.path.join(src if os.path.isdir(src) else ".", "rom_programa.h")
    try:
        with open(entrada, encoding="utf-8") as f:
            palabras = ensamblar(f.read())
    except ErrorAsm as e:
        print("ERROR:", e)
        return 1
    with open(salida, "w", encoding="utf-8") as f:
        f.write(formato_h(palabras))
    print(f"OK: {len(palabras)} palabras de {MAX_PALABRAS} -> {salida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
