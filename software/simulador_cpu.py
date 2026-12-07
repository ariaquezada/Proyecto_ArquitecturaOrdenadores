#!/usr/bin/env python3
"""Simulador minimo de la CPU de pila (seccion 3.5) y prueba de vida.asm.

Uso:  python simulador_cpu.py            (prueba los 3 patrones, 12 generaciones)
"""
import sys
import ensamblador as asm
import modelo_ref as ref

M = 0xFFFF
RAM_TAM = 256


class CPU:
    def __init__(self, rom, botones=None, max_pantallas=10**9):
        self.rom = rom
        self.ram = [0] * RAM_TAM
        self.pila, self.ret = [], []
        self.pc = 0
        self.detenida = False
        self.retardo = 10
        self.pantallas = []          # copias de RAM[v..v+3] en cada OUT 1
        self.botones = botones or {}  # nro_de_lectura -> valor del puerto 0
        self.lecturas = 0
        self.instr = 0
        self.max_pantallas = max_pantallas
        self.instr_por_pantalla = []
        self._ultimo = 0

    def push(self, v):
        if len(self.pila) >= 16:
            raise RuntimeError("desbordamiento de pila de datos")
        self.pila.append(v & M)

    def pop(self):
        if not self.pila:
            raise RuntimeError("pila de datos vacia")
        return self.pila.pop()

    def paso(self):
        instr = self.rom[self.pc] if self.pc < len(self.rom) else 0xB000
        self.pc += 1
        op, n = instr >> 11, instr & 0x7FF
        self.instr += 1
        if op == 0x00: pass
        elif op == 0x01: self.push(n)
        elif op == 0x02: self.pop()
        elif op == 0x03: a = self.pop(); self.push(a); self.push(a)
        elif op == 0x04: b = self.pop(); a = self.pop(); self.push(b); self.push(a)
        elif op == 0x05: b = self.pop(); a = self.pop(); self.push(a); self.push(b); self.push(a)
        elif op == 0x06: b = self.pop(); a = self.pop(); self.push(a + b)
        elif op == 0x07: b = self.pop(); a = self.pop(); self.push(a - b)
        elif op == 0x08: b = self.pop(); a = self.pop(); self.push(a & b)
        elif op == 0x09: b = self.pop(); a = self.pop(); self.push(a | b)
        elif op == 0x0A: b = self.pop(); a = self.pop(); self.push(a ^ b)
        elif op == 0x0B: self.push(self.pop() << 1)
        elif op == 0x0C: self.push(self.pop() >> 1)
        elif op == 0x0D:
            d = self.pop()
            if d >= RAM_TAM: raise RuntimeError(f"LOAD fuera de rango: {d}")
            self.push(self.ram[d])
        elif op == 0x0E:
            d = self.pop(); v = self.pop()
            if d >= RAM_TAM: raise RuntimeError(f"STORE fuera de rango: {d}")
            self.ram[d] = v
        elif op == 0x0F: self.pc = n
        elif op == 0x10:
            if self.pop() == 0: self.pc = n
        elif op == 0x11:
            if self.pop() != 0: self.pc = n
        elif op == 0x12:
            if len(self.ret) >= 8: raise RuntimeError("desbordamiento pila de retorno")
            self.ret.append(self.pc); self.pc = n
        elif op == 0x13: self.pc = self.ret.pop()
        elif op == 0x14:
            if n == 0:
                self.push(self.botones.get(self.lecturas, 0)); self.lecturas += 1
            else:
                self.push(0)
        elif op == 0x15:
            v = self.pop()
            if n == 1:
                self.pantallas.append(self.ram[v:v + 4])
                self.instr_por_pantalla.append(self.instr - self._ultimo)
                self._ultimo = self.instr
                if len(self.pantallas) >= self.max_pantallas:
                    self.detenida = True
            elif n == 2:
                self.retardo = v
            else:
                self.salida = getattr(self, "salida", []) + [v]
        elif op == 0x16: self.detenida = True
        else:
            self.detenida = True
            raise RuntimeError(f"opcode invalido {op:#x}")

    def correr(self, limite=10**8):
        while not self.detenida and self.instr < limite:
            self.paso()


