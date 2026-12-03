#pragma once
// FIRMAS FIJAS - dueño P2 (implementa en mem.cpp)
#include <stdint.h>
void     rom_cargar(const uint16_t* programa, uint16_t n); // guarda el puntero (el programa está en PROGMEM), NO copia
uint16_t rom_leer(uint16_t dir);                           // lee con pgm_read_word
uint16_t ram_leer(uint16_t dir);
void     ram_escribir(uint16_t dir, uint16_t valor);
uint16_t puerto_leer(uint8_t p);                 // puerto 0 -> botones_leer()
void     puerto_escribir(uint8_t p, uint16_t v); // puerto 1 -> display_mostrar() y luego delay(retardo*10); puerto 2 -> retardo
