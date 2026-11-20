# verificar_ram_enemigos.py
# Prueba desechable: busca enemigos en la RAM mientras Mario corre.

import os                                                    # Rutas de carpetas
import sys                                                   # Ruta de búsqueda de módulos

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

from entorno import crear_entorno                            # Nuestro entorno

env = crear_entorno()                                        # Mario 1-1
env.reset()                                                  # Inicia la partida

try:
    for frame in range(1, 161):                              # Hasta 160 frames
        obs, reward, done, info = env.step(3)                # Acción 3: correr
        ram = env.unwrapped.ram                              # Memoria del juego
        x_mario = int(ram[0x6D]) * 256 + int(ram[0x86])      # x verificada de Mario

        if frame % 5 == 0:                                   # Cada 5 frames
            for i in range(5):                               # 5 espacios de enemigos
                activo = int(ram[0x0F + i])                  # Candidata: bandera
                if activo != 0:                              # Solo los que existen
                    tipo = int(ram[0x16 + i])                # Candidata: tipo
                    x_en = int(ram[0x6E + i]) * 256 + int(ram[0x87 + i])  # Candidata: x
                    y_en = int(ram[0xCF + i])                # Candidata: y
                    print("frame", frame, "| espacio", i,
                          "| tipo", tipo, "| x_en", x_en,
                          "| y_en", y_en, "| x_mario", x_mario,
                          "| distancia", x_en - x_mario)
        if done:                                             # Si terminó, salimos
            print("done en el frame", frame, "| x_mario", x_mario)
            break
finally:
    env.close()                                              # Cierra el emulador