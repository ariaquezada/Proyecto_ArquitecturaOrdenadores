; ============================================================
; vida.asm - Juego de la Vida 8x8 para el computador de 16 bits
; Ensamblar con:  python ensamblador.py vida.asm
; Pila: (antes -- despues). b = tope, a = el de abajo.
; ============================================================

; ---- Mapa de RAM (contrato, seccion 0.6) ----
.equ GEN_ACT   0      ; generacion actual   0x00..0x03
.equ GEN_SIG   4      ; generacion siguiente 0x04..0x07
.equ VISIT     8      ; celdas visitadas    0x08..0x0B
.equ VARS      12     ; VARIABLES_BASE = 0x0C
.equ CONT      12     ; +0 contador de generaciones
.equ POBL      13     ; +1 poblacion
.equ RETARDO   14     ; +2 retardo (x10 ms)
.equ PATRON    15     ; +3 indice del patron inicial
.equ TIEMPO    16     ; +4 tiempo transcurrido (x10 ms)
.equ X         17     ; +5 columna
.equ Y         18     ; +6 fila
.equ VEC       19     ; +7 vecinos
.equ T0        20     ; +8..+15 temporales
.equ T1        21
.equ T2        22
.equ T3        23
.equ T4        24
.equ T5        25
.equ T6        26
.equ T7        27
.equ MASC      28     ; +16..+31 tabla de mascaras 1<<0 .. 1<<15

; ---- Alias de temporales (cada subrutina usa los suyos) ----
.equ OX        T0     ; OBTENER_CELDA
.equ OY        T1
.equ CX        T2     ; CONTAR_VECINOS
.equ CY        T3
.equ EY        T0     ; ESCRIBIR_CELDA
.equ EX        T1
.equ EV        T2
.equ ED        T3
.equ EM        T4
.equ BASE      T5     ; buffer destino de ESCRIBIR_CELDA
.equ BTN       T6     ; botones leidos en este ciclo
.equ IPN       T0     ; INIT_PATRON

; ---- Constantes ----
.equ HOLD      44     ; espera: cuadros que faltan antes de seguir (pose o fin)
.equ FIN       45     ; 1 = la figura ya termino; al acabar la espera pasa a la siguiente
.equ POSE_N 15     ; (lo escribe gen_patrones.py)
.equ DWELL 20     ; (lo escribe gen_patrones.py)
.equ CAP_GEN 40     ; (lo escribe gen_patrones.py)
.equ AUTO 1      ; (lo escribe gen_patrones.py)  1 = pasa sola a la siguiente figura
.equ N_PATRONES 10     ; cantidad de patrones (lo escribe gen_patrones.py)
.equ RET_MIN   2      ; retardo minimo (20 ms)
.equ RET_MAX   50     ; retardo maximo (500 ms)
.equ RET_PASO  2
.equ FUERA_MASK 2040  ; 0x7F8: distinto de 0 si el valor no esta en 0..7

; ============================================================
; INICIO
; ============================================================
INICIO:
    ; --- tabla de mascaras: MASC[k] = 1 << k, k = 0..15
    PUSH 1
    PUSH T1
    STORE               ; T1 = valor (1)
    PUSH 0
    PUSH T0
    STORE               ; T0 = k (0)
LMASC:
    PUSH T1
    LOAD                ; ( val )
    PUSH T0
    LOAD
    PUSH MASC
    ADD                 ; ( val MASC+k )
    STORE               ; RAM[MASC+k] = val
    PUSH T1
    LOAD
    SHL
    PUSH T1
    STORE               ; val <<= 1
    PUSH T0
    LOAD
    PUSH 1
    ADD
    DUP
    PUSH T0
    STORE               ; k++
    PUSH 16
    SUB
    JNZ LMASC

    ; --- valores iniciales
    PUSH 10
    PUSH RETARDO
    STORE
    PUSH RETARDO
    LOAD
    OUT 2               ; informar el retardo a la memoria
    PUSH 0
    PUSH PATRON
    STORE
    PUSH 0
    CALL INIT_PATRON    ; patron 0 (planeador)
    PUSH 0
    OUT 1               ; dibujar generacion inicial

