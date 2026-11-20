# ver_jugar.py - Muestra en una ventana al agente jugando.
# Uso (desde la raíz):
#   python pruebasSueltas\ver_jugar.py                      -> agente final a velocidad normal
#   python pruebasSueltas\ver_jugar.py <modelo> <cfg> <velocidad>
# Ejemplos:
#   python pruebasSueltas\ver_jugar.py modelos\agente_final.pkl src\config_a_ram\config_final.cfg 0.5
#   python pruebasSueltas\ver_jugar.py modelos\mejor_a_adap_s1.pkl src\config_a_ram\config_a.cfg 1

import os
import pickle
import sys
import time

import neat

sys.path.insert(0, "src")  # para importar los módulos de src

from entorno import crear_entorno
from config_a_ram.agentes_ram import AgenteNEAT
from config_a_ram.percepcion_ram import leer_estado

MODELO = sys.argv[1] if len(sys.argv) > 1 else os.path.join("modelos", "agente_final.pkl")
CFG = sys.argv[2] if len(sys.argv) > 2 else os.path.join("src", "config_a_ram", "config_final.cfg")
VELOCIDAD = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0   # 1 = normal, 0.5 = lento, 2 = rápido
MAX_FRAMES = 4000
FPS = 60.0

# 1) Cargar la red
config = neat.Config(neat.DefaultGenome, neat.DefaultReproduction,
                     neat.DefaultSpeciesSet, neat.DefaultStagnation, CFG)
with open(MODELO, "rb") as f:
    genoma = pickle.load(f)
red = neat.nn.FeedForwardNetwork.create(genoma, config)
agente = AgenteNEAT(red, liberar_salto=True)   # el modelo final se entrenó con adaptador

# 2) Jugar mostrando la ventana
env = crear_entorno()
obs = env.reset()
ram = env.unwrapped.ram
x_max, frames, bandera = 0, 0, False
duracion_frame = 1.0 / (FPS * VELOCIDAD)
try:
    for frames in range(1, MAX_FRAMES + 1):
        t0 = time.perf_counter()
        accion = agente.act(obs, {"ram": ram})
        obs, recompensa, hecho, info = env.step(accion)
        x_max = max(x_max, leer_estado(ram)["x"])
        env.render()
        # Frenar para que se vea a velocidad humana (si ya va lento, no espera)
        resto = duracion_frame - (time.perf_counter() - t0)
        if resto > 0:
            time.sleep(resto)
        if info.get("flag_get"):
            bandera = True
        if hecho:
            break
finally:
    env.close()

print(f"x_max={x_max} | frames={frames} | bandera={bandera}")