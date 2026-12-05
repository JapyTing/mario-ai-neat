# graficar.py - Figuras y tablas del reporte, generadas SOLO con los datos de logs/ y src/config_a_ram/.
# Uso (desde la raíz):  python src\graficar.py
# Salida: figuras/fig1..fig6 (PNG), figuras/tabla_configuraciones.md, figuras/tabla_fallos.md
# La figura 7 (trayectorias x vs frame) es evolucion/trayectorias.png: necesita el emulador y la genera src/evolucion.py.

import csv
import glob
import os
import re
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

LOGS = "logs"
CFG = os.path.join("src", "config_a_ram")
SALIDA = "figuras"
BANDERA = 3161
COMPARATIVA = os.path.join(LOGS, "resultados_comparativa_entrenado_v2_sem1a6.csv")

# Colores fijos por configuración (paleta categórica validada; el color sigue a la config, nunca al orden)
CONFIGS = ["a", "b0", "b", "b2", "a_v2", "b2_v2"]
COLOR = {"a": "#257de0", "b0": "#f47230", "b": "#00b894", "b2": "#f2a600", "a_v2": "#ee7fac", "b2_v2": "#008a17"}
NOMBRE = {"a": "a (v1, pob. 50, apt. A)", "b0": "b0 (v1, pob. 50, apt. B)", "b": "b (v1, pob. 100, umbral 1.0)",
          "b2": "b2 (v1, pob. 100, umbral 2.0)", "a_v2": "a_v2 (v2, pob. 50, apt. A)", "b2_v2": "b2_v2 (v2, pob. 100, apt. B)"}
TINTA, TINTA2, REJILLA = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": REJILLA, "axes.labelcolor": TINTA2, "axes.titlecolor": TINTA,
    "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "xtick.color": TINTA2, "ytick.color": TINTA2, "axes.grid": True, "grid.color": REJILLA,
    "grid.linewidth": 0.8, "axes.axisbelow": True, "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": False, "legend.fontsize": 8.5, "lines.linewidth": 2, "savefig.dpi": 200,
    "savefig.bbox": "tight", "figure.facecolor": "white",
})


# ---------- lectura de datos ----------

def leer_csv(ruta):
    with open(ruta, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def entrenamiento(etiqueta, semilla):
    """Filas por generación de logs/entrenamiento_<etiqueta>_s<semilla>.csv con tipos numéricos."""
    filas = leer_csv(os.path.join(LOGS, f"entrenamiento_{etiqueta}_s{semilla}.csv"))
    return [{"gen": int(r["generacion"]), "mejor": float(r["mejor"]), "medio": float(r["medio"]),
             "x_max": int(r["x_max"]), "frames": int(r["frames"]), "motivo": r["motivo"]} for r in filas]


def semillas(etiqueta):
    rutas = glob.glob(os.path.join(LOGS, f"entrenamiento_{etiqueta}_s*.csv"))
    return sorted(int(re.search(r"_s(\d+)\.csv$", r).group(1)) for r in rutas)


def comparativa(ruta=COMPARATIVA):
    return [{"config": r["config"], "semilla": int(r["semilla"]), "x_max": int(r["x_max"]),
             "frames": int(r["frames"]), "bandera": r["bandera"] == "True", "motivo": r["motivo"],
             "quieto": int(r["frames_quieto"])} for r in leer_csv(ruta)]


def linea_base_regla():
    """Resultado de la regla periódica sin IA (logs/regla_*.csv, la más reciente)."""
    ultima = sorted(glob.glob(os.path.join(LOGS, "regla_*.csv")))[-1]
    r = leer_csv(ultima)[0]
    return int(r["x_max"]), int(r["frames"])


def bandera_horizontal(ax, texto=True):
    ax.axhline(BANDERA, color=TINTA2, linestyle="--", linewidth=1)
    if texto:
        ax.text(ax.get_xlim()[0], BANDERA, " bandera (x = 3161)", color=TINTA2, fontsize=8, va="bottom")


def guardar(fig, nombre):
    ruta = os.path.join(SALIDA, nombre)
    fig.savefig(ruta)
    plt.close(fig)
    print("  ", ruta)


# ---------- figuras ----------

def fig1_aptitud_b2_v2():
    """Aptitud máxima y media por generación de b2_v2 (semillas 1 a 6)."""
    colores = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]  # una por semilla
    fig, (izq, der) = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    for s, c in zip(semillas("b2_v2_adap"), colores):
        d = entrenamiento("b2_v2_adap", s)
        gens = [r["gen"] for r in d]
        izq.plot(gens, [r["mejor"] for r in d], color=c, label=f"semilla {s}")
        der.plot(gens, [r["medio"] for r in d], color=c, label=f"semilla {s}")
        primera = next((r for r in d if r["motivo"] == "bandera"), None)
        if primera:  # Generación en la que el mejor genoma llega por primera vez a la bandera
            izq.plot(primera["gen"], primera["mejor"], "o", color=c, markersize=8,
                     markeredgecolor="white", markeredgewidth=1.5)
    izq.set_title("Aptitud máxima por generación")
    der.set_title("Aptitud media de la población")
    for ax in (izq, der):
        ax.set_xlabel("generación")
    izq.set_ylabel("aptitud B")
    izq.legend(loc="upper left")
    izq.text(0.99, 0.02, "● = primera generación que llega a la bandera", transform=izq.transAxes,
             ha="right", fontsize=8, color=TINTA2)
    fig.suptitle("Figura 1. Evolución de la aptitud en b2_v2 (población 100, 12 entradas)",
                 x=0.01, ha="left", fontsize=11, color=TINTA)
    guardar(fig, "fig1_aptitud_b2_v2.png")


