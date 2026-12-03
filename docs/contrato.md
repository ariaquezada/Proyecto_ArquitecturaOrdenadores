# Contrato de interfaces (NO se cambia sin avisar a P5)
Plan principal: Arduino Nano (ATmega328P) + matriz LED 8x8 (MAX7219). Plan A (ESP32 + VGA 32x32) es opcional.

## 1. Arquitectura
- Palabra de 16 bits. Arquitectura Harvard: ROM = instrucciones (en flash, PROGMEM), RAM = datos (SRAM).
- Pila de datos: 16 posiciones. Pila de retorno: 8 posiciones. Si alguna se desborda o se vacía de más, la CPU hace HALT y avisa por Serial.
- Una instrucción por paso: buscar, decodificar, ejecutar.

## 2. Formato de instrucción (16 bits)

| Bits 15..11 | Bits 10..0 |
|---|---|
| Opcode (5 bits) | Operando (11 bits) |

Operando: número inmediato (PUSH), dirección de ROM (saltos) o número de puerto (IN/OUT). Sin operando = 0.
Instrucción = (opcode << 11) | operando. Ejemplos: PUSH 5 = 0x0805, ADD = 0x3000, OUT 2 = 0xA802, HALT = 0xB000.

## 3. Juego de instrucciones (23)

| Opcode | Nombre | Efecto en la pila |
|---|---|---|
| 0x00 | NOP | nada |
| 0x01 | PUSH n | ( -- n ) n = 0..2047 |
| 0x02 | DROP | ( a -- ) |
| 0x03 | DUP | ( a -- a a ) |
| 0x04 | SWAP | ( a b -- b a ) |
| 0x05 | OVER | ( a b -- a b a ) |
| 0x06 | ADD | ( a b -- a+b ) |
| 0x07 | SUB | ( a b -- a-b ) |
| 0x08 | AND | ( a b -- a&b ) |
| 0x09 | OR | ( a b -- a\|b ) |
| 0x0A | XOR | ( a b -- a^b ) |
| 0x0B | SHL | ( a -- a<<1 ) |
| 0x0C | SHR | ( a -- a>>1 ) lógico |
| 0x0D | LOAD | ( dir -- RAM[dir] ) |
| 0x0E | STORE | ( valor dir -- ) RAM[dir] = valor (dir es el tope) |
| 0x0F | JMP a | salta a a |
| 0x10 | JZ a | ( x -- ) si x == 0, salta |
| 0x11 | JNZ a | ( x -- ) si x != 0, salta |
| 0x12 | CALL a | guarda PC en la pila de retorno y salta |
| 0x13 | RET | vuelve (saca de la pila de retorno) |
| 0x14 | IN p | ( -- valor del puerto p ) |
| 0x15 | OUT p | ( v -- ) escribe v en el puerto p |
| 0x16 | HALT | detiene la CPU |

Constantes mayores a 2047: PUSH + SHL. Opcode no válido: la CPU hace HALT.

## 4. Memoria

| Espacio | Rango |
|---|---|
| ROM (instrucciones, PROGMEM) | 0x000 a 0x7FF (2048 palabras = 4 KB) |
| RAM (datos, SRAM) | 0x000 a 0x0FF (256 palabras = 512 bytes) |
| Puertos | 0 a 7 |

| RAM | Plan B (8x8) | Plan A (32x32) |
|---|---|---|
| Generación actual | 0x00 a 0x03 | 0x00 a 0x3F |
| Generación siguiente | 0x04 a 0x07 | 0x40 a 0x7F |
| Celdas visitadas (han estado vivas alguna vez) | 0x08 a 0x0B | 0x80 a 0xBF |
| Variables | 0x0C a 0xFF | 0xC0 a 0xFF |

Variables (desplazamiento desde VARIABLES_BASE, recomendado):

| Desplazamiento | Contenido |
|---|---|
| +0 | contador de generaciones |
| +1 | población (celdas vivas) |
| +2 | retardo (x10 ms) |
| +3 | índice del patrón inicial |
| +4 | tiempo transcurrido (suma de retardos, x10 ms) |
| +5, +6, +7 | x (columna), y (fila), vecinos |
| +8 a +15 | temporales |
| +16 a +31 | tabla de máscaras (16 palabras: 1<<0 ... 1<<15) |

Empaquetado: celda (x, y) -> i = y*ANCHO + x; palabra = i/16; bit = i%16.
Plan B: cada palabra guarda 2 filas: fila par en el byte bajo, fila impar en el byte alto; el bit x del byte es la columna x.
Bordes: las celdas fuera de la cuadrícula se consideran muertas (sin envoltura).
Reglas: viva con 2 o 3 vecinos vivos sigue viva; muerta con exactamente 3 vecinos nace; en otro caso muere o sigue muerta.

## 5. Puertos

| Puerto | Sentido | Función |
|---|---|---|
| 0 | IN | Botones. bit0 = PAUSA (alterna con cada pulsación; 1 = en pausa). bit1 = más rápido, bit2 = más lento, bit3 = reinicio/siguiente patrón: valen 1 una sola vez por pulsación |
| 1 | OUT | Mostrar: el valor es la dirección RAM donde empieza el buffer a dibujar. Después de dibujar, la memoria espera (retardo x 10 ms) |
| 2 | OUT | Retardo entre generaciones, en unidades de 10 ms (10 = 100 ms) |

## 6. Pines del Arduino Nano (plan B)

| Función | Pin | Función | Pin |
|---|---|---|---|
| MAX7219 DIN | D12 | Botón pausa | D2 |
| MAX7219 CLK | D11 | Botón más rápido | D3 |
| MAX7219 CS | D10 | Botón más lento | D4 |
| MAX7219 VCC / GND | 5V / GND | Botón reinicio | D5 |

Los botones van entre el pin y GND (INPUT_PULLUP, sin resistencia externa).

## 7. Funciones (firmas en los .h; cada archivo tiene un dueño)
- cpu.h (P1): cpu_reset(), cpu_paso(), cpu_pc()
- mem.h (P2): rom_cargar, rom_leer, ram_leer, ram_escribir, puerto_leer, puerto_escribir
- display.h (P4): display_init(), display_mostrar(celdas, ancho, alto)
- botones.h (P5): botones_init(), botones_leer()
- Python (P3): ensamblador.py, modelo_ref.py

## 8. Presupuesto de memoria del Nano (2 KB de SRAM)
RAM del computador 512 bytes + pilas 48 bytes + librerías y Serial (unos 300 bytes). La ROM va en flash. No usar String ni arreglos grandes extra.

## 9. Cuándo está listo cada módulo
- P1: las 23 instrucciones funcionan y el desbordamiento de pila detiene la CPU.
- P2: ROM en PROGMEM, RAM con validación y puertos según la tabla.
- P3: el ensamblador genera la ROM y vida.asm da las mismas generaciones que modelo_ref.py.
- P4: display_mostrar() dibuja bien un buffer de ejemplo, sin espejo ni giro.
- P5: botones_leer() cumple la semántica del puerto 0 y todo el equipo corre junto.
