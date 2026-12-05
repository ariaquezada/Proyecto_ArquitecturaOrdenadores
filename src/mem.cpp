// src/mem.cpp  -  P2: Memoria (ROM/RAM) y puertos
// ROM en flash (PROGMEM), RAM en SRAM, puertos 0 (botones), 1 (pantalla), 2 (retardo)

#include <Arduino.h>
#include <avr/pgmspace.h>
#include "config.h"
#include "isa.h"
#include "mem.h"
#include "display.h"   // display_mostrar()
#include "botones.h"   // botones_leer()

// ---------------------------------------------------------------- ROM
static const uint16_t* rom_ptr = nullptr;  // el programa NO se copia, vive en flash
static uint16_t rom_n = 0;

// ---------------------------------------------------------------- RAM
static uint16_t ram[RAM_TAM];              // 256 palabras = 512 bytes de SRAM

// ---------------------------------------------------------------- Puertos
static uint16_t retardo = 10;              // unidades de 10 ms (10 = 100 ms)

// Palabras que ocupa un buffer de pantalla (8x8 celdas / 16 bits = 4)
static const uint16_t BUFFER_PALABRAS = (ANCHO * ALTO + 15) / 16;

// Para no inundar el Serial con el mismo error
static uint8_t avisos_ram = 0;
static const uint8_t MAX_AVISOS = 3;

static void avisar_ram() {
  if (avisos_ram < MAX_AVISOS) {
    avisos_ram++;
    Serial.println(F("RAM fuera de rango"));
  }
}

// ---------------------------------------------------------------- ROM
void rom_cargar(const uint16_t* programa, uint16_t n) {
  rom_ptr = programa;
  rom_n = (n > ROM_TAM) ? ROM_TAM : n;
}

uint16_t rom_leer(uint16_t dir) {
  if (rom_ptr == nullptr || dir >= rom_n) return 0xB000;  // HALT si se sale del programa
  return pgm_read_word(&rom_ptr[dir]);
}

// ---------------------------------------------------------------- RAM
uint16_t ram_leer(uint16_t dir) {
  if (dir >= RAM_TAM) {
    avisar_ram();
    return 0;
  }
  return ram[dir];
}

void ram_escribir(uint16_t dir, uint16_t valor) {
  if (dir >= RAM_TAM) {
    avisar_ram();
    return;                      // no escribir fuera del arreglo
  }
  ram[dir] = valor;
}

// ---------------------------------------------------------------- Puertos
uint16_t puerto_leer(uint8_t p) {
  if (p == PUERTO_BOTONES) {
    return botones_leer();
  }
  return 0;                      // cualquier otro puerto devuelve 0
}

void puerto_escribir(uint8_t p, uint16_t v) {
  if (p == PUERTO_PANTALLA) {
    // v = direccion de RAM donde empieza el buffer (4 palabras)
    if ((uint32_t)v + BUFFER_PALABRAS > RAM_TAM) {
      avisar_ram();              // buffer fuera de la RAM, no llamar a la pantalla
      return;
    }
    display_mostrar(&ram[v], ANCHO, ALTO);
    delay((uint32_t)retardo * 10);   // la memoria espera el retardo configurado
  } else if (p == PUERTO_RETARDO) {
    retardo = v;
  }
  // otros puertos: se ignoran
}