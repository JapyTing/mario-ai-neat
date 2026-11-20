# prueba_agente_evaluador.py - Simula al evaluador con la clase AgenteMario.
# Uso (desde la raíz):  python src\prueba_agente_evaluador.py [env|info]
#   env  = el agente recibe el entorno y lee env.unwrapped.ram
#   info = el evaluador pasa la RAM en info["ram"]

import sys

from entorno import crear_entorno
from agente_evaluador import AgenteMario

MODO = sys.argv[1] if len(sys.argv) > 1 else "env"

env = crear_entorno()
agente = AgenteMario(env=env if MODO == "env" else None)
obs = env.reset()
agente.reset()
frames, x_max, bandera = 0, 0, False
for frames in range(1, 4001):
    info_ram = {"ram": env.unwrapped.ram} if MODO == "info" else None
    accion = agente.step(obs, info_ram)
    obs, _, hecho, info = env.step(accion)
    x_max = max(x_max, info.get("x_pos", 0))
    if info.get("flag_get"):
        bandera = True
        break
    if hecho:
        break
agente.close()
env.close()
print(f"modo={MODO} | frames={frames} | x_max={x_max} | bandera={bandera}")