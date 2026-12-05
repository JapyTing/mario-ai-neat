# Guion de la demostración en vivo

Duración sugerida: 10 minutos. Todo se ejecuta desde la raíz del repositorio con el entorno virtual activo.

## Antes de presentar

- [ ] `.\.venv\Scripts\Activate.ps1` funciona y `pip install -r requirements.txt` ya se corrió.
- [ ] `python pruebasSueltas\ver_jugar.py` abre la ventana y Mario llega a la bandera.
- [ ] `python src\prueba_agente_evaluador.py env` imprime `bandera=True` y `frames=1313`.
- [ ] Las figuras de `figuras/` y los GIF de `evolucion/gifs/` están abiertos en otra ventana.
- [ ] Si el profe ya entregó su evaluador, probar el agente con él (ver punto 4).

## Desarrollo (cubre los 7 puntos que verifica el profe)

| # | Qué se muestra | Comando o material | Qué decir |
|---|---|---|---|
| 1 | Inicialización del agente | `python src\prueba_agente_evaluador.py env` | `AgenteMario` carga `modelos/agente_final.pkl` y `config_final.cfg`; tiene `reset()`, `step(obs)` y `close()`. |
| 2 | Ejecución autónoma | `python pruebasSueltas\ver_jugar.py` | Nadie toca el control. La red no se entrena durante la ejecución. |
| 3 | Selección de acciones con la estrategia | Mismo video, a velocidad 0.5: `python pruebasSueltas\ver_jugar.py modelos\agente_final.pkl src\config_a_ram\config_final.cfg 0.5` | En cada frame se leen 12 valores de la RAM (solo lectura), la red NEAT decide correr y/o saltar, y el adaptador de salto suelta A si Mario lleva 5 frames atascado. No es una secuencia grabada. |
| 4 | Integración con el evaluador | `python src\prueba_agente_evaluador.py info` | El agente acepta la RAM en `info["ram"]`, en `obs` o desde el entorno, según lo que dé el evaluador oficial. |
| 5 | Registro de progreso | `logs/` y `figuras/fig1`, `fig2` | Cada generación se guarda en CSV; las figuras muestran cómo sube la aptitud y el avance. |
| 6 | Resultados de desempeño | `figuras/fig3`, `fig4`, `fig5` y tabla 2 | Agente final: llega a la bandera en 1313 frames. b2_v2 llega en 4 de 6 semillas; con 10 entradas ninguna configuración llega. |
| 7 | Explicación de decisiones técnicas | Ver respuestas abajo | Cada integrante explica la parte que hizo. |

## Preguntas probables y respuesta corta

- **¿Por qué NEAT y no DQN?** Con 12 variables de la RAM la red es muy pequeña; NEAT encuentra la estructura y los pesos sin GPU y sin diseñar recompensas por frame. El agente docente usa DQN con píxeles; nuestro enfoque es más ligero pero especializado en el 1-1.
- **¿Leer la RAM es trampa?** No: solo se lee (la vista es de solo lectura) y nunca se modifica, que es lo que prohíbe la regla de integridad del entorno.
- **¿El adaptador de salto no es una regla fija?** Es un componente del sistema de decisión: solo actúa cuando el estado indica atasco (5 frames sin avanzar, en el suelo, con A pulsada). La red decide todo lo demás. La figura 6 muestra que los modelos entrenados con él llegan mucho más lejos.
- **¿Qué cambió entre configuraciones?** Entradas (10 → 12), población (50 → 100), función de aptitud (A → B) y umbral de especiación. Lo que más pesó fue agregar las 2 entradas de terreno (figura 4).
- **¿Por qué b falla?** Con umbral de especiación 1.0 se forman demasiadas especies y neat-python lanza un error interno; por eso se usó 2.0 (b2).
- **¿Qué aportó la afinación?** Poco: bajó de 1322 a 1313 frames con una mutación en la generación 0 de una de las 3 corridas (figura 5).
- **¿Dónde falla el agente?** La mayoría de las corridas fallidas mueren cerca de x ≈ 2470 (tabla 2).
- **¿Funciona en otros niveles?** No; se entrenó solo para el 1-1, con 1 frame por paso. Es la principal limitación.
- **¿Cuánto costó entrenar?** 33 corridas, 99,600 episodios y unas 17 h de CPU (`logs/tabla_reproducibilidad.md`).
