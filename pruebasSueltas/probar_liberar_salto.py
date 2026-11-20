# Prueba desechable: ¿soltar A al aterrizar destraba a A semilla 3?

import os
import pickle
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

import neat
from entorno import crear_entorno
from evaluar import correr_episodio
from config_a_ram.agentes_ram import AgenteNEAT

RUTA_CFG = os.path.join(os.path.dirname(__file__), "..", "src", "config_a_ram", "config_a.cfg")
config = neat.Config(neat.DefaultGenome, neat.DefaultReproduction,
                     neat.DefaultSpeciesSet, neat.DefaultStagnation, RUTA_CFG)
with open("modelos/mejor_a_s3.pkl", "rb") as f:
    genoma = pickle.load(f)
red = neat.nn.FeedForwardNetwork.create(genoma, config)

env = crear_entorno()
try:
    for liberar in (False, True):
        r = correr_episodio(env, AgenteNEAT(red, liberar_salto=liberar))
        print("liberar_salto =", liberar, "->", r)
finally:
    env.close()