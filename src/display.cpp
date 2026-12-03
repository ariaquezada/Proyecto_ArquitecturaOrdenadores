// Dueño: P4. Plan B = matriz LED 8x8 con MAX7219 (librería LedControl, ya declarada en platformio.ini).
// Pines: PIN_MATRIZ_DIN / PIN_MATRIZ_CLK / PIN_MATRIZ_CS (config.h).
#include "display.h"
#include "config.h"

// TODO P4:
//   #include <LedControl.h>
//   static LedControl lc(PIN_MATRIZ_DIN, PIN_MATRIZ_CLK, PIN_MATRIZ_CS, 1);

void display_init() {
  // TODO P4: lc.shutdown(0, false); lc.setIntensity(0, 4); lc.clearDisplay(0);
}
void display_mostrar(const uint16_t* celdas, uint8_t ancho, uint8_t alto) {
  // TODO P4: para cada fila y (0..7): byte = (celdas[y / 2] >> ((y % 2) * 8)) & 0xFF; lc.setRow(0, y, byte);
  //          (si la imagen sale espejada o girada, corregir aquí)
}
