# Evolución del agente (Mario 1-1)

Cada etapa es el mejor modelo de esa fase, ejecutado con el emulador determinista.

| Etapa | Nombre | x_max | Frames | Bandera | Motivo | Descripción |
|---|---|---|---|---|---|---|
| 0 | regla_sin_ia | 681 | 290 | False | muerte | Línea base interna: regla periódica de botones (sin IA) |
| 1 | neat_A_base | 2228 | 986 | False | estancado | NEAT config A (población 50, fitness = x_max), sin adaptador |
| 2 | neat_B0_fitness_velocidad | 1130 | 431 | False | muerte | NEAT config B0 (población 100, fitness premia velocidad), sin adaptador |
| 3 | adaptador_salto_A | 2766 | 1232 | False | muerte | El modelo A de la etapa 1 usando el adaptador de salto (suelta A si está atascado) |
| 4 | entrenado_con_adaptador | 2596 | 1104 | False | estancado | B0 entrenado con el adaptador activo |
| 5 | terreno_v2_A | 3161 | 1815 | True | bandera | Terreno v2 (12 entradas): distancia al hueco y altura del escalón, config A |
| 6 | terreno_v2_B2 | 3161 | 1378 | True | bandera | Terreno v2 con config B2 (umbral de especiación 2.0) |
| 7 | mas_semillas | 3161 | 1322 | True | bandera | Más semillas y 60 generaciones: mejor corrida (semilla 4) |
| 8 | agente_final | 3161 | 1313 | True | bandera | Agente final: afinación desde el mejor genoma |

Archivos: `gifs/` (un GIF por etapa), `trayectorias.png`, `resumen.csv`.
