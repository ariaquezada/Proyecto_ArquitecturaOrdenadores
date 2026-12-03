#pragma once
// Dueño: P3. Este archivo lo GENERA ensamblador.py a partir de vida.asm. No se edita a mano.
// PROGMEM = el programa vive en la memoria flash (el Nano tiene solo 2 KB de RAM).
#include <Arduino.h>
#include <stdint.h>
// Programa de relleno: solo HALT (0xB000 = HALT con operando 0)
const uint16_t PROGRAMA[] PROGMEM = { 0xB000 };
const uint16_t PROGRAMA_N = 1;