def fig2_progreso_por_configuracion():
    """x_max del mejor genoma por generación: promedio de las semillas 1-3 y rango (min-max)."""
    fig, ax = plt.subplots(figsize=(10, 4.8))
    for cfg in ["a", "b0", "b2", "a_v2", "b2_v2"]:  # b se excluye: sus corridas con adaptador fallan antes de la gen 17
        corridas = [entrenamiento(f"{cfg}_adap", s) for s in (1, 2, 3)]
        n = min(len(c) for c in corridas)
        x = list(range(n))
        por_gen = [[c[g]["x_max"] for c in corridas] for g in x]
        ax.fill_between(x, [min(v) for v in por_gen], [max(v) for v in por_gen], color=COLOR[cfg], alpha=0.12, linewidth=0)
        ax.plot(x, [statistics.mean(v) for v in por_gen], color=COLOR[cfg], label=NOMBRE[cfg])
    ax.set_xlim(0, 39)
    ax.set_ylim(0, 3400)
    bandera_horizontal(ax)
    ax.set_xlabel("generación")
    ax.set_ylabel("x_max del mejor genoma")
    ax.set_title("Figura 2. Progreso horizontal por generación (promedio de semillas 1-3; banda = mínimo-máximo)")
    ax.legend(loc="lower right")
    ax.text(0.01, -0.2, "Todas con adaptador de salto, 40 generaciones. Se omite b: sus 3 corridas con adaptador "
            "terminan con un error interno de neat (generaciones 11-16).", transform=ax.transAxes, fontsize=8, color=TINTA2)
    guardar(fig, "fig2_progreso_por_configuracion.png")


def fig3_xmax_por_semilla():
    """Barras agrupadas: x_max alcanzado por cada configuración y semilla."""
    datos = comparativa()
    x_regla, _ = linea_base_regla()
    fig, ax = plt.subplots(figsize=(11, 4.6))
    ancho, pos, ticks, etiquetas = 0.8, 0, [], []
    for cfg in CONFIGS:
        filas = [r for r in datos if r["config"] == cfg]
        inicio = pos
        for r in filas:
            ax.bar(pos, r["x_max"], width=ancho, color=COLOR[cfg], edgecolor="white", linewidth=2)
            if r["bandera"]:
                ax.text(pos, r["x_max"] + 40, "⚑", ha="center", fontsize=9, color=TINTA)
            ax.text(pos, 60, f"s{r['semilla']}", ha="center", fontsize=7, color="white")
            pos += 1
        ticks.append((inicio + pos - 1) / 2)
        etiquetas.append(cfg)
        pos += 1  # espacio entre configuraciones
    ax.set_xticks(ticks, etiquetas)
    ax.grid(axis="x", visible=False)
    ax.axhline(BANDERA, color=TINTA2, linestyle="--", linewidth=1, label="bandera (x = 3161)")
    ax.axhline(x_regla, color="#ec4647", linestyle=":", linewidth=1.5, label=f"línea base: regla sin IA (x = {x_regla})")
    ax.legend(loc="upper left", ncol=2, bbox_to_anchor=(0, 1.0))
    ax.set_ylim(0, 3700)
    ax.set_ylabel("x_max")
    ax.set_title("Figura 3. Posición máxima por configuración y semilla (⚑ = llegó a la bandera)")
    guardar(fig, "fig3_xmax_por_semilla.png")


