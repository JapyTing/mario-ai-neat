# metricas.py
# Guarda las métricas de cada episodio en un CSV.

import csv                                                   # Escribir CSV
import os                                                    # Crear carpeta
from datetime import datetime                                # Nombre con fecha y hora

COLUMNAS = ["episodio", "frames", "time_juego", "x_max",
            "recompensa", "bandera", "motivo", "frames_quieto"]


class RegistroCSV:
    def __init__(self, prefijo="regla", carpeta="logs"):
        os.makedirs(carpeta, exist_ok=True)                  # Crea la carpeta si no existe
        marca = datetime.now().strftime("%Y%m%d_%H%M%S")     # Fecha y hora
        self.ruta = os.path.join(carpeta, prefijo + "_" + marca + ".csv")
        self.archivo = open(self.ruta, "w", newline="")      # newline="" evita filas vacías
        self.escritor = csv.DictWriter(self.archivo, fieldnames=COLUMNAS)
        self.escritor.writeheader()                          # Fila de nombres de columnas

    def escribir(self, fila):
        self.escritor.writerow(fila)                         # Una fila por episodio
        self.archivo.flush()                                 # Guarda ya, por si se corta

    def cerrar(self):
        self.archivo.close()                                 # Cierra el archivo