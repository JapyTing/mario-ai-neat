# verificar_ram_salto.py
# Prueba desechable: observa direcciones de RAM mientras Mario salta.

import os                                                    # Rutas de carpetas
import sys                                                   # Ruta de búsqueda de módulos

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

from entorno import crear_entorno                            # Nuestro entorno

env = crear_entorno()                                        # Mario 1-1
env.reset()                                                  # Inicia la partida

try:
    for frame in range(1, 91):                               # 90 frames
        accion = 4 if frame <= 30 else 3                     # 30 frames saltando, luego corre
        obs, reward, done, info = env.step(accion)           # Avanza 1 frame
        ram = env.unwrapped.ram                              # Memoria del juego
        if frame % 5 == 0:                                   # Cada 5 frames
            print("frame", frame,
                  "| y_pos:", info["y_pos"],
                  "| 0x03B8:", int(ram[0x03B8]),             # Candidata: altura
                  "| 0x001D:", int(ram[0x001D]),             # Candidata: estado de salto
                  "| 0x0057:", int(ram[0x0057]))             # Candidata: velocidad x
        if done:                                             # Si terminó, salimos
            break
finally:
    env.close()                                              # Cierra el emulador