def fig4_tasa_exito():
    """Proporción de corridas que llegan a la bandera por configuración."""
    datos = comparativa()
    fig, ax = plt.subplots(figsize=(8, 4))
    for i, cfg in enumerate(CONFIGS):
        filas = [r for r in datos if r["config"] == cfg]
        ok = sum(r["bandera"] for r in filas)
        tasa = 100 * ok / len(filas)
        ax.bar(i, max(tasa, 0.6), width=0.6, color=COLOR[cfg], edgecolor="white", linewidth=2)
        ax.text(i, tasa + 2, f"{ok}/{len(filas)}  ({tasa:.0f} %)", ha="center", fontsize=9, color=TINTA)
    ax.axvline(3.5, color=TINTA2, linewidth=1)
    ax.text(1.5, 108, "terreno v1 (10 entradas)", ha="center", fontsize=9, color=TINTA2)
    ax.text(4.5, 108, "terreno v2 (12 entradas)", ha="center", fontsize=9, color=TINTA2)
    ax.set_xticks(range(len(CONFIGS)), CONFIGS)
    ax.grid(axis="x", visible=False)
    ax.set_ylim(0, 118)
    ax.set_ylabel("corridas que llegan a la bandera (%)")
    ax.set_title("Figura 4. Tasa de éxito por configuración")
    guardar(fig, "fig4_tasa_exito.png")


def fig5_frames_y_afinacion():
    """Izq.: frames hasta la bandera de las corridas exitosas. Der.: frames del mejor genoma durante la afinación."""
    datos = [r for r in comparativa() if r["bandera"]]
    afin = {s: entrenamiento("b2_v2_afin_adap", s) for s in semillas("b2_v2_afin_adap")}
    fig, (izq, der) = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw={"width_ratios": [1, 1.3]})

    etiquetas = []
    for i, r in enumerate(datos):
        izq.barh(i, r["frames"], height=0.6, color=COLOR[r["config"]], edgecolor="white", linewidth=2)
        izq.text(r["frames"] + 15, i, str(r["frames"]), va="center", fontsize=8.5, color=TINTA)
        etiquetas.append(f"{r['config']} s{r['semilla']}")
    final = min(min(r["frames"] for r in d) for d in afin.values())
    i = len(datos)
    izq.barh(i, final, height=0.6, color="#191919", edgecolor="white", linewidth=2)
    izq.text(final + 15, i, f"{final}", va="center", fontsize=8.5, color=TINTA, fontweight="bold")
    etiquetas.append("agente final")
    izq.set_yticks(range(len(etiquetas)), etiquetas)
    izq.invert_yaxis()
    izq.grid(axis="y", visible=False)
    izq.set_xlim(0, 2200)
    izq.set_xlabel("frames hasta la bandera (menos es mejor)")
    izq.set_title("Corridas que llegan a la bandera")

    colores = {1: "#257de0", 2: "#f47230", 3: "#00b894"}
    estilos = {1: "-", 2: "-", 3: (0, (4, 3))}  # s3 punteada: coincide con s2 en todas las generaciones
    for s, d in afin.items():
        der.plot([r["gen"] for r in d], [r["frames"] for r in d], color=colores.get(s, TINTA2),
                 linestyle=estilos.get(s, "-"), label=f"semilla {s}", drawstyle="steps-post")
    finales = {s: d[-1]["frames"] for s, d in afin.items()}
    iguales = [s for s, f in finales.items() if f == 1322]
    der.text(20, 1322.8, f"semillas {' y '.join(map(str, iguales))}: 1322 en todas las generaciones (sin mejora)",
             ha="center", va="bottom", fontsize=8.5, color=TINTA)
    der.text(20, 1313.8, "semilla 1: 1313 desde la generación 0 (una mutación del genoma de partida)",
             ha="center", va="bottom", fontsize=8.5, color=TINTA)
    der.set_ylim(1305, 1330)
    der.set_yticks(range(1305, 1331, 5))
    der.set_xlabel("generación de afinación")
    der.set_ylabel("frames del mejor genoma")
    der.set_title("Afinación desde b2_v2 s4 (1322 frames)")
    der.legend(loc="lower right")
    fig.suptitle("Figura 5. Tiempo de recorrido de las corridas exitosas y efecto de la afinación",
                 x=0.01, ha="left", fontsize=11, color=TINTA)
    fig.tight_layout()
    guardar(fig, "fig5_frames_y_afinacion.png")


def fig6_adaptador():
    """Efecto del adaptador de salto en las configuraciones v1."""
    grupos = [("entrenado sin adaptador", "resultados_comparativa.csv", "#9c9c9c"),
              ("mismo modelo + adaptador al evaluar", "resultados_comparativa_adaptador.csv", "#257de0"),
              ("entrenado con adaptador", "resultados_comparativa_entrenado_v1.csv", "#1757ac")]
    cfgs = ["a", "b0", "b"]
    fig, ax = plt.subplots(figsize=(9, 4.4))
    ancho = 0.26
    for j, (nombre, archivo, color) in enumerate(grupos):
        datos = comparativa(os.path.join(LOGS, archivo))
        for i, cfg in enumerate(cfgs):
            vals = [r["x_max"] for r in datos if r["config"] == cfg]
            x = i + (j - 1) * ancho
            ax.bar(x, statistics.mean(vals), width=ancho, color=color, edgecolor="white", linewidth=2,
                   label=nombre if i == 0 else None)
            ax.plot([x] * len(vals), vals, "o", color="white", markeredgecolor=TINTA, markersize=5, markeredgewidth=1)
    ax.set_xticks(range(len(cfgs)), cfgs)
    ax.grid(axis="x", visible=False)
    ax.set_ylim(0, 3000)
    ax.set_ylabel("x_max (barra = promedio; puntos = semillas 1-3)")
    ax.set_title("Figura 6. Efecto del adaptador de salto (terreno v1)")
    ax.legend(loc="upper right")
    guardar(fig, "fig6_adaptador.png")


