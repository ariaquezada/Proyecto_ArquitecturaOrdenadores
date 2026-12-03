"""Dueño: P3. Convierte vida.asm en palabras de 16 bits y genera src/rom_programa.h.
Salida: const uint16_t PROGRAMA[] PROGMEM = {...}; const uint16_t PROGRAMA_N = n;
Recomendado: comentarios con ;, etiquetas con nombre:, números decimales o 0x.., y .equ NOMBRE valor.
Errores a avisar: opcode desconocido, etiqueta no definida, operando > 2047, programa > 2048 palabras.
Formato de instrucción: (opcode << 11) | operando (11 bits). Ver docs/contrato.md.
"""

OPCODES = {
    "NOP": 0x00, "PUSH": 0x01, "DROP": 0x02, "DUP": 0x03, "SWAP": 0x04,
    "OVER": 0x05, "ADD": 0x06, "SUB": 0x07, "AND": 0x08, "OR": 0x09,
    "XOR": 0x0A, "SHL": 0x0B, "SHR": 0x0C, "LOAD": 0x0D, "STORE": 0x0E,
    "JMP": 0x0F, "JZ": 0x10, "JNZ": 0x11, "CALL": 0x12, "RET": 0x13,
    "IN": 0x14, "OUT": 0x15, "HALT": 0x16,
}


def ensamblar(ruta_asm):
    # TODO P3: leer el .asm, resolver etiquetas, devolver lista de enteros de 16 bits
    raise NotImplementedError


def escribir_rom_h(palabras, ruta_salida="../src/rom_programa.h"):
    # TODO P3: escribir PROGRAMA[] y PROGRAMA_N
    raise NotImplementedError


if __name__ == "__main__":
    pass  # TODO P3
