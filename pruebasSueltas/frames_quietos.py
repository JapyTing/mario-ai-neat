# frames_quietos.py - Lista los tramos donde el agente no avanza en x.
# Uso (desde la raíz): python pruebasSueltas\frames_quietos.py [modelo] [cfg]

import os
import pickle
import sys

import neat

sys.path.insert(0, "src")  # para importar los módulos de src

from entorno import crear_entorno
from config_a_ram.agentes_ram import AgenteNEAT
from config_a_ram.percepcion_ram import leer_estado

MODELO = sys.argv[1] if len(sys.argv) > 1 else os.path.join("modelos", "agente_final.pkl")
CFG = sys.argv[2] if len(sys.argv) > 2 else os.path.join("src", "config_a_ram", "config_final.cfg")
MAX_FRAMES = 4000

# 1) Cargar la red
config = neat.Config(neat.DefaultGenome, neat.DefaultReproduction,
                     neat.DefaultSpeciesSet, neat.DefaultStagnation, CFG)
with open(MODELO, "rb") as f:
    genoma = pickle.load(f)
red = neat.nn.FeedForwardNetwork.create(genoma, config)
agente = AgenteNEAT(red, liberar_salto=True)

# 2) Jugar guardando x, acción y estado de suelo de cada frame
env = crear_entorno()
obs = env.reset()
ram = env.unwrapped.ram
xs, acciones, suelos = [], [], []
for _ in range(MAX_FRAMES):
    accion = agente.act(obs, {"ram": ram})
    obs, recompensa, hecho, info = env.step(accion)
    estado = leer_estado(ram)
    xs.append(estado["x"])
    acciones.append(accion)
    suelos.append(int(ram[0x1D]))
    if hecho:
        break
env.close()
print(f"Frames totales: {len(xs)} | x final: {xs[-1]}")

# 3) Tramos donde x no avanza (x igual o menor que el frame anterior)
tramos = []
i = 1
while i < len(xs):
    if xs[i] <= xs[i - 1]:
        j = i
        while j + 1 < len(xs) and xs[j + 1] <= xs[j]:
            j += 1
        tramos.append((i, j - i + 1, xs[i], sorted(set(acciones[i:j + 1])),
                       sorted(set(suelos[i:j + 1]))))
        i = j + 1
    else:
        i += 1

total = sum(t[1] for t in tramos)
print(f"Frames sin avanzar: {total} en {len(tramos)} tramos\n")
print("frame_ini | largo |    x | col | acciones | suelo(0=tierra,1=aire,2=caida)")
for ini, largo, x, acc, suelo in tramos:
    print(f"{ini:9d} | {largo:5d} | {x:4d} | {x // 16:3d} | {acc} | {suelo}")