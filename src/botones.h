#pragma once
// FIRMAS FIJAS - dueño P5 (implementa en botones.cpp)
#include <stdint.h>
void     botones_init();
// bit0 = PAUSA: estado que alterna con cada pulsación (1 = en pausa)
// bit1 = más rápido, bit2 = más lento, bit3 = reinicio/siguiente patrón:
//        valen 1 UNA sola vez por pulsación (se borran al leer)
uint16_t botones_leer();
