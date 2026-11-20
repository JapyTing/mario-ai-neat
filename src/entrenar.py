# entrenar.py
# Entrena NEAT (Configuración A, B0, B, B2, A_V2 o B2_V2). Deja un CSV por generación y guarda el mejor genoma.
# Uso (desde la raíz):  python src\entrenar.py [config] [semilla] [generaciones] [adaptador] [afinar]
#   afinar = arranca la población desde modelos\agente_final.pkl (mutaciones del agente final)

import csv
import importlib.metadata
import os
import pickle
import platform
import random
import statistics
import sys
import time

import neat

from entorno import crear_entorno
from evaluar import correr_episodio
from config_a_ram.agentes_ram import AgenteNEAT
from config_a_ram.fitness import fitness_a, fitness_b

# Cada configuración = su archivo .cfg + su función de aptitud
CONFIGS = {"a": ("config_a.cfg", fitness_a),
           "b0": ("config_b0.cfg", fitness_b),
           "b": ("config_b.cfg", fitness_b),
           "b2": ("config_b2.cfg", fitness_b),
           "a_v2": ("config_a_v2.cfg", fitness_a),      # A con 12 entradas (terreno v2)
           "b2_v2": ("config_b2_v2.cfg", fitness_b)}    # B2 con 12 entradas (terreno v2)

CONFIG = sys.argv[1].lower() if len(sys.argv) > 1 else "a"
SEMILLA = int(sys.argv[2]) if len(sys.argv) > 2 else 1       # Para repetir la corrida
GENERACIONES = int(sys.argv[3]) if len(sys.argv) > 3 else 20
ADAPTADOR = len(sys.argv) > 4 and sys.argv[4].lower() == "adaptador"
AFINAR = len(sys.argv) > 5 and sys.argv[5].lower() == "afinar"
RUTA_BASE = os.path.join("modelos", "agente_final.pkl")      # Genoma de partida al afinar
ARCHIVO_CFG, FITNESS = CONFIGS[CONFIG]
ETIQUETA = CONFIG + ("_afin" if AFINAR else "") + ("_adap" if ADAPTADOR else "")  # No pisar corridas anteriores
RUTA_CFG = os.path.join(os.path.dirname(__file__), "config_a_ram", ARCHIVO_CFG)
RUTA_CSV = os.path.join("logs", f"entrenamiento_{ETIQUETA}_s{SEMILLA}.csv")
RUTA_MODELO = os.path.join("modelos", f"mejor_{ETIQUETA}_s{SEMILLA}.pkl")
RUTA_INFO = os.path.join("logs", f"info_{ETIQUETA}_s{SEMILLA}.txt")

env = crear_entorno()                                        # Un solo emulador, reutilizado
resultados = {}                                              # id del genoma -> resultado del episodio


def evaluar_genomas(genomas, config):
    for clave, g in genomas:
        red = neat.nn.FeedForwardNetwork.create(g, config)
        r = correr_episodio(env, AgenteNEAT(red, liberar_salto=ADAPTADOR))
        g.fitness = FITNESS(r)                               # fitness_a o fitness_b
        resultados[clave] = r                                # Para registrar x_max, motivo, etc.


def poblacion_desde_genoma(pob, config, ruta):
    """Reemplaza la población inicial por copias del genoma guardado (la primera exacta,
    las demás mutadas una vez) y vuelve a agruparlas en especies."""
    with open(ruta, "rb") as f:
        base = pickle.load(f)
    for i, (clave, g) in enumerate(pob.population.items()):
        g.connections = {}                                   # Vaciar lo que traía el genoma nuevo
        g.nodes = {}
        g.configure_crossover(base, base, config.genome_config)   # Copiar genes del base
        if i > 0:                                            # El primero queda idéntico al base
            g.mutate(config.genome_config)
    pob.species.speciate(config, pob.population, pob.generation)


class RegistroGeneracion(neat.reporting.BaseReporter):
    """Al terminar cada generación: escribe una fila en el CSV y guarda el mejor si mejoró."""

    def __init__(self, ruta):
        self.ruta = ruta
        self.inicio = time.time()
        self.generacion = 0
        self.mejor_historico = None
        with open(ruta, "w", newline="") as f:
            csv.writer(f).writerow(["generacion", "mejor", "medio", "x_max",
                                    "frames", "motivo", "segundos"])

    def post_evaluate(self, config, population, species, best_genome):
        fits = [g.fitness for g in population.values()]
        r = resultados[best_genome.key]                      # Episodio del mejor de esta generación
        with open(self.ruta, "a", newline="") as f:
            csv.writer(f).writerow([self.generacion, round(best_genome.fitness, 2),
                                    round(statistics.mean(fits), 2), r["x_max"],
                                    r["frames"], r["motivo"],
                                    round(time.time() - self.inicio, 1)])
        if self.mejor_historico is None or best_genome.fitness > self.mejor_historico:
            self.mejor_historico = best_genome.fitness
            with open(RUTA_MODELO, "wb") as f:               # Se guarda ya, por si se corta
                pickle.dump(best_genome, f)
        self.generacion += 1


if __name__ == "__main__":
    os.makedirs("logs", exist_ok=True)
    os.makedirs("modelos", exist_ok=True)
    random.seed(SEMILLA)                                     # neat-python usa random
    config = neat.Config(neat.DefaultGenome, neat.DefaultReproduction,
                         neat.DefaultSpeciesSet, neat.DefaultStagnation, RUTA_CFG)
    pob = neat.Population(config)
    if AFINAR:
        poblacion_desde_genoma(pob, config, RUTA_BASE)
        print("Población iniciada desde", RUTA_BASE)
    pob.add_reporter(neat.StdOutReporter(True))
    pob.add_reporter(RegistroGeneracion(RUTA_CSV))
    t0 = time.time()
    error = None
    try:
        mejor = pob.run(evaluar_genomas, GENERACIONES)
    except RuntimeError as e:                                # Ej.: error interno de neat con muchas especies
        error = str(e)
        mejor = pob.best_genome
        print("ERROR de neat:", error)
    finally:
        env.close()
    total = time.time() - t0
    with open(RUTA_INFO, "w") as f:
        f.write(f"configuracion: {CONFIG}\nadaptador_salto: {ADAPTADOR}\n"
                f"afinado_desde: {RUTA_BASE if AFINAR else 'no (desde cero)'}\n"
                f"semilla: {SEMILLA}\ngeneraciones_pedidas: {GENERACIONES}\n"
                f"terminacion: {'ERROR - ' + error if error else 'completa'}\n"
                f"poblacion: {config.pop_size}\ntiempo_total_s: {total:.1f}\n"
                f"python: {platform.python_version()}\n"
                f"neat-python: {importlib.metadata.version('neat-python')}\n"
                f"so: {platform.platform()}\ncpu: {platform.processor()}\n")
    if mejor is not None:
        print("Mejor fitness:", mejor.fitness, "| modelo:", RUTA_MODELO, f"| {total:.0f} s")