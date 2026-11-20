# evolucion.py - Genera la carpeta evolucion/ con una etapa por cada avance del proyecto.
# Uso (desde la raíz): python src\evolucion.py
# Salida: evolucion/gifs/*.gif, evolucion/resumen.csv, evolucion/trayectorias.png, evolucion/LEEME.md

import csv
import os
import pickle

import matplotlib
matplotlib.use("Agg")                      # Sin ventana, solo guardar la imagen
import matplotlib.pyplot as plt
import neat
from PIL import Image

from entorno import crear_entorno
from config_a_ram.agentes_ram import AgenteNEAT, ReglaPeriodica
from config_a_ram.percepcion_ram import leer_estado

CARPETA_CFG = os.path.join(os.path.dirname(__file__), "config_a_ram")
SALIDA = "evolucion"
CADA = 3                  # Un cuadro de cada 3 para el GIF (sube a 4 si pesa mucho)
MAX_FRAMES = 3000
FRAMES_ESTANCADO = 120    # Mismo criterio que evaluar.py

# (id, nombre corto, descripción, modelo .pkl o None, cfg, adaptador de salto)
ETAPAS = [
    ("0", "regla_sin_ia", "Línea base interna: regla periódica de botones (sin IA)", None, None, False),
    ("1", "neat_A_base", "NEAT config A (población 50, fitness = x_max), sin adaptador",
     "mejor_a_s3.pkl", "config_a.cfg", False),
    ("2", "neat_B0_fitness_velocidad", "NEAT config B0 (población 100, fitness premia velocidad), sin adaptador",
     "mejor_b0_s3.pkl", "config_b0.cfg", False),
    ("3", "adaptador_salto_A", "El modelo A de la etapa 1 usando el adaptador de salto (suelta A si está atascado)",
     "mejor_a_s3.pkl", "config_a.cfg", True),
    ("4", "entrenado_con_adaptador", "B0 entrenado con el adaptador activo",
     "mejor_b0_adap_s3.pkl", "config_b0.cfg", True),
    ("5", "terreno_v2_A", "Terreno v2 (12 entradas): distancia al hueco y altura del escalón, config A",
     "mejor_a_v2_adap_s1.pkl", "config_a_v2.cfg", True),
    ("6", "terreno_v2_B2", "Terreno v2 con config B2 (umbral de especiación 2.0)",
     "mejor_b2_v2_adap_s1.pkl", "config_b2_v2.cfg", True),
    ("7", "mas_semillas", "Más semillas y 60 generaciones: mejor corrida (semilla 4)",
     "mejor_b2_v2_adap_s4.pkl", "config_b2_v2.cfg", True),
    ("8", "agente_final", "Agente final: afinación desde el mejor genoma",
     "agente_final.pkl", "config_b2_v2.cfg", True),
]


def crear_agente(modelo, cfg, adaptador):
    if modelo is None:
        return ReglaPeriodica()
    ruta = os.path.join("modelos", modelo)
    if not os.path.exists(ruta):
        return None
    config = neat.Config(neat.DefaultGenome, neat.DefaultReproduction,
                         neat.DefaultSpeciesSet, neat.DefaultStagnation,
                         os.path.join(CARPETA_CFG, cfg))
    with open(ruta, "rb") as f:
        genoma = pickle.load(f)
    return AgenteNEAT(neat.nn.FeedForwardNetwork.create(genoma, config), liberar_salto=adaptador)


def jugar(env, agente):
    """Un episodio. Devuelve x por frame, cuadros para el GIF, bandera y motivo de fin."""
    obs = env.reset()
    ram = env.unwrapped.ram
    agente.reset()
    xs, cuadros, bandera, motivo = [], [], False, "limite"
    sin_avance, x_prev = 0, -1
    for f in range(MAX_FRAMES):
        accion = agente.act(obs, {"ram": ram})
        obs, _, hecho, info = env.step(accion)
        x = leer_estado(ram)["x"]
        xs.append(x)
        if f % CADA == 0:
            cuadros.append(Image.fromarray(obs))
        sin_avance = sin_avance + 1 if x <= x_prev else 0
        x_prev = max(x_prev, x)
        if info.get("flag_get"):
            bandera, motivo = True, "bandera"
            break
        if hecho:
            motivo = "muerte"
            break
        if sin_avance >= FRAMES_ESTANCADO:
            motivo = "estancado"
            break
    return xs, cuadros, bandera, motivo


if __name__ == "__main__":
    os.makedirs(os.path.join(SALIDA, "gifs"), exist_ok=True)
    env = crear_entorno()
    filas, trayectorias = [], []
    try:
        for id_, nombre, desc, modelo, cfg, adap in ETAPAS:
            agente = crear_agente(modelo, cfg, adap)
            if agente is None:
                print(f"Etapa {id_}: falta modelos\\{modelo}, se omite")
                continue
            xs, cuadros, bandera, motivo = jugar(env, agente)
            ruta_gif = os.path.join(SALIDA, "gifs", f"etapa_{id_}_{nombre}.gif")
            cuadros[0].save(ruta_gif, save_all=True, append_images=cuadros[1:],
                            duration=int(1000 / 60 * CADA), loop=0, optimize=True)
            fila = [id_, nombre, modelo or "(sin modelo)", adap, max(xs), len(xs), bandera, motivo, desc]
            filas.append(fila)
            trayectorias.append((f"{id_}. {nombre}", xs))
            print(fila[:8])
    finally:
        env.close()

    # Tabla resumen
    with open(os.path.join(SALIDA, "resumen.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["etapa", "nombre", "modelo", "adaptador", "x_max", "frames", "bandera", "motivo", "descripcion"])
        w.writerows(filas)

    # Gráfica: posición x en el tiempo, de la etapa más antigua (clara) a la más reciente (oscura)
    plt.figure(figsize=(10, 6))
    colores = plt.cm.viridis([i / max(len(trayectorias) - 1, 1) for i in range(len(trayectorias))])
    for (etiqueta, xs), color in zip(trayectorias, colores):
        plt.plot(range(len(xs)), xs, label=etiqueta, color=color, linewidth=1.8)
    plt.axhline(3161, color="gray", linestyle="--", linewidth=1)
    plt.text(5, 3180, "bandera (x=3161)", color="gray", fontsize=9)
    plt.xlabel("frames")
    plt.ylabel("posición x de Mario")
    plt.title("Evolución del agente por etapas")
    plt.legend(fontsize=8, loc="lower right")
    plt.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(os.path.join(SALIDA, "trayectorias.png"), dpi=150)

    # Texto para tus compañeros
    with open(os.path.join(SALIDA, "LEEME.md"), "w", encoding="utf-8") as f:
        f.write("# Evolución del agente (Mario 1-1)\n\n")
        f.write("Cada etapa es el mejor modelo de esa fase, ejecutado con el emulador determinista.\n\n")
        f.write("| Etapa | Nombre | x_max | Frames | Bandera | Motivo | Descripción |\n|---|---|---|---|---|---|---|\n")
        for fila in filas:
            f.write(f"| {fila[0]} | {fila[1]} | {fila[4]} | {fila[5]} | {fila[6]} | {fila[7]} | {fila[8]} |\n")
        f.write("\nArchivos: `gifs/` (un GIF por etapa), `trayectorias.png`, `resumen.csv`.\n")
    print("\nListo: carpeta", SALIDA)