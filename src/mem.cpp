// Dueño: P2. Reemplaza el relleno.
#include <Arduino.h>
#include "mem.h"
#include "config.h"
#include "display.h"
#include "botones.h"

static const uint16_t* rom_ptr = nullptr;   // apunta al programa en PROGMEM (flash)
static uint16_t        rom_n   = 0;
static uint16_t        ram[RAM_TAM];        // 512 bytes de SRAM
static uint16_t        retardo = 10;        // unidades de 10 ms (10 = 100 ms)

void rom_cargar(const uint16_t* programa, uint16_t n) {
  // TODO P2: rom_ptr = programa; rom_n = (n > ROM_TAM) ? ROM_TAM : n;
}
uint16_t rom_leer(uint16_t dir) {
  // TODO P2: si dir >= rom_n devolver HALT (0xB000); si no, pgm_read_word(&rom_ptr[dir])
  return 0;
}
uint16_t ram_leer(uint16_t dir)  { return 0; /* TODO P2: validar dir < RAM_TAM */ }
void ram_escribir(uint16_t dir, uint16_t valor) { /* TODO P2: validar dir < RAM_TAM */ }

uint16_t puerto_leer(uint8_t p) {
  // TODO P2: p == PUERTO_BOTONES -> botones_leer(); otros -> 0
  return 0;
}
void puerto_escribir(uint8_t p, uint16_t v) {
  // TODO P2: PUERTO_PANTALLA -> display_mostrar(&ram[v], ANCHO, ALTO); delay((uint32_t)retardo * 10);
  //          PUERTO_RETARDO  -> retardo = v
}
