# verificar_terreno.py
# Prueba desechable: dibuja en texto el mapa de bloques de la RAM.

import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

from entorno import crear_entorno
from config_a_ram.percepcion_ram import leer_estado
from config_a_ram.agentes_ram import AgenteRAMBasico


def bloque(ram, col, fila):
    """Valor del bloque en la columna absoluta col y fila 0-12."""
    pagina = (col // 16) % 2                                 # Solo hay 2 páginas en RAM
    return int(ram[0x0500 + pagina * 208 + fila * 16 + col % 16])


def dibujar(ram, estado, y_pantalla):
    col_m = estado["x"] // 16                                # Columna de Mario
    fila_m = (y_pantalla - 32) // 16                         # Fila de Mario (a verificar)
    cols_en = [e["x"] // 16 for e in estado["enemigos"]]
    for fila in range(13):
        linea = ""
        for col in range(col_m - 3, col_m + 14):             # 3 atrás, 13 adelante
            if col == col_m and fila == fila_m:
                linea += "M"
            elif col in cols_en and fila == 10:              # Enemigos: fila aproximada
                linea += "E"
            else:
                linea += "#" if bloque(ram, col, fila) != 0 else "."
        print(linea)


env = crear_entorno()
env.reset()
agente = AgenteRAMBasico(dist_salto=60)
info = {"ram": env.unwrapped.ram}
obs = None
try:
    for frame in range(1, 201):
        accion = agente.act(obs, info)
        obs, reward, done, info = env.step(accion)
        info["ram"] = env.unwrapped.ram
        if frame in (40, 120, 200):
            ram = env.unwrapped.ram
            print("\nframe", frame, "| x_pos", info["x_pos"])
            dibujar(ram, leer_estado(ram), int(ram[0x03B8]))
        if done:
            print("done en el frame", frame)
            break
finally:
    env.close()