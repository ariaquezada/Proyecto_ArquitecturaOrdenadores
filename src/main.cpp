#include <Arduino.h>
// Dueño: P5. Programa principal: une CPU, memoria, pantalla y botones.
#include "config.h"
#include "isa.h"
#include "cpu.h"
#include "mem.h"
#include "display.h"
#include "botones.h"
#include "rom_programa.h"

// Poner en 1 para ver el PC por Serial cada segundo (solo para depurar).
#define DEBUG_PC 0

static bool aviso_halt = false;

void setup() {
  Serial.begin(115200);
  botones_init();
  display_init();
  rom_cargar(PROGRAMA, PROGRAMA_N);
  cpu_reset();
  Serial.println(F("Listo"));
}

void loop() {
  if (!cpu_paso()) {
    // CPU detenida: avisar una sola vez y NO bloquear el loop.
    if (!aviso_halt) {
      aviso_halt = true;
      Serial.print(F("CPU detenida en PC="));
      Serial.println(cpu_pc());
    }
    return;
  }

#if DEBUG_PC
  static uint32_t t_pc = 0;
  if (millis() - t_pc >= 1000) {
    t_pc = millis();
    Serial.print(F("pc="));
    Serial.println(cpu_pc());
  }
#endif
}