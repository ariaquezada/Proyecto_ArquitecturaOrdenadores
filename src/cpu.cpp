// Dueño: P1. Reemplaza el relleno por la máquina de pila.
#include "cpu.h"
#include "isa.h"
#include "config.h"
#include "mem.h"

static uint16_t pc = 0;
static uint16_t pila[PILA_DATOS_TAM];
static uint8_t  sp = 0;
static uint16_t pila_ret[PILA_RETORNO_TAM];
static uint8_t  rp = 0;
static bool     detenida = false;

void cpu_reset() {
  pc = 0; sp = 0; rp = 0; detenida = false;
}

bool cpu_paso() {
  // TODO P1: leer rom_leer(pc), decodificar con INSTR_OPCODE/INSTR_OPERANDO,
  // ejecutar cada opcode de isa.h. Desbordamiento de pila => detenida = true.
  return !detenida;
}

uint16_t cpu_pc() { return pc; }