# ---------- tablas ----------

def leer_cfg(cfg):
    with open(os.path.join(CFG, f"config_{cfg}.cfg"), encoding="utf-8") as f:
        texto = f.read()
    v = lambda clave: re.search(rf"^{clave}\s*=\s*(\S+)", texto, re.M).group(1)
    return {"pob": v("pop_size"), "entradas": v("num_inputs"), "umbral": v("compatibility_threshold"),
            "elitismo": v("elitism"), "estancamiento": v("max_stagnation"), "supervivencia": v("survival_threshold"),
            "conn_add": v("conn_add_prob"), "node_add": v("node_add_prob"), "peso_mut": v("weight_mutate_rate")}


def tabla_configuraciones():
    aptitud = {"a": "A", "a_v2": "A"}
    filas = ["| Config | Entradas | Población | Aptitud | Umbral de especiación |",
             "|---|---|---|---|---|"]
    for cfg in CONFIGS:
        c = leer_cfg(cfg)
        filas.append(f"| `{cfg}` | {c['entradas']} | {c['pob']} | {aptitud.get(cfg, 'B')} | {c['umbral']} |")
    c = leer_cfg("b2_v2")
    comunes = (f"Parámetros comunes a todas: activación tanh, red feedforward sin capas ocultas al inicio "
               f"(conexión completa 12→2 o 10→2), probabilidad de añadir conexión {c['conn_add']}, "
               f"de añadir nodo {c['node_add']}, tasa de mutación de pesos {c['peso_mut']}, "
               f"elitismo {c['elitismo']}, umbral de supervivencia {c['supervivencia']}, "
               f"estancamiento máximo {c['estancamiento']} generaciones.")
    with open(os.path.join(SALIDA, "tabla_configuraciones.md"), "w", encoding="utf-8") as f:
        f.write("**Tabla 1. Configuraciones evaluadas**\n\n" + "\n".join(filas) + "\n\n" + comunes + "\n")
    print("  ", os.path.join(SALIDA, "tabla_configuraciones.md"))


def tabla_fallos():
    """Corridas que no llegan a la bandera, agrupadas por zona del nivel donde terminan."""
    fallos = [r for r in comparativa() if not r["bandera"]]
    zonas = {}
    for r in fallos:
        zona = round(r["x_max"] / 50) * 50  # Agrupa posiciones casi iguales (p. ej. 2470-2474)
        zonas.setdefault(zona, []).append(r)
    filas = ["| x_max | Corridas | Causa | Configs (semilla) |", "|---|---|---|---|"]
    for zona in sorted(zonas):
        rs = zonas[zona]
        causas = ", ".join(sorted({r["motivo"] for r in rs}))
        quien = ", ".join(f"{r['config']} (s{r['semilla']})" for r in rs)
        xs = sorted(r["x_max"] for r in rs)
        rango = f"{xs[0]}" if xs[0] == xs[-1] else f"{xs[0]}-{xs[-1]}"
        filas.append(f"| {rango} | {len(rs)} | {causas} | {quien} |")
    total = len(comparativa())
    with open(os.path.join(SALIDA, "tabla_fallos.md"), "w", encoding="utf-8") as f:
        f.write("**Tabla 2. Dónde y por qué terminan las corridas que no llegan a la bandera**\n\n")
        f.write("\n".join(filas))
        f.write(f"\n\n{len(fallos)} de {total} corridas evaluadas no llegan a la bandera "
                f"(datos: `{os.path.basename(COMPARATIVA)}`). "
                "`muerte` = enemigo o abismo; `estancado` = sin avanzar 120 frames.\n")
    print("  ", os.path.join(SALIDA, "tabla_fallos.md"))


def main():
    os.makedirs(SALIDA, exist_ok=True)
    print("Generando en", SALIDA)
    fig1_aptitud_b2_v2()
    fig2_progreso_por_configuracion()
    fig3_xmax_por_semilla()
    fig4_tasa_exito()
    fig5_frames_y_afinacion()
    fig6_adaptador()
    tabla_configuraciones()
    tabla_fallos()


if __name__ == "__main__":
    main()