; ============================================================
; BUCLE PRINCIPAL
; ============================================================
BUCLE:
    IN 0
    PUSH BTN
    STORE               ; BTN = botones (se lee una sola vez por ciclo)

    ; --- reinicio / siguiente patron (bit 3)
    PUSH BTN
    LOAD
    PUSH 8
    AND
    JZ NO_REINICIO
SIGUIENTE:
    PUSH PATRON
    LOAD
    PUSH 1
    ADD
    DUP
    PUSH N_PATRONES
    SUB
    JNZ PAT_OK
    DROP
    PUSH 0
PAT_OK:
    DUP
    PUSH PATRON
    STORE
    CALL INIT_PATRON
    PUSH 0
    OUT 1
    JMP BUCLE
NO_REINICIO:

    ; --- mas rapido (bit 1): retardo -= 2, minimo 2
    PUSH BTN
    LOAD
    PUSH 2
    AND
    JZ NO_RAPIDO
    PUSH RETARDO
    LOAD
    PUSH RET_MIN
    SUB
    JZ NO_RAPIDO
    PUSH RETARDO
    LOAD
    PUSH RET_PASO
    SUB
    PUSH RETARDO
    STORE
    PUSH RETARDO
    LOAD
    OUT 2
NO_RAPIDO:

    ; --- mas lento (bit 2): retardo += 2, maximo 50
    PUSH BTN
    LOAD
    PUSH 4
    AND
    JZ NO_LENTO
    PUSH RETARDO
    LOAD
    PUSH RET_MAX
    SUB
    JZ NO_LENTO
    PUSH RETARDO
    LOAD
    PUSH RET_PASO
    ADD
    PUSH RETARDO
    STORE
    PUSH RETARDO
    LOAD
    OUT 2
NO_LENTO:

    ; --- pausa (bit 0): no avanzar, seguir leyendo botones
    PUSH BTN
    LOAD
    PUSH 1
    AND
    JNZ BUCLE

    ; --- espera: pose inicial de la figura o pausa al terminar (no calcula)
    PUSH HOLD
    LOAD
    JZ CALCULAR
    PUSH HOLD
    LOAD
    PUSH 1
    SUB
    DUP
    PUSH HOLD
    STORE               ; HOLD-- (deja el nuevo valor en la pila)
    JNZ MOSTRAR_ESPERA
    PUSH FIN
    LOAD
    JNZ SIGUIENTE       ; termino la espera final: siguiente figura
    JMP CALCULAR        ; termino la pose: soltar las reglas
MOSTRAR_ESPERA:
    PUSH 0
    OUT 1
    JMP BUCLE

CALCULAR:
    ; --- limpiar generacion siguiente y poblacion
    PUSH 0
    PUSH 4
    STORE
    PUSH 0
    PUSH 5
    STORE
    PUSH 0
    PUSH 6
    STORE
    PUSH 0
    PUSH 7
    STORE
    PUSH 0
    PUSH POBL
    STORE

    ; --- recorrer las 64 celdas (fila por fila)
    PUSH 0
    PUSH Y
    STORE
LY:
    PUSH 0
    PUSH X
    STORE
LX:
    PUSH X
    LOAD
    PUSH Y
    LOAD
    CALL CONTAR_VECINOS
    PUSH VEC
    STORE               ; VEC = vecinos vivos

    PUSH X
    LOAD
    PUSH Y
    LOAD
    CALL OBTENER_CELDA  ; ( viva? )
    JZ CELDA_MUERTA
    ; viva: sigue viva con 2 o 3 vecinos
    PUSH VEC
    LOAD
    PUSH 2
    SUB
    JZ VIVE
    PUSH VEC
    LOAD
    PUSH 3
    SUB
    JZ VIVE
    JMP SIGUE_CELDA
CELDA_MUERTA:
    ; muerta: nace con exactamente 3 vecinos
    PUSH VEC
    LOAD
    PUSH 3
    SUB
    JNZ SIGUE_CELDA
