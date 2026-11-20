# Prueba desechable: ¿leer_terreno ve el primer tubo?
import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

from entorno import crear_entorno
from config_a_ram.percepcion_ram import leer_terreno
from config_a_ram.agentes_ram import AgenteRAMBasico

env = crear_entorno()
env.reset()
agente = AgenteRAMBasico(dist_salto=60)
info = {"ram": env.unwrapped.ram}
obs = None
anterior = None
try:
    for frame in range(1, 301):
        accion = agente.act(obs, info)
        obs, reward, done, info = env.step(accion)
        info["ram"] = env.unwrapped.ram
        terreno = leer_terreno(env.unwrapped.ram)
        if terreno != anterior:                    # Solo imprime si cambia
            print("frame", frame, "| x_pos", info["x_pos"], "| terreno", terreno)
            anterior = terreno
        if done:
            print("done en el frame", frame)
            break
finally:
    env.close()