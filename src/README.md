# Agente NEAT para Super Mario Bros. 1-1 (Mario AI Challenge)

Agente autónomo que completa el Mundo 1-1 de Super Mario Bros. (NES) leyendo **solo la RAM del emulador**
y decidiendo con una red neuronal evolucionada con **NEAT** (neuroevolución).

**Equipo:** [completar integrantes] · **Curso:** [completar]

## Resultado final

| Métrica | Valor |
|---|---|
| Frames hasta la bandera | **1313** |
| Posición x alcanzada | 3161 (bandera) |
| Éxito | Sí (política fija, emulador determinista) |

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
| Entrenar una configuración | `python src\entrenar.py b2_v2 1 40 adaptador` |
| Afinar desde el agente final | `python src\entrenar.py b2_v2 1 40 adaptador afinar` |

Argumentos de `entrenar.py`: `[config] [semilla] [generaciones] [adaptador] [afinar]`.
Configuraciones: `a`, `b0`, `b`, `b2`, `a_v2`, `b2_v2`.

## Interfaz del evaluador

`src/agente_evaluador.py` define `AgenteMario` con `reset()`, `step(obs)` y `close()`.
Solo **lee** la RAM; la busca en `info["ram"]`, en `obs`, o en `env.unwrapped.ram`. La política es fija (no hay aprendizaje en la evaluación).

## Cómo funciona el agente

- **Estado (12 entradas, de la RAM):** velocidad, suelo/aire, distancia y altura de los 2 enemigos más cercanos, 3 sensores de obstáculo, sensor de hueco cercano, distancia al próximo hueco (hasta 6 columnas) y altura del escalón de enfrente.
- **Salidas (2):** correr y saltar, que se convierten en las acciones 1 (derecha), 2 (derecha + A), 3 (derecha + B) y 4 (derecha + A + B).
- **Adaptador de salto:** si Mario lleva 5 frames sin avanzar, está en el suelo y mantiene A pulsada, se suelta A durante ese frame. Depende del estado leído, no reproduce secuencias de botones.
- **NEAT:** red feedforward evolucionada. Función de aptitud A: `x_max`. Función de aptitud B: `x_max` + bonus por bandera (`1000 + 2·(3000 − frames)`) + `100·x_max/frames` − `0.5·frames_quieto`.

## Experimentos

| Terreno | Config A (pob. 50) | Config B2 (pob. 100) |
|---|---|---|
| v1 (10 entradas) | 0/3 llegan a la bandera | 0/3 |
| v2 (12 entradas) | 2/3 | 3/3 |

Semillas 1 a 3, 40 generaciones, con adaptador. Con 6 semillas, `b2_v2` llega a la bandera en 4 de 6 corridas.
El agente final proviene de la semilla 4 (60 generaciones), afinada con 40 generaciones más.
Detalles de cada corrida: `logs/` (CSV por generación e `info_*.txt` con semilla, versiones, hardware y tiempo). La evolución del proyecto está en `evolucion/`.

## Reproducibilidad

- Semillas: 1 a 6 (documentadas en `logs/info_*.txt`).
- Versiones: ver `requirements.txt` (Python 3.10, nes-py, gym-super-mario-bros, gym, numpy, pyglet, neat-python).
- Hardware: AMD Ryzen 5 5500X; la GPU (RTX 4060) no se usa, NEAT corre en CPU.
- Tiempos: de unos 20 min (40 generaciones, config A) a ~90 min (60 generaciones, `b2_v2`).
- El emulador es determinista: el mismo agente da siempre el mismo resultado.

## Limitaciones

- El agente se optimizó solo para el Mundo 1-1 con condiciones iniciales idénticas.
- Se entrenó con 1 frame por paso; el protocolo oficial puede cambiar el salto de frames y el límite de frames (pendiente).
- La config B con umbral de especiación 1.0 es inestable (error interno de neat) y sus resultados son parciales.
- Los puntos donde aún se pierden frames: saltos tardíos contra los tubos y la escalera final.

## Estructura

```
src/            código (entrenar, evaluar, evaluar_comparativa, evolucion, agente_evaluador, config_a_ram/)
modelos/        genomas entrenados (.pkl), incluido agente_final.pkl
logs/           CSV de entrenamiento, info de corridas y resultados de evaluación
evolucion/      GIF por etapa, trayectorias.png y resumen.csv
pruebasSueltas/ verificación de RAM y diagnósticos (demo: ver_jugar.py)
```