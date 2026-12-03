#pragma once
// FIRMAS FIJAS - dueño P4 (implementa en display.cpp)
#include <stdint.h>
void display_init();
// celdas: buffer empaquetado (1 bit por celda; i = y*ancho + x; palabra i/16, bit i%16)
void display_mostrar(const uint16_t* celdas, uint8_t ancho, uint8_t alto);
