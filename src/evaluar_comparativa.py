# evaluar_comparativa.py
# Evalúa el mejor genoma de cada configuración y semilla con las mismas métricas.
# Uso (desde la raíz):
#   python src\evaluar_comparativa.py              modelos originales, sin adaptador
#   python src\evaluar_comparativa.py adaptador    modelos originales, evaluados CON adaptador
#   python src\evaluar_comparativa.py entrenado    modelos entrenados CON adaptador (_adap)

import csv
import os
import pickle
import statistics
import sys

import neat

from entorno import crear_entorno
from evaluar import correr_episodio
from config_a_ram.agentes_ram import AgenteNEAT

CARPETA_CFG = os.path.join(os.path.dirname(__file__), "config_a_ram")
# configuración -> .cfg que define la estructura de la red (entradas y salidas)
CONFIGS = {"a": "config_a.cfg", "b0": "config_b0.cfg", "b": "config_b.cfg", "b2": "config_b2.cfg",
           "a_v2": "config_a_v2.cfg", "b2_v2": "config_b2_v2.cfg"}

SEMILLAS = [1, 2, 3, 4, 5, 6]

MODO = sys.argv[1].lower() if len(sys.argv) > 1 else "original"
if MODO not in ("original", "adaptador", "entrenado"):
    raise SystemExit("Modo no válido. Usa: (nada), adaptador o entrenado")
ADAPTADOR = MODO in ("adaptador", "entrenado")               # ¿Se usa el adaptador de salto?
ETIQUETA_MODELO = "_adap" if MODO == "entrenado" else ""     # Qué archivos .pkl cargar
SUFIJO_CSV = {"original": "", "adaptador": "_adaptador", "entrenado": "_entrenado"}[MODO]
RUTA_SALIDA = os.path.join("logs", f"resultados_comparativa{SUFIJO_CSV}.csv")


def evaluar(env, letra, semilla):
    ruta = os.path.join("modelos", f"mejor_{letra}{ETIQUETA_MODELO}_s{semilla}.pkl")
    if not os.path.exists(ruta):
        print("Falta", ruta)
        return None
    config = neat.Config(neat.DefaultGenome, neat.DefaultReproduction,
                         neat.DefaultSpeciesSet, neat.DefaultStagnation,
                         os.path.join(CARPETA_CFG, CONFIGS[letra]))
    with open(ruta, "rb") as f:
        genoma = pickle.load(f)
    red = neat.nn.FeedForwardNetwork.create(genoma, config)
    agente = AgenteNEAT(red, liberar_salto=ADAPTADOR)
    return correr_episodio(env, agente)                      # Un episodio (el emulador es determinista)


if __name__ == "__main__":
    print("Modo:", MODO, "| adaptador de salto:", "ACTIVADO" if ADAPTADOR else "desactivado")
    env = crear_entorno()
    filas = []
    try:
        for letra in CONFIGS:
            for s in SEMILLAS:
                r = evaluar(env, letra, s)
                if r is None:
                    continue
                filas.append([letra, s, r["x_max"], r["frames"], r["bandera"],
                              r["motivo"], r["frames_quieto"]])
                print(filas[-1])
    finally:
        env.close()
    with open(RUTA_SALIDA, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["config", "semilla", "x_max", "frames", "bandera", "motivo", "frames_quieto"])
        w.writerows(filas)
    print("\nResumen por configuración")
    for letra in CONFIGS:
        fs = [x for x in filas if x[0] == letra]
        if not fs:
            continue
        exito = sum(1 for x in fs if x[4])
        print(letra, "| x_max medio:", round(statistics.mean(x[2] for x in fs), 1),
              "| mejor:", max(x[2] for x in fs), "| éxito:", f"{exito}/{len(fs)}")