# Revisión del reporte contra lo que pide el profesor

Se compara el reporte (Google Doc "Documentación del proyecto") con las indicaciones del proyecto
(secciones 3.1 a 3.10 y entregable 6.4). ✅ = cubierto · ⚠️ = cubierto a medias · ❌ = falta.

## Secciones obligatorias del reporte (6.4)

| # | Sección | Estado | Qué hacer |
|---|---|---|---|
| 1 | Introducción y planteamiento | ✅ | — |
| 2 | Objetivo y alcance | ✅ | — |
| 3 | Formalización | ✅ | — |
| 4 | Estrategia de IA | ✅ | — |
| 5 | Arquitectura del agente | ✅ | Aclarar que "política fija" = pesos congelados; la red decide en cada frame (regla 3.5 prohíbe secuencias fijas). |
| 6 | Desarrollo y entrenamiento | ⚠️ | Corregir la afinación: fueron 3 corridas de 40 generaciones; la mejora 1322 → 1313 apareció en la generación 0 de la semilla 1 (figura 5). Agregar cómputo total: 99,600 episodios, ~17 h de CPU. |
| 7 | Diseño experimental | ⚠️ | b0 tiene población 50, no 100. Insertar la tabla 1 (`figuras/tabla_configuraciones.md`). |
| 8 | Resultados y comparación | ⚠️ | Faltan números y figuras: insertar figuras 2, 3, 4 y 5. Mencionar que b2_v2 llega en 4 de 6 semillas (no solo 3 de 3). |
| 9 | Errores y limitaciones | ❌ | Anuncia 4 limitaciones y solo da 2; los 3 errores no se explican. Usar la tabla 2 (8 de 15 fallos mueren en x ≈ 2470) y la figura 6 (adaptador). |
| 10 | Conclusiones y mejoras | ✅ | — |

## Requisitos de contenido

| Requisito | Dónde está | Estado |
|---|---|---|
| 3.1 Objetivo, observaciones, estado, acciones | Secciones 2 y 3 | ✅ |
| 3.1 Obstáculos y situaciones de riesgo | Sección 3 (enemigos, abismos, tubos) | ✅ |
| 3.1 Condiciones de éxito y fracaso | Sección 3 | ✅ |
| 3.1 Limitaciones del método | Sección 9 | ⚠️ incompleta |
| 3.6 Evidencia del proceso (aptitud por generación) | Falta en el reporte | ❌ insertar figura 1 |
| 3.7 Dos configuraciones con hipótesis y análisis | Secciones 7 y 8 | ⚠️ falta la tabla con números |
| 3.8 % de éxito, x máximo, nº de episodios, frames | Parcial (solo agente final) | ⚠️ figuras 3-5 y `logs/tabla_reproducibilidad.md` |
| 3.8 Situaciones que provocan fallos | Sección 9 | ⚠️ tabla 2 |
| 4.3 Comparación con el agente docente (opcional) | No está | ⚠️ un párrafo en sección 8 o 10 |
| Precaución 9: tiempo y recursos de cómputo | No está | ❌ CPU, ~17 h, versiones |
| Erratas | "experimentoscombinando", "inicio del 1a", "mediante y genera", "mantiene A activar" | ❌ corregir |

## Pendiente de confirmar con el equipo

- Modelo exacto de la CPU: el README decía "Ryzen 5 5500X", pero los logs reportan "AMD64 Family 23 Model 113" (Zen 2).
- Cómo entrega el evaluador oficial la RAM al agente (anexo técnico del profesor).