VIVE:
    ; escribir en la generacion siguiente
    PUSH GEN_SIG
    PUSH BASE
    STORE
    PUSH 1
    PUSH X
    LOAD
    PUSH Y
    LOAD
    CALL ESCRIBIR_CELDA
    ; marcar como visitada
    PUSH VISIT
    PUSH BASE
    STORE
    PUSH 1
    PUSH X
    LOAD
    PUSH Y
    LOAD
    CALL ESCRIBIR_CELDA
    ; poblacion++
    PUSH POBL
    LOAD
    PUSH 1
    ADD
    PUSH POBL
    STORE
SIGUE_CELDA:
    PUSH X
    LOAD
    PUSH 1
    ADD
    DUP
    PUSH X
    STORE
    PUSH 8
    SUB
    JNZ LX              ; mientras X != 8
    PUSH Y
    LOAD
    PUSH 1
    ADD
    DUP
    PUSH Y
    STORE
    PUSH 8
    SUB
    JNZ LY              ; mientras Y != 8

    ; --- figura quieta? (siguiente == actual)
    PUSH 0
    LOAD
    PUSH 4
    LOAD
    XOR
    PUSH 1
    LOAD
    PUSH 5
    LOAD
    XOR
    OR
    PUSH 2
    LOAD
    PUSH 6
    LOAD
    XOR
    OR
    PUSH 3
    LOAD
    PUSH 7
    LOAD
    XOR
    OR
    JNZ NO_QUIETA
    CALL MARCAR_FIN
NO_QUIETA:

    ; --- copiar siguiente -> actual, actualizar contadores y mostrar
    CALL COPIAR_BUFFER
    PUSH CONT
    LOAD
    PUSH 1
    ADD
    PUSH CONT
    STORE
    PUSH CONT
    LOAD
    PUSH CAP_GEN
    SUB
    JNZ NO_TOPE
    CALL MARCAR_FIN
NO_TOPE:
    PUSH TIEMPO
    LOAD
    PUSH RETARDO
    LOAD
    ADD
    PUSH TIEMPO
    STORE
    PUSH 0
    OUT 1               ; dibuja GEN_ACT y espera el retardo
    JMP BUCLE

; ============================================================
; OBTENER_CELDA ( x y -- 0 o 1 )
; Lee GEN_ACT. Devuelve 0 si x o y estan fuera de 0..7.
; (x-1 con x=0 da 0xFFFF y x+1 con x=7 da 8: ambos caen fuera)
; ============================================================
OBTENER_CELDA:
    PUSH OY
    STORE
    PUSH OX
    STORE
    PUSH OX
    LOAD
    PUSH FUERA_MASK
    AND
    JNZ OBT_FUERA
    PUSH OY
    LOAD
    PUSH FUERA_MASK
    AND
    JNZ OBT_FUERA
    PUSH OY
    LOAD
    SHR                 ; palabra = y / 2
    LOAD                ; ( palabra )
    PUSH OY
    LOAD
    PUSH 1
    AND
    SHL
    SHL
    SHL                 ; (y & 1) * 8
    PUSH OX
    LOAD
    ADD                 ; bit = (y&1)*8 + x
    PUSH MASC
    ADD
    LOAD                ; ( palabra mascara )
    AND
    JZ OBT_FUERA        ; bit en 0 -> devolver 0
    PUSH 1
    RET
OBT_FUERA:
    PUSH 0
    RET

