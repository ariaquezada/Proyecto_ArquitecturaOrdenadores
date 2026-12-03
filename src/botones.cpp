// Dueño: P5.
#include <Arduino.h>
#include "botones.h"
#include "config.h"

// TODO P5: estado de cada botón, tiempo del último cambio (millis) y bits pendientes.

void botones_init() {
  // TODO P5: pinMode(PIN_BTN_PAUSA, INPUT_PULLUP); idem RAPIDO, LENTO y REINICIO
}
uint16_t botones_leer() {
  return 0; // TODO P5: antirrebote ~30 ms; bit0 alterna; bits 1..3 de un solo uso
}
