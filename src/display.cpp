// Dueño: P4. Plan B = matriz LED 8x8 con MAX7219 (librería LedControl).
// Pines: PIN_MATRIZ_DIN / PIN_MATRIZ_CLK / PIN_MATRIZ_CS (config.h).
#include <Arduino.h>
#include <LedControl.h>
#include "display.h"
#include "config.h"

// ---------------------------------------------------------------------------
// ORIENTACIÓN: ajusta estas macros si la imagen sale espejada o girada.
//   INVERTIR_COLUMNAS: refleja cada fila (espejo horizontal, izquierda<->derecha)
//   INVERTIR_FILAS   : refleja el orden de las filas (espejo vertical, arriba<->abajo)
// Ambas a 1 = giro de 180 grados.
//
// Nota: LedControl::setRow() pone el bit 7 en la columna 0. Por eso, con
// INVERTIR_COLUMNAS = 1 el bit x del buffer cae en la columna x (lo "natural").
// Hay módulos cableados al revés: si sale espejado, pon 0.
// ---------------------------------------------------------------------------
#ifndef INVERTIR_COLUMNAS
#define INVERTIR_COLUMNAS 1
#endif
#ifndef INVERTIR_FILAS
#define INVERTIR_FILAS 0
#endif

// Único objeto global: 1 dispositivo MAX7219.
static LedControl lc(PIN_MATRIZ_DIN, PIN_MATRIZ_CLK, PIN_MATRIZ_CS, 1);

// Invierte el orden de los 8 bits de un byte (b7<->b0, b6<->b1, ...), sin bucles.
static inline uint8_t invertir_bits(uint8_t b) {
  b = (uint8_t)(((b & 0xF0) >> 4) | ((b & 0x0F) << 4));
  b = (uint8_t)(((b & 0xCC) >> 2) | ((b & 0x33) << 2));
  b = (uint8_t)(((b & 0xAA) >> 1) | ((b & 0x55) << 1));
  return b;
}

void display_init() {
  lc.shutdown(0, false);   // sacar el MAX7219 del modo ahorro de energía
  lc.setIntensity(0, 4);   // brillo medio (0..15)
  lc.clearDisplay(0);
}

void display_mostrar(const uint16_t* celdas, uint8_t ancho, uint8_t alto) {
  // Este módulo solo dibuja 8x8 (plan B).
  if (celdas == nullptr || ancho != 8 || alto != 8) return;

  for (uint8_t y = 0; y < 8; y++) {
    // Fila par -> byte bajo; fila impar -> byte alto.
    uint8_t fila = (uint8_t)((celdas[y >> 1] >> ((y & 1) << 3)) & 0xFF);

#if INVERTIR_COLUMNAS
    fila = invertir_bits(fila);
#endif

#if INVERTIR_FILAS
    lc.setRow(0, 7 - y, fila);
#else
    lc.setRow(0, y, fila);
#endif
  }
}