// Dueño: P5.
// Botones con antirrebote de 30 ms.
//
// El muestreo se hace en una interrupción de Timer2 cada 1 ms (solo AVR/Nano).
// Así no se pierde ninguna pulsación aunque la CPU virtual esté dentro del
// delay() de puerto_escribir(1, ...) (la espera entre generaciones).
// botones_leer() solo entrega lo que la interrupción ya registró.
#include <Arduino.h>
#include "botones.h"
#include "config.h"

#define N_BTN        4
#define T_ANTIRREBOTE 30   // ms (muestras consecutivas iguales para aceptar un cambio)

// Orden = bit del puerto 0: 0 pausa, 1 rápido, 2 lento, 3 reinicio
static const uint8_t PINES[N_BTN] = {
  PIN_BTN_PAUSA, PIN_BTN_RAPIDO, PIN_BTN_LENTO, PIN_BTN_REINICIO
};

static bool             estable[N_BTN];     // estado ya filtrado (true = presionado)
static uint8_t          cuenta[N_BTN];      // muestras seguidas distintas al estado estable
static volatile uint8_t pendientes = 0;     // bits 1..3: eventos de un solo uso
static volatile bool    en_pausa   = false; // bit 0: alterna con cada pulsación

// Una muestra de todos los botones (se llama cada 1 ms).
static void muestrear() {
  for (uint8_t i = 0; i < N_BTN; i++) {
    bool lectura = (digitalRead(PINES[i]) == LOW);   // pulsado = LOW
    if (lectura == estable[i]) {
      cuenta[i] = 0;
    } else if (++cuenta[i] >= T_ANTIRREBOTE) {
      cuenta[i] = 0;
      estable[i] = lectura;
      if (lectura) {                                 // flanco: acaba de presionarse
        if (i == 0) en_pausa = !en_pausa;
        else        pendientes |= (1 << i);
      }
    }
  }
}

#if defined(__AVR__)
ISR(TIMER2_COMPA_vect) { muestrear(); }
#endif

void botones_init() {
  for (uint8_t i = 0; i < N_BTN; i++) {
    pinMode(PINES[i], INPUT_PULLUP);
    estable[i] = false;
    cuenta[i]  = 0;
  }
  pendientes = 0;
  en_pausa   = false;

#if defined(__AVR__)
  // Timer2 en modo CTC: 16 MHz / 128 / 125 = 1 kHz (una interrupción por ms)
  noInterrupts();
  TCCR2A = (1 << WGM21);
  TCCR2B = (1 << CS22) | (1 << CS20);   // prescaler 128
  OCR2A  = 124;
  TCNT2  = 0;
  TIMSK2 = (1 << OCIE2A);
  interrupts();
#endif
}

uint16_t botones_leer() {
#if !defined(__AVR__)
  // Sin interrupción (otras placas): muestrear 1 vez por milisegundo aquí.
  static uint32_t t_ultimo = 0;
  uint32_t ahora = millis();
  while (t_ultimo != ahora && (uint32_t)(ahora - t_ultimo) < 1000) {
    t_ultimo++;
    muestrear();
  }
  t_ultimo = ahora;
#endif
  uint16_t r;
  noInterrupts();
  r = pendientes | (en_pausa ? 1 : 0);
  pendientes = 0;                // los bits 1..3 se borran al leer
  interrupts();
  return r;
}