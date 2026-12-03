# ZIP 0 (base) - Computador de 16 bits con Juego de la Vida
Plan principal: **Arduino Nano + matriz LED 8x8 (MAX7219)**. Plan A (ESP32 + VGA) opcional.

Este es el **zip base**. Lo manda P5 y lo reciben los 5. Contiene el esqueleto del proyecto con las
interfaces ya definidas. Cada persona programa SOLO sus archivos.

## Reglas del zip base
1. **No se modifica** lo que no es tuyo. Cada archivo tiene un dueño (tabla abajo).
2. **No se cambian** `isa.h`, `config.h`, los archivos `.h` (firmas) ni `docs/contrato.md`. Si necesitas un cambio, se lo pides a P5 y P5 avisa a todo el grupo.
3. Los `.cpp` y los `.py` vienen con relleno (stubs). El dueño los reemplaza.
4. Si el módulo de otro todavía no está, pruébalo con datos falsos (ver la guía de cada persona).
5. Al terminar tu parte entregas tu módulo probado y una nota corta de cómo se usa.

## Qué contiene

| Archivo | Dueño | Qué es |
|---|---|---|
| `platformio.ini` | P5 | Placa, plan y librerías |
| `src/isa.h` | P5 (fijo) | Opcodes del juego de instrucciones |
| `src/config.h` | P5 (fijo) | Plan, tamaños, direcciones de memoria y pines |
| `src/cpu.h` / `cpu.cpp` | P1 | Máquina de pila |
| `src/mem.h` / `mem.cpp` | P2 | ROM (PROGMEM), RAM y puertos |
| `src/rom_programa.h` | P3 | ROM generada por el ensamblador (no se edita a mano) |
| `src/display.h` / `display.cpp` | P4 | Matriz LED 8x8 |
| `src/botones.h` / `botones.cpp` | P5 | Pulsadores con antirrebote |
| `src/main.cpp` | P5 | Programa principal (une todo) |
| `software/ensamblador.py` | P3 | .asm -> palabras de 16 bits (genera rom_programa.h) |
| `software/modelo_ref.py` | P3 | Juego de la Vida en Python para comparar |
| `software/vida.asm` | P3 | Programa del Juego de la Vida en lenguaje de pila |
| `docs/contrato.md` | P5 (fijo) | Especificación completa |

## Cómo abrirlo en VS Code (PlatformIO)
1. Descomprime `zip0_base.zip`. Quedará una carpeta `proyecto`.
2. En VS Code, ve a **Extensions** (ícono de cuadritos), busca **PlatformIO IDE** e instálalo. Cuando termine, presiona **Reload Now** (o cierra y abre VS Code). La primera vez tarda unos minutos.
3. **File, Open Folder** y elige la carpeta `proyecto`. Espera hasta que diga "Configuring project: 100%" y aparezca la barra azul de PlatformIO abajo.
4. Abajo, en esa barra, presiona el **check (Build)**. La primera vez descarga las herramientas del Nano y puede tardar. Debe terminar en **SUCCESS** en verde, con el uso de RAM y Flash.
5. Para cargar al Nano: conéctalo por USB y presiona la **flecha (Upload)**. Para ver mensajes, el **enchufe (Monitor)**, a 115200.
El entorno `nano_8x8` es el predeterminado. Si el Nano clon no carga, prueba `board = nanoatmega328new` en `platformio.ini`. Si el computador no lo reconoce, instala el driver CH340.

## Nombres de los zips siguientes (relevo)
`zip0_base` -> `zip1_P1P2` -> `zip2_P3` -> `zip3_P4` -> `zip4_final` (P5).
