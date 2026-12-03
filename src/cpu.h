#pragma once
// FIRMAS FIJAS - dueño P1 (implementa en cpu.cpp)
#include <stdint.h>
void     cpu_reset();      // PC=0, pilas vacías
bool     cpu_paso();       // ejecuta UNA instrucción; devuelve false si quedó en HALT
uint16_t cpu_pc();         // contador de programa (para depurar)
