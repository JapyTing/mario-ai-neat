# Prueba desechable: valores frame a frame de A semilla 3 cuando se atasca (x≈2226).

import os
import pickle
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

import neat
from entorno import crear_entorno
from config_a_ram.percepcion_ram import leer_estado
from config_a_ram.agentes_ram import AgenteNEAT

DESDE, HASTA = 900, 930
RUTA_CFG = os.path.join(os.path.dirname(__file__), "..", "src", "config_a_ram", "config_a.cfg")
config = neat.Config(neat.DefaultGenome, neat.DefaultReproduction,
                     neat.DefaultSpeciesSet, neat.DefaultStagnation, RUTA_CFG)
with open("modelos/mejor_a_s3.pkl", "rb") as f:
    genoma = pickle.load(f)
agente = AgenteNEAT(neat.nn.FeedForwardNetwork.create(genoma, config), liberar_salto=True)

env = crear_entorno()
env.reset()
info = {"ram": env.unwrapped.ram}
obs = None
print("frame | x | y_pantalla | ram[0x1D] | en_suelo | sin_avanzar | accion")
try:
    for frame in range(1, HASTA + 1):
        ram = env.unwrapped.ram
        estado = leer_estado(ram)                            # Lo que ve el agente en este frame
        accion = agente.act(obs, info)
        if frame >= DESDE:
            print(frame, "|", estado["x"], "|", int(ram[0x03B8]), "|", int(ram[0x1D]),
                  "|", estado["en_suelo"], "|", agente.frames_sin_avanzar, "|", accion)
        obs, reward, done, info = env.step(accion)
        info["ram"] = env.unwrapped.ram
        if done:
            print("done en el frame", frame)
            break
finally:
    env.close()