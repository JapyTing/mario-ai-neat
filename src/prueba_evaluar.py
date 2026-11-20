# prueba_evaluar.py
# Prueba correr_episodio con un entorno falso, sin emulador.

from evaluar import correr_episodio                          # La función a probar


class EntornoFalso:
    """Imita a env: reset() y step() con 4 valores."""

    def __init__(self, avance=3, fin_en=None, tiempo_fin=300, bandera_en=None):
        self.avance = avance                                 # Píxeles que avanza por frame
        self.fin_en = fin_en                                 # Frame donde done = True (None = nunca)
        self.tiempo_fin = tiempo_fin                         # Reloj del juego al terminar
        self.bandera_en = bandera_en                         # Frame donde flag_get = True
        self.t = 0                                           # Frame actual

    def reset(self):
        self.t = 0                                           # Reinicia el contador
        return None                                          # obs falsa

    def step(self, accion):
        self.t += 1                                          # Avanza un frame
        done = self.fin_en is not None and self.t >= self.fin_en
        info = {
            "x_pos": 40 + self.avance * self.t,              # Posición inventada
            "flag_get": self.bandera_en is not None and self.t >= self.bandera_en,
            "time": self.tiempo_fin if done else 400,        # Reloj inventado
        }
        return None, float(self.avance), done, info          # obs, reward, done, info


class AgenteQuieto:
    """Agente falso: siempre NOOP."""

    def reset(self):
        pass                                                 # No tiene estado

    def act(self, obs, info):
        return 0                                             # Acción 0


agente = AgenteQuieto()

# Caso 1: llega a la bandera (done y bandera en el mismo frame: debe ganar la bandera)
r = correr_episodio(EntornoFalso(fin_en=50, bandera_en=50), agente)
assert r["motivo"] == "bandera" and r["bandera"] is True and r["frames"] == 50, r
print("Caso 1 (bandera): OK")

# Caso 2: muere con tiempo restante
r = correr_episodio(EntornoFalso(fin_en=30, tiempo_fin=300), agente)
assert r["motivo"] == "muerte" and r["frames"] == 30, r
print("Caso 2 (muerte): OK")

# Caso 3: se acaba el reloj del juego
r = correr_episodio(EntornoFalso(fin_en=30, tiempo_fin=0), agente)
assert r["motivo"] == "tiempo", r
print("Caso 3 (tiempo): OK")

# Caso 4: atascado (no avanza)
r = correr_episodio(EntornoFalso(avance=0), agente)
assert r["motivo"] == "estancado", r
print("Caso 4 (estancado): OK")

# Caso 5: avanza siempre y nunca termina (límite de frames)
r = correr_episodio(EntornoFalso(avance=1), agente)
assert r["motivo"] == "limite" and r["frames"] == 3000, r
print("Caso 5 (limite): OK")

print("Todas las pruebas pasaron.")