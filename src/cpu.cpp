// Dueño: P1. Máquina de pila de 16 bits.
#include "cpu.h"
#include "isa.h"
#include "config.h"
#include "mem.h"
#include <Arduino.h>

static uint16_t pc = 0;
static uint16_t pila[PILA_DATOS_TAM];
static uint8_t  sp = 0;
static uint16_t pila_ret[PILA_RETORNO_TAM];
static uint8_t  rp = 0;
static bool     detenida = false;

static void detener_error(const __FlashStringHelper* msg) {
  detenida = true;
  Serial.println(msg);
}

static bool push(uint16_t v) {
  if (sp >= PILA_DATOS_TAM) {
    detener_error(F("CPU: stack overflow"));
    return false;
  }
  pila[sp++] = v;
  return true;
}

static bool pop(uint16_t* out) {
  if (sp == 0) {
    detener_error(F("CPU: stack underflow"));
    return false;
  }
  *out = pila[--sp];
  return true;
}

static bool push_ret(uint16_t dir) {
  if (rp >= PILA_RETORNO_TAM) {
    detener_error(F("CPU: ret overflow"));
    return false;
  }
  pila_ret[rp++] = dir;
  return true;
}

static bool pop_ret(uint16_t* dir) {
  if (rp == 0) {
    detener_error(F("CPU: ret underflow"));
    return false;
  }
  *dir = pila_ret[--rp];
  return true;
}

void cpu_reset() {
  pc = 0;
  sp = 0;
  rp = 0;
  detenida = false;
}

bool cpu_paso() {
  if (detenida) {
    return false;
  }

  uint16_t instr = rom_leer(pc);
  pc++;

  uint8_t  op = INSTR_OPCODE(instr);
  uint16_t n  = INSTR_OPERANDO(instr);

  uint16_t a = 0;
  uint16_t b = 0;

  switch (op) {
    case OP_NOP:
      break;

    case OP_PUSH:
      push(n);
      break;

    case OP_DROP:
      pop(&a);
      break;

    case OP_DUP:
      if (sp == 0) {
        detener_error(F("CPU: stack underflow"));
      } else {
        push(pila[sp - 1]);
      }
      break;

    case OP_SWAP:
      if (sp < 2) {
        detener_error(F("CPU: stack underflow"));
      } else {
        uint16_t tmp = pila[sp - 1];
        pila[sp - 1] = pila[sp - 2];
        pila[sp - 2] = tmp;
      }
      break;

    case OP_OVER:
      if (sp < 2) {
        detener_error(F("CPU: stack underflow"));
      } else {
        push(pila[sp - 2]);
      }
      break;

    case OP_ADD:
      if (pop(&b) && pop(&a)) {
        push((uint16_t)(a + b));
      }
      break;

    case OP_SUB:
      if (pop(&b) && pop(&a)) {
        push((uint16_t)(a - b));
      }
      break;

    case OP_AND:
      if (pop(&b) && pop(&a)) {
        push((uint16_t)(a & b));
      }
      break;

    case OP_OR:
      if (pop(&b) && pop(&a)) {
        push((uint16_t)(a | b));
      }
      break;

    case OP_XOR:
      if (pop(&b) && pop(&a)) {
        push((uint16_t)(a ^ b));
      }
      break;

    case OP_SHL:
      if (pop(&a)) {
        push((uint16_t)(a << 1));
      }
      break;

    case OP_SHR:
      if (pop(&a)) {
        push((uint16_t)(a >> 1));
      }
      break;

    case OP_LOAD:
      if (pop(&a)) {
        push(ram_leer(a));
      }
      break;

    case OP_STORE:
      if (pop(&a) && pop(&b)) {
        ram_escribir(a, b);
      }
      break;

    case OP_JMP:
      pc = n;
      break;

    case OP_JZ:
      if (pop(&a) && a == 0) {
        pc = n;
      }
      break;

    case OP_JNZ:
      if (pop(&a) && a != 0) {
        pc = n;
      }
      break;

    case OP_CALL:
      if (push_ret(pc)) {
        pc = n;
      }
      break;

    case OP_RET:
      if (pop_ret(&a)) {
        pc = a;
      }
      break;

    case OP_IN:
      push(puerto_leer((uint8_t)(n & 0xFF)));
      break;

    case OP_OUT:
      if (pop(&a)) {
        puerto_escribir((uint8_t)(n & 0xFF), a);
      }
      break;

    case OP_HALT:
      detenida = true;
      break;

    default:
      detener_error(F("CPU: opcode invalido"));
      break;
  }

  return !detenida;
}

uint16_t cpu_pc() {
  return pc;
}