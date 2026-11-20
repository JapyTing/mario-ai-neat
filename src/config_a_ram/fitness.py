# fitness.py
# Funciones de aptitud para NEAT. Reciben el diccionario de correr_episodio.

MAX_FRAMES = 3000                                            # Mismo límite que evaluar.py


def fitness_a(r):
    """Configuración A (base): solo distancia recorrida."""
    return float(r["x_max"])


def fitness_b(r):
    """Configuración B: distancia + bonus bandera + velocidad - inmovilidad."""
    frames = max(r["frames"], 1)                             # Evita dividir entre cero
    puntos = float(r["x_max"])                               # Base: distancia
    if r["bandera"]:                                         # Llegó a la meta
        puntos += 1000 + 2 * (MAX_FRAMES - frames)           # Más bonus mientras menos frames
    puntos += 100 * r["x_max"] / frames                      # Bonus por velocidad media
    puntos -= 0.5 * r["frames_quieto"]                       # Penaliza no avanzar
    return puntos