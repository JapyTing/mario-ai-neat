# prueba_fitness.py
# Prueba de las funciones de fitness con resultados inventados.

from config_a_ram.fitness import fitness_a, fitness_b


def res(frames, x_max, bandera, quieto=0):
    return {"frames": frames, "x_max": x_max, "bandera": bandera, "frames_quieto": quieto}


assert fitness_a(res(290, 681, False)) == 681
print("A usa solo x_max: OK")

rapido = fitness_b(res(800, 3200, True))
lento = fitness_b(res(1500, 3200, True))
assert rapido > lento
print("B: bandera rápida > bandera lenta: OK")

assert fitness_b(res(1500, 3200, True)) > fitness_b(res(300, 3100, False))
print("B: ganar > no ganar: OK")

assert fitness_b(res(500, 1000, False, quieto=0)) > fitness_b(res(500, 1000, False, quieto=200))
print("B: más inmóvil puntúa menos: OK")

print("Todas las pruebas pasaron.")