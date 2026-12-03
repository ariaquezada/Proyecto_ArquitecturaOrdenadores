#pragma once
// FIJO - dueño P5. No modificar sin avisar a todo el grupo.
// Formato: bits 15..11 = opcode, bits 10..0 = operando.
#include <stdint.h>

enum Opcode : uint8_t {
  OP_NOP   = 0x00, OP_PUSH  = 0x01, OP_DROP  = 0x02, OP_DUP   = 0x03,
  OP_SWAP  = 0x04, OP_OVER  = 0x05, OP_ADD   = 0x06, OP_SUB   = 0x07,
  OP_AND   = 0x08, OP_OR    = 0x09, OP_XOR   = 0x0A, OP_SHL   = 0x0B,
  OP_SHR   = 0x0C, OP_LOAD  = 0x0D, OP_STORE = 0x0E, OP_JMP   = 0x0F,
  OP_JZ    = 0x10, OP_JNZ   = 0x11, OP_CALL  = 0x12, OP_RET   = 0x13,
  OP_IN    = 0x14, OP_OUT   = 0x15, OP_HALT  = 0x16
};

#define INSTR_OPCODE(i)   ((uint8_t)(((i) >> 11) & 0x1F))
#define INSTR_OPERANDO(i) ((uint16_t)((i) & 0x07FF))
#define INSTR(op, n)      ((uint16_t)((((uint16_t)(op)) << 11) | ((n) & 0x07FF)))

#define PILA_DATOS_TAM   16
#define PILA_RETORNO_TAM 8
