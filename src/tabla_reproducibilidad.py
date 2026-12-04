# tabla_reproducibilidad.py - Arma la tabla de reproducibilidad y conteo de episodios a partir de logs/.
# Una fila por corrida de entrenamiento: configuración, semilla, generaciones, población,
# episodios (generaciones completadas x población), tiempo y terminación.
# Los resultados de cada modelo (x_max, frames, bandera) están en logs/resultados_comparativa_*.csv.
# Uso (desde la raíz):  python src\tabla_reproducibilidad.py
# Salidas: logs/tabla_reproducibilidad.csv y logs/tabla_reproducibilidad.md

import csv
import glob
import os
import re

LOGS = "logs"
SALIDA_CSV = os.path.join(LOGS, "tabla_reproducibilidad.csv")
SALIDA_MD = os.path.join(LOGS, "tabla_reproducibilidad.md")

# Orden de presentación de las configuraciones (igual que en el reporte)
ORDEN = ["a", "b0", "b", "b2", "a_v2", "b2_v2", "b2_v2_afin"]
ENTRADAS = {"a": 10, "b0": 10, "b": 10, "b2": 10, "a_v2": 12, "b2_v2": 12, "b2_v2_afin": 12}
FITNESS = {"a": "A", "a_v2": "A"}  # Las demás usan la aptitud B


def leer_info(ruta):
    datos = {}
    with open(ruta, encoding="utf-8") as f:
        for linea in f:
            if ":" in linea:
                clave, valor = linea.split(":", 1)
                datos[clave.strip()] = valor.strip()
    return datos


def leer_entrenamiento(ruta):
    """Devuelve (generaciones completadas, última fila) del CSV por generación."""
    with open(ruta, encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    return len(filas), (filas[-1] if filas else {})


def leer_pob_cfg(base):
    ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config_a_ram", f"config_{base}.cfg")
    with open(ruta, encoding="utf-8") as f:
        return int(re.search(r"pop_size\s*=\s*(\d+)", f.read()).group(1))


def main():
    filas = []
    for ruta_info in glob.glob(os.path.join(LOGS, "info_*.txt")):
        etiqueta = os.path.basename(ruta_info)[len("info_"):-len(".txt")]   # p. ej. b2_v2_afin_adap_s1
        m = re.match(r"(.+?)(_afin)?(_adap)?_s(\d+)$", etiqueta)
        base, afin, adap, semilla = m.group(1), bool(m.group(2)), bool(m.group(3)), int(m.group(4))
        config = base + ("_afin" if afin else "")
        info = leer_info(ruta_info)
        ruta_csv = os.path.join(LOGS, f"entrenamiento_{etiqueta}.csv")
        gens, ultima = leer_entrenamiento(ruta_csv) if os.path.exists(ruta_csv) else (0, {})
        pob = int(info["poblacion"])
        pedidas = int(info.get("generaciones_pedidas", info.get("generaciones", 0)))
        terminacion = info.get("terminacion", "completa" if gens == pedidas else "sin registro")
        if terminacion.startswith("ERROR"):
            terminacion = "error neat (especiación)"
        filas.append({
            "config": config,
            "entradas": ENTRADAS.get(config, ""),
            "aptitud": FITNESS.get(base, "B"),
            "adaptador": "sí" if adap else "no",
            "semilla": semilla,
            "poblacion": pob,
            "generaciones_pedidas": pedidas,
            "generaciones_completadas": gens,
            "episodios": gens * pob,
            "tiempo_min": round(float(info["tiempo_total_s"]) / 60, 1),
            "terminacion": terminacion,
        })

    # Corridas que tienen CSV de entrenamiento pero no info_*.txt (se interrumpieron antes de escribirlo)
    con_info = {os.path.basename(p)[len("info_"):-len(".txt")] for p in glob.glob(os.path.join(LOGS, "info_*.txt"))}
    for ruta_csv in glob.glob(os.path.join(LOGS, "entrenamiento_*.csv")):
        etiqueta = os.path.basename(ruta_csv)[len("entrenamiento_"):-len(".csv")]
        if etiqueta in con_info:
            continue
        m = re.match(r"(.+?)(_afin)?(_adap)?_s(\d+)$", etiqueta)
        base, afin, adap, semilla = m.group(1), bool(m.group(2)), bool(m.group(3)), int(m.group(4))
        gens, ultima = leer_entrenamiento(ruta_csv)
        pob = leer_pob_cfg(base)
        filas.append({
            "config": base + ("_afin" if afin else ""), "entradas": ENTRADAS.get(base, ""),
            "aptitud": FITNESS.get(base, "B"), "adaptador": "sí" if adap else "no", "semilla": semilla,
            "poblacion": pob, "generaciones_pedidas": 40, "generaciones_completadas": gens,
            "episodios": gens * pob, "tiempo_min": round(float(ultima.get("segundos", 0)) / 60, 1),
            "terminacion": "interrumpida (sin info_*.txt)",
        })

    filas.sort(key=lambda r: (ORDEN.index(r["config"]) if r["config"] in ORDEN else 99,
                              r["adaptador"], r["semilla"]))
    columnas = list(filas[0].keys())

    with open(SALIDA_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=columnas)
        w.writeheader()
        w.writerows(filas)

    total_ep = sum(r["episodios"] for r in filas)
    total_min = sum(r["tiempo_min"] for r in filas)
    with open(SALIDA_MD, "w", encoding="utf-8") as f:
        f.write("| " + " | ".join(columnas) + " |\n")
        f.write("|" + "---|" * len(columnas) + "\n")
        for r in filas:
            f.write("| " + " | ".join(str(r[c]) for c in columnas) + " |\n")
        f.write(f"\n**Total:** {len(filas)} corridas, {total_ep:,} episodios, {total_min / 60:.1f} h de CPU.\n")

    print(f"{len(filas)} corridas · {total_ep:,} episodios · {total_min / 60:.1f} h")
    print("Guardado en", SALIDA_CSV, "y", SALIDA_MD)


if __name__ == "__main__":
    main()