; ============================================================
; CONTAR_VECINOS ( x y -- n )
; Suma OBTENER_CELDA de los 8 vecinos.
; ============================================================
CONTAR_VECINOS:
    PUSH CY
    STORE
    PUSH CX
    STORE
    PUSH 0              ; acumulador
    ; (-1,-1)
    PUSH CX
    LOAD
    PUSH 1
    SUB
    PUSH CY
    LOAD
    PUSH 1
    SUB
    CALL OBTENER_CELDA
    ADD
    ; (0,-1)
    PUSH CX
    LOAD
    PUSH CY
    LOAD
    PUSH 1
    SUB
    CALL OBTENER_CELDA
    ADD
    ; (+1,-1)
    PUSH CX
    LOAD
    PUSH 1
    ADD
    PUSH CY
    LOAD
    PUSH 1
    SUB
    CALL OBTENER_CELDA
    ADD
    ; (-1,0)
    PUSH CX
    LOAD
    PUSH 1
    SUB
    PUSH CY
    LOAD
    CALL OBTENER_CELDA
    ADD
    ; (+1,0)
    PUSH CX
    LOAD
    PUSH 1
    ADD
    PUSH CY
    LOAD
    CALL OBTENER_CELDA
    ADD
    ; (-1,+1)
    PUSH CX
    LOAD
    PUSH 1
    SUB
    PUSH CY
    LOAD
    PUSH 1
    ADD
    CALL OBTENER_CELDA
    ADD
    ; (0,+1)
    PUSH CX
    LOAD
    PUSH CY
    LOAD
    PUSH 1
    ADD
    CALL OBTENER_CELDA
    ADD
    ; (+1,+1)
    PUSH CX
    LOAD
    PUSH 1
    ADD
    PUSH CY
    LOAD
    PUSH 1
    ADD
    CALL OBTENER_CELDA
    ADD
    RET

; ============================================================
; ESCRIBIR_CELDA ( valor x y -- )
; Pone (valor != 0) o borra (valor = 0) el bit de la celda
; en el buffer cuya direccion base esta en RAM[BASE].
; ============================================================
ESCRIBIR_CELDA:
    PUSH EY
    STORE
    PUSH EX
    STORE
    PUSH EV
    STORE
    ; ED = BASE + y/2   (direccion de la palabra)
    PUSH EY
    LOAD
    SHR
    PUSH BASE
    LOAD
    ADD
    PUSH ED
    STORE
    ; EM = mascara de la celda
    PUSH EY
    LOAD
    PUSH 1
    AND
    SHL
    SHL
    SHL
    PUSH EX
    LOAD
    ADD
    PUSH MASC
    ADD
    LOAD
    PUSH EM
    STORE
    ; palabra | mascara
    PUSH ED
    LOAD
    LOAD
    PUSH EM
    LOAD
    OR
    PUSH EV
    LOAD
    JNZ ESC_GUARDAR     ; valor 1: dejar (palabra | mascara)
    PUSH EM
    LOAD
    XOR                 ; valor 0: (palabra | m) ^ m = palabra sin el bit
ESC_GUARDAR:
    PUSH ED
    LOAD
    STORE
    RET

; ============================================================
; INIT_PATRON ( n -- )
; n = 0 planeador, 1 parpadeador, 2 bloque.
; Carga GEN_ACT, copia a VISIT y reinicia contadores.
; ============================================================
INIT_PATRON:
; ---BEGIN_PATRONES (generado por gen_patrones.py, no editar a mano)---
    PUSH IPN
    STORE
    PUSH 0
    PUSH 0
    STORE
    PUSH 0
    PUSH 1
    STORE
    PUSH 0
    PUSH 2
    STORE
    PUSH 0
    PUSH 3
    STORE
    PUSH IPN
    LOAD
    JZ IP_0
    PUSH IPN
    LOAD
    PUSH 1
    SUB
    JZ IP_1
    PUSH IPN
    LOAD
    PUSH 2
    SUB
    JZ IP_2
    PUSH IPN
    LOAD
    PUSH 3
    SUB
    JZ IP_3
    PUSH IPN
    LOAD
    PUSH 4
    SUB
    JZ IP_4
    PUSH IPN
    LOAD
    PUSH 5
    SUB
    JZ IP_5
    PUSH IPN
    LOAD
    PUSH 6
    SUB
    JZ IP_6
    PUSH IPN
    LOAD
    PUSH 7
    SUB
    JZ IP_7
    PUSH IPN
    LOAD
    PUSH 8
    SUB
    JZ IP_8
    JMP IP_9
IP_0:                  ; planeador
    PUSH 1026
    PUSH 0
    STORE
    PUSH 7
    PUSH 1
    STORE
    JMP IP_FIN
IP_1:                  ; parpadeador
    PUSH 1792
    SHL
    SHL
    PUSH 1
    STORE
    JMP IP_FIN
