# verificar_ram.py
# Prueba desechable: lee la RAM y compara la posición x con info["x_pos"].

import os                                                    # Rutas de carpetas
import sys                                                   # Ruta de búsqueda de módulos

# Agrega la carpeta src a la ruta de imports (pruebasSueltas no la ve sola)
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

from entorno import crear_entorno                            # Nuestro entorno

env = crear_entorno()                                        # Mario 1-1
env.reset()                                                  # Inicia la partida

ram = env.unwrapped.ram                                      # Memoria del juego
print("Tipo:", type(ram))                                    # Esperado: numpy.ndarray
print("Tamaño:", ram.shape, "| dtype:", ram.dtype)           # Esperado: (2048,) uint8

try:
    for frame in range(1, 101):                              # 100 frames
        obs, reward, done, info = env.step(3)                # Acción 3: correr
        ram = env.unwrapped.ram                              # Se relee cada frame
        x_ram = int(ram[0x6D]) * 256 + int(ram[0x86])        # Página * 256 + posición
        if frame % 20 == 0:                                  # Cada 20 frames
            print("frame", frame,
                  "| x_pos (info):", info["x_pos"],
                  "| x (RAM):", x_ram)
        if done:                                             # Si terminó, salimos
            break
finally:
    env.close()                                              # Cierra el emulador