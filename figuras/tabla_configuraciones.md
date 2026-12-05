**Tabla 1. Configuraciones evaluadas**

| Config | Entradas | Población | Aptitud | Umbral de especiación |
|---|---|---|---|---|
| `a` | 10 | 50 | A | 3.0 |
| `b0` | 10 | 50 | B | 3.0 |
| `b` | 10 | 100 | B | 1.0 |
| `b2` | 10 | 100 | B | 2.0 |
| `a_v2` | 12 | 50 | A | 3.0 |
| `b2_v2` | 12 | 100 | B | 2.0 |

Parámetros comunes a todas: activación tanh, red feedforward sin capas ocultas al inicio (conexión completa 12→2 o 10→2), probabilidad de añadir conexión 0.5, de añadir nodo 0.2, tasa de mutación de pesos 0.8, elitismo 2, umbral de supervivencia 0.2, estancamiento máximo 20 generaciones.
