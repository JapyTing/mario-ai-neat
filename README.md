# Agente NEAT para Super Mario Bros. 1-1 (Mario AI Challenge)

Agente autónomo que completa el Mundo 1-1 de Super Mario Bros. (NES) leyendo **solo la RAM del emulador**
y decidiendo con una red neuronal evolucionada con **NEAT** (neuroevolución).

**Equipo:** Arteaga Castillo Luis Angel · Rodríguez Gaytán Mauricio · Rodríguez Zamora Yahir · Trejo Ganzo Christopher Karol

**Curso:** Inteligencia Artificial, grupo 1959 · Facultad de Estudios Superiores Aragón, UNAM

## Resultado final

| Métrica | Valor |
|---|---|
| Frames hasta la bandera | **1313** |
| Posición x alcanzada | 3161 (bandera) |
| Éxito | Sí (pesos congelados: la red decide en cada frame según la RAM; emulador determinista) |

Agente final: `modelos/agente_final.pkl` con la configuración `src/config_a_ram/config_final.cfg`.

## Instalación (Windows, Python 3.10)

```
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Todos los comandos se ejecutan **desde la raíz del proyecto**.

## Uso rápido

| Qué hacer | Comando |
|---|---|
| Ver jugar al agente final (ventana) | `python pruebasSueltas\ver_jugar.py` |
| Probar la interfaz del evaluador | `python src\prueba_agente_evaluador.py env` |
| Evaluar todos los modelos entrenados | `python src\evaluar_comparativa.py entrenado` |
| Generar la carpeta de evolución (GIF y gráfica) | `python src\evolucion.py` |
| Generar la tabla de reproducibilidad | `python src\tabla_reproducibilidad.py` |
| Generar las figuras y tablas del reporte | `python src\graficar.py` |
| Abrir el notebook de experimentación | `jupyter notebook notebooks\experimentacion.ipynb` |
| Entrenar una configuración | `python src\entrenar.py b2_v2 1 40 adaptador` |
| Afinar desde el agente final | `python src\entrenar.py b2_v2 1 40 adaptador afinar` |

Argumentos de `entrenar.py`: `[config] [semilla] [generaciones] [adaptador] [afinar]`.
Configuraciones: `a`, `b0`, `b`, `b2`, `a_v2`, `b2_v2`.

## Interfaz del evaluador

`src/agente_evaluador.py` define `AgenteMario` con `reset()`, `step(obs)` y `close()`.
Solo **lee** la RAM; la busca en `info["ram"]`, en `obs`, o en `env.unwrapped.ram`. Los pesos de la red están congelados (no hay aprendizaje en la evaluación), pero la acción se decide en cada frame a partir del estado observado: no se reproduce una secuencia de botones.

## Cómo funciona el agente

- **Estado (12 entradas, de la RAM):** velocidad, suelo/aire, distancia y altura de los 2 enemigos más cercanos, 3 sensores de obstáculo, sensor de hueco cercano, distancia al próximo hueco (hasta 6 columnas) y altura del escalón de enfrente.
- **Salidas (2):** correr y saltar, que se convierten en las acciones 1 (derecha), 2 (derecha + A), 3 (derecha + B) y 4 (derecha + A + B).
- **Adaptador de salto:** si Mario lleva 5 frames sin avanzar, está en el suelo y mantiene A pulsada, se suelta A durante ese frame. Depende del estado leído, no reproduce secuencias de botones.
- **NEAT:** red feedforward evolucionada. Función de aptitud A: `x_max`. Función de aptitud B: `x_max` + bonus por bandera (`1000 + 2·(3000 − frames)`) + `100·x_max/frames` − `0.5·frames_quieto`.

## Experimentos

| Config | Entradas | Población | Aptitud | Umbral especiación | Llegan a la bandera | Mejor resultado |
|---|---|---|---|---|---|---|
| `a` | 10 | 50 | A (`x_max`) | 3.0 | 0/3 | x = 2474 |
| `b0` | 10 | 50 | B | 3.0 | 0/3 | x = 2596 |
| `b` | 10 | 100 | B | 1.0 | 0/3 (error de neat) | x = 1434 |
| `b2` | 10 | 100 | B | 2.0 | 0/3 | x = 2473 |
| `a_v2` | 12 | 50 | A (`x_max`) | 3.0 | 2/3 | 1815 frames |
| `b2_v2` | 12 | 100 | B | 2.0 | 4/6 | 1322 frames (semilla 4) |
| `b2_v2` afinado | 12 | 100 | B | 2.0 | 3/3 | **1313 frames** |

Evaluación con adaptador de salto, a partir de `logs/resultados_comparativa_entrenado_v2_sem1a6.csv` (la fila del afinado sale de `logs/entrenamiento_b2_v2_afin_adap_s*.csv`). Semillas 1 a 3 con 40 generaciones; `b2_v2` se amplió a las semillas 4 a 6 con 60 generaciones.

**Agente final:** el mejor genoma de `b2_v2` (semilla 4, 60 generaciones, 1322 frames) se afinó con 3 corridas de 40 generaciones (semillas 1 a 3), cuya población inicial son mutaciones de ese genoma. En la semilla 1, una de esas mutaciones bajó a 1313 frames desde la generación 0, y ninguna de las tres corridas mejoró después; las semillas 2 y 3 se quedaron en 1322.
Detalles de cada corrida: `logs/` (CSV por generación e `info_*.txt` con semilla, versiones, hardware y tiempo). La evolución del proyecto está en `evolucion/`.

## Reproducibilidad

- Semillas: 1 a 6 (documentadas en `logs/info_*.txt`).
- Versiones: Python 3.10.11, neat-python 2.0.0, gym 0.26.2, gym-super-mario-bros 7.4.0, nes-py 8.2.1, numpy 1.23.5 (lista completa en `requirements.txt`).
- Hardware: AMD Ryzen 5 5500X; la GPU (RTX 4060) no se usa, NEAT corre en CPU. Sistema: Windows 11 (build 26300).
- Cómputo total: 33 corridas de entrenamiento, 99,600 episodios y unas 17 h de CPU (`python src\tabla_reproducibilidad.py` genera el detalle en `logs/tabla_reproducibilidad.md`).
- Tiempos por corrida: de unos 10 min (40 generaciones, población 50) a unos 95 min (60 generaciones, `b2_v2`).
- El emulador es determinista: el mismo agente da siempre el mismo resultado.

## Limitaciones

- El agente se optimizó solo para el Mundo 1-1 con condiciones iniciales idénticas.
- Se entrenó con 1 frame por paso; el protocolo oficial puede cambiar el salto de frames y el límite de frames (pendiente).
- La config B con umbral de especiación 1.0 es inestable: con adaptador, las 3 corridas terminan con un error interno de neat (generaciones 11 a 16) y sin adaptador la semilla 3 se interrumpió en la generación 36, así que sus resultados son parciales.
- Los puntos donde aún se pierden frames: saltos tardíos contra los tubos y la escalera final.

## Estructura

```
src/            código (entrenar, evaluar, evaluar_comparativa, evolucion, graficar, tabla_reproducibilidad, agente_evaluador, config_a_ram/)
modelos/        genomas entrenados (.pkl), incluido agente_final.pkl
logs/           CSV de entrenamiento, info de corridas y resultados de evaluación
evolucion/      GIF por etapa, trayectorias.png y resumen.csv
notebooks/      experimentacion.ipynb: notebook de experimentación (entregable 6.2)
docs/           guion de la demo y revisión del reporte
figuras/        figuras 1-6 y tablas 1-2 del reporte (las genera src/graficar.py; la figura 7 es evolucion/trayectorias.png)
pruebasSueltas/ verificación de RAM y diagnósticos (demo: ver_jugar.py)
```
## Licencias y atribuciones

- **Super Mario Bros.** es propiedad de Nintendo. Este repositorio **no incluye la ROM** del juego; la provee el paquete `gym-super-mario-bros`, que indica uso libre solo con fines educativos. Los GIF de `evolucion/gifs/` son capturas de las ejecuciones del agente, incluidas solo como evidencia académica.
- Bibliotecas usadas y su licencia:
  - [neat-python](https://github.com/CodeReclaimers/neat-python) 2.0.0: BSD de 3 cláusulas.
  - [gym-super-mario-bros](https://github.com/Kautenja/gym-super-mario-bros) 7.4.0 (C. Kauten): libre para uso educativo.
  - [nes-py](https://github.com/Kautenja/nes-py) 8.2.1 (C. Kauten): MIT.
  - [gym](https://github.com/openai/gym) 0.26.2: MIT.
  - numpy (BSD), matplotlib (licencia de Matplotlib, basada en PSF) y pyglet (BSD).
- El algoritmo NEAT es de K. O. Stanley y R. Miikkulainen (2002), *Evolving Neural Networks through Augmenting Topologies*, Evolutionary Computation 10(2), 99–127.
