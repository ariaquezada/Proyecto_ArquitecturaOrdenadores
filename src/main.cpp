#include <Arduino.h>
// Dueño: P5. Programa principal: une CPU, memoria, pantalla y botones.
#include "config.h"
#include "isa.h"
#include "cpu.h"
#include "mem.h"
#include "display.h"
#include "botones.h"
#include "rom_programa.h"

void setup() {
  Serial.begin(115200);
  botones_init();
  display_init();
  rom_cargar(PROGRAMA, PROGRAMA_N);
  cpu_reset();
}

void loop() {
  if (!cpu_paso()) {
    // CPU en HALT
    delay(1000);
  }
}