def probar_vida(gens=12):
    with open("vida.asm", encoding="utf-8") as f:
        rom = asm.ensamblar(f.read())
    print(f"ROM: {len(rom)} palabras de 2048")
    todo_ok = True
    # --- 1) cada figura elegida con el boton de reinicio: pose y luego las generaciones
    for idx, nombre in enumerate(ref.ORDEN):
        botones = {k: 8 for k in range(idx)}      # idx pulsaciones de reinicio
        cpu = CPU(rom, botones, max_pantallas=1 + idx + ref.POSE_N + gens)
        cpu.correr()
        esperado = ref.generaciones(ref.PATRONES[nombre], gens)
        obtenido = [cpu.pantallas[idx]] + cpu.pantallas[idx + ref.POSE_N: idx + ref.POSE_N + gens]
        ok = obtenido == esperado
        todo_ok &= ok
        medio = sum(cpu.instr_por_pantalla[idx + ref.POSE_N:]) / max(1, gens)
        print(f"{nombre:12s} {'OK ' if ok else 'FALLA'}  instr/generacion ~ {medio:,.0f}")
        if not ok:
            for g, (o, e) in enumerate(zip(obtenido, esperado)):
                if o != e:
                    print(f"  gen {g}: CPU={[hex(x) for x in o]} modelo={[hex(x) for x in e]}")
                    break
    # --- 2) espectaculo completo (solo si AUTO = 1; con AUTO = 0 cada figura sigue hasta que se pulse reinicio)
    if ref.AUTO:
        n = len(ref.espectaculo(10**6 if False else 1))  # (solo para tener la funcion cargada)
        total = 0
        cuadros = ref.espectaculo(6000)
        # cuadros hasta que termina la vuelta completa y empieza de nuevo el planeador
        fin_vuelta = next(i for i in range(10, len(cuadros))
                          if cuadros[i] == tuple(ref.PATRONES["planeador"]) and cuadros[i - 1] != cuadros[i])
        n = fin_vuelta + 1 + ref.POSE_N
        cpu = CPU(rom, {}, max_pantallas=n)
        cpu.correr()
        esperado = ref.espectaculo(n)
        ok = [tuple(p) for p in cpu.pantallas] == esperado
        todo_ok &= ok
        print(f"espectaculo  {'OK ' if ok else 'FALLA'}  {n} cuadros, {len(ref.ORDEN)} figuras y vuelta al inicio")
        if not ok:
            for i, (o, e) in enumerate(zip(cpu.pantallas, esperado)):
                if tuple(o) != e:
                    print(f"  cuadro {i}: CPU={[hex(x) for x in o]} modelo={[hex(x) for x in e]}")
                    break
    else:
        cpu = CPU(rom, {}, max_pantallas=400)
        cpu.correr()
        esp = [tuple(p) for p in ref.generaciones(ref.PATRONES['planeador'], 400)]
        pose = [esp[0]] * ref.POSE_N
        ok = [tuple(p) for p in cpu.pantallas] == pose + esp[1:400 - ref.POSE_N + 1]
        todo_ok &= ok
        print(f"sin cambio automatico  {'OK ' if ok else 'FALLA'}  400 cuadros y sigue en el planeador")
    # --- 3) botones: pausa, rapido, lento
    cpu = CPU(rom, {3: 1, 6: 0, 7: 2, 8: 2, 9: 4}, max_pantallas=40)
    cpu.correr(2_000_000)
    print("botones: retardo final =", cpu.retardo, "(esperado 8: -2 -2 +2 desde 10 = 8)")
    todo_ok &= (cpu.retardo == 8)
    return todo_ok


if __name__ == "__main__":
    sys.exit(0 if probar_vida(int(sys.argv[1]) if len(sys.argv) > 1 else 12) else 1)