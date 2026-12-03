#pragma once
// Dueño P5. El plan se elige en platformio.ini (build_flags -DPLAN_A o -DPLAN_B).
// Si no se define ninguno, se usa el plan B (Arduino Nano + matriz 8x8).
#if !defined(PLAN_A) && !defined(PLAN_B)
  #define PLAN_B
#endif

#ifdef PLAN_A
  #define ANCHO            32
  #define ALTO             32
  #define PALABRAS_BUFFER  64      // 1024 celdas / 16
#else
  #define ANCHO            8
  #define ALTO             8
  #define PALABRAS_BUFFER  4       // 64 celdas / 16
#endif

// La ROM vive en la memoria flash (PROGMEM), no en la RAM del Nano.
#define ROM_TAM          2048
#define RAM_TAM          256       // 256 palabras = 512 bytes de SRAM

#define BUF_ACTUAL       0x00
#define BUF_SIGUIENTE    PALABRAS_BUFFER       // Plan B = 0x04, Plan A = 0x40
#define BUF_VISITADAS    (2 * PALABRAS_BUFFER) // Plan B = 0x08, Plan A = 0x80
#define VARIABLES_BASE   (3 * PALABRAS_BUFFER) // Plan B = 0x0C, Plan A = 0xC0

// Puertos
#define PUERTO_BOTONES   0   // IN
#define PUERTO_PANTALLA  1   // OUT (valor = dirección RAM del buffer a dibujar)
#define PUERTO_RETARDO   2   // OUT (unidades de 10 ms: 10 = 100 ms)

// Pines del Arduino Nano (plan B). Fijos: nadie los cambia sin avisar a P5.
#define PIN_MATRIZ_DIN   12  // MAX7219 DIN
#define PIN_MATRIZ_CLK   11  // MAX7219 CLK
#define PIN_MATRIZ_CS    10  // MAX7219 CS (LOAD)
#define PIN_BTN_PAUSA    2   // pulsador a GND (INPUT_PULLUP)
#define PIN_BTN_RAPIDO   3
#define PIN_BTN_LENTO    4
#define PIN_BTN_REINICIO 5
