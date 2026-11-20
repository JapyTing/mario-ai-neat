# ver_fallo.py - Dibuja el mapa alrededor de Mario antes de morir.
# Uso (desde la raíz): python pruebasSueltas\ver_fallo.py [a|b0|b|b2] [semilla] [frames_antes_de_morir ...]
# Ejemplo:            python pruebasSueltas\ver_fallo.py a 1 60 30 10 0

import os
import pickle
import sys

import neat

sys.path.insert(0, "src")  # para importar los módulos de src

from entorno import crear_entorno
from config_a_ram.agentes_ram import AgenteNEAT
from config_a_ram.percepcion_ram import bloque, leer_estado, leer_terreno_v2

CFGS = {"a": "config_a.cfg", "b0": "config_b0.cfg", "b": "config_b.cfg", "b2": "config_b2.cfg"}
LETRA = sys.argv[1].lower() if len(sys.argv) > 1 else "a"
SEMILLA = int(sys.argv[2]) if len(sys.argv) > 2 else 1
ANTES = [int(v) for v in sys.argv[3:]] or [60, 30, 10, 0]  # frames antes del final
MAX_FRAMES = 3000

# 1) Cargar red entrenada con adaptador
config = neat.Config(neat.DefaultGenome, neat.DefaultReproduction,
                     neat.DefaultSpeciesSet, neat.DefaultStagnation,
                     os.path.join("src", "config_a_ram", CFGS[LETRA]))
with open(os.path.join("modelos", f"mejor_{LETRA}_adap_s{SEMILLA}.pkl"), "rb") as f:
    genoma = pickle.load(f)
red = neat.nn.FeedForwardNetwork.create(genoma, config)
agente = AgenteNEAT(red, liberar_salto=True)

# 2) Correr el episodio guardando una copia de la RAM y la acción de cada frame
env = crear_entorno()
rams, acciones = [], []
obs = env.reset()
ram_vivo = env.unwrapped.ram
for frame in range(MAX_FRAMES):
    accion = agente.act(obs, {"ram": ram_vivo})
    rams.append(ram_vivo.copy())
    acciones.append(accion)
    obs, recompensa, hecho, info = env.step(accion)
    if hecho:
        break
env.close()
print(f"Episodio terminado en el frame {len(rams)} (x final = {leer_estado(rams[-1])['x']})")


def dibujar(ram, etiqueta):
    x = int(ram[0x6D]) * 256 + int(ram[0x86])
    col = x // 16
    fila_m = (int(ram[0x03B8]) + 16 - 32) // 16
    print(f"\n--- {etiqueta} | x={x} | col={col} | fila Mario={fila_m} | "
          f"suelo={int(ram[0x1D])} ---")
    for fila in range(13):
        linea = ""
        for c in range(col - 3, col + 13):
            if c == col and fila == fila_m:
                linea += "M"
            else:
                linea += "#" if bloque(ram, c, fila) != 0 else "."
        print(f"{fila:2d} {linea}")


# 3) Dibujar los frames pedidos (contados hacia atrás desde el final)
for n in ANTES:
    i = max(0, len(rams) - 1 - n)
    dibujar(rams[i], f"{n} frames antes del final (acción={acciones[i]})")

print("\nTerreno [obst1, obst2, obst3, hueco, dist_hueco, altura]")
for n in ANTES:
    i = max(0, len(rams) - 1 - n)
    print(n, "frames antes:", [round(v, 2) for v in leer_terreno_v2(rams[i])])