# verificar_percepcion.py
# Prueba desechable: leer_estado con RAM falsa y con el emulador real.

import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

import numpy as np                                           # Para crear una RAM falsa

from entorno import crear_entorno
from config_a_ram.percepcion_ram import leer_estado

# Parte 1: RAM falsa con valores conocidos
ram = np.zeros(2048, dtype=np.uint8)
ram[0x6D], ram[0x86] = 1, 44                                 # x = 1*256 + 44 = 300
ram[0x03B8] = 176                                            # y = 255 - 176 = 79
ram[0x1D] = 0                                                # En el suelo
ram[0x0F + 2] = 1                                            # Enemigo activo en el espacio 2
ram[0x16 + 2] = 6                                            # Tipo 6
ram[0x6E + 2], ram[0x87 + 2] = 1, 100                        # x enemigo = 356
ram[0xCF + 2] = 184

e = leer_estado(ram)
assert e["x"] == 300 and e["y"] == 79 and e["en_suelo"] is True, e
assert len(e["enemigos"]) == 1 and e["enemigos"][0]["distancia"] == 56, e
print("RAM falsa: OK")

# Parte 2: emulador real
env = crear_entorno()
env.reset()
try:
    for frame in range(1, 111):
        obs, reward, done, info = env.step(3)                # Correr
        e = leer_estado(env.unwrapped.ram)
        assert e["x"] == info["x_pos"], (frame, e["x"], info["x_pos"])
        assert e["y"] == info["y_pos"], (frame, e["y"], info["y_pos"])
        if frame % 10 == 0:
            print("frame", frame, e)
        if done:
            print("done en el frame", frame)
            break
    print("Emulador real: OK")
finally:
    env.close()