IP_2:                  ; bloque
    PUSH 1536
    SHL
    SHL
    PUSH 1
    STORE
    PUSH 24
    PUSH 2
    STORE
    JMP IP_FIN
IP_3:                  ; corazon
    PUSH 153
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    PUSH 102
    OR
    PUSH 0
    STORE
    PUSH 129
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    PUSH 129
    OR
    PUSH 1
    STORE
    PUSH 36
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    PUSH 66
    OR
    PUSH 2
    STORE
    PUSH 24
    PUSH 3
    STORE
    JMP IP_FIN
IP_4:                  ; bellota
    PUSH 512
    PUSH 0
    STORE
    PUSH 115
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    PUSH 8
    OR
    PUSH 1
    STORE
    JMP IP_FIN
IP_5:                  ; diamante
    PUSH 1155
    SHL
    SHL
    SHL
    PUSH 0
    STORE
    PUSH 129
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    PUSH 66
    OR
    PUSH 1
    STORE
    PUSH 66
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    PUSH 129
    OR
    PUSH 2
    STORE
    PUSH 1545
    SHL
    SHL
    PUSH 3
    STORE
    JMP IP_FIN
IP_6:                  ; cruz
    PUSH 1542
    SHL
    SHL
    PUSH 0
    STORE
    PUSH 255
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    PUSH 24
    OR
    PUSH 1
    STORE
    PUSH 24
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    PUSH 255
    OR
    PUSH 2
    STORE
    PUSH 1542
    SHL
    SHL
    PUSH 3
    STORE
    JMP IP_FIN
IP_7:                  ; carita
    PUSH 66
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    PUSH 60
    OR
    PUSH 0
    STORE
    PUSH 129
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    PUSH 165
    OR
    PUSH 1
    STORE
    PUSH 153
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    PUSH 165
    OR
    PUSH 2
    STORE
    PUSH 60
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    PUSH 66
    OR
    PUSH 3
    STORE
    JMP IP_FIN
IP_8:                  ; estrella
    PUSH 1542
    SHL
    SHL
    PUSH 0
    STORE
    PUSH 60
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    SHL
    PUSH 255
    OR
    PUSH 1
    STORE
    PUSH 1155
    SHL
    SHL
    SHL
    PUSH 2
    STORE
    PUSH 66
    PUSH 3
    STORE
    JMP IP_FIN
IP_9:                  ; choque
    PUSH 512
    PUSH 0
    STORE
    PUSH 1796
    PUSH 1
    STORE
    PUSH 1284
    SHL
    SHL
    SHL
    SHL
    SHL
    PUSH 2
    STORE
    PUSH 192
    PUSH 3
    STORE
    JMP IP_FIN
; ---END_PATRONES---
IP_FIN:
    ; visitadas = actual (las celdas iniciales ya estuvieron vivas)
    PUSH 0
    LOAD
    PUSH 8
    STORE
    PUSH 1
    LOAD
    PUSH 9
    STORE
    PUSH 2
    LOAD
    PUSH 10
    STORE
    PUSH 3
    LOAD
    PUSH 11
    STORE
    PUSH 0
    PUSH CONT
    STORE
    PUSH 0
    PUSH TIEMPO
    STORE
    PUSH POSE_N
    PUSH HOLD
    STORE               ; pose: la figura se ve quieta POSE_N-1 cuadros
    PUSH 0
    PUSH FIN
    STORE
    RET

; ============================================================
; MARCAR_FIN: si AUTO, avisa que la figura termino y empieza la espera final
; ============================================================
MARCAR_FIN:
    PUSH AUTO
    JZ MF_RET
    PUSH 1
    PUSH FIN
    STORE
    PUSH DWELL
    PUSH HOLD
    STORE
MF_RET:
    RET

; ============================================================
; COPIAR_BUFFER: copia 4 palabras de 0x04..0x07 a 0x00..0x03
; ============================================================
COPIAR_BUFFER:
    PUSH 4
    LOAD
    PUSH 0
    STORE
    PUSH 5
    LOAD
    PUSH 1
    STORE
    PUSH 6
    LOAD
    PUSH 2
    STORE
    PUSH 7
    LOAD
    PUSH 3
    STORE
    RET
    