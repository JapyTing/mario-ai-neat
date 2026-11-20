# Prueba desechable: ¿vector_entrada entrega 10 valores?
import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

from entorno import crear_entorno
from config_a_ram.percepcion_ram import leer_estado, leer_terreno
from config_a_ram.agentes_ram import AgenteRAMBasico, vector_entrada

env = crear_entorno()
env.reset()
agente = AgenteRAMBasico(dist_salto=60)
info = {"ram": env.unwrapped.ram}
obs = None
try:
    for frame in range(1, 146):                              # Hasta el frame 145 (x=432)
        accion = agente.act(obs, info)
        obs, reward, done, info = env.step(accion)
        info["ram"] = env.unwrapped.ram
    ram = env.unwrapped.ram
    v = vector_entrada(leer_estado(ram), leer_terreno(ram))
    print("largo:", len(v))
    print([round(x, 2) for x in v])
finally:
    env.close()