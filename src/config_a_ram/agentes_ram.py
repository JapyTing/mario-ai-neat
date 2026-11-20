# agentes_ram.py
# Agentes de la Configuración A (RAM). Interfaz: __init__, reset, act(obs, info).
# Percepción por RAM
from config_a_ram.percepcion_ram import leer_estado, leer_terreno, leer_terreno_v2


class ReglaPeriodica:
    """Línea base interna (sin IA): salta frames_salto de cada periodo."""

    def __init__(self, periodo=60, frames_salto=40):
        self.periodo = periodo
        self.frames_salto = frames_salto
        self.frame = 0

    def reset(self):
        self.frame = 0

    def act(self, obs, info):
        if self.frame % self.periodo < self.frames_salto:
            accion = 4
        else:
            accion = 3
        self.frame += 1
        return accion


class AgenteRAMBasico:
    """Corre y salta cuando hay un enemigo delante a menos de dist_salto píxeles."""

    def __init__(self, dist_salto=60):
        self.dist_salto = dist_salto                         # Distancia a la que inicia el salto

    def reset(self):
        pass                                                 # Sin estado interno

    def act(self, obs, info):
        ram = info.get("ram")                                # La pone evaluar.py
        if ram is None:                                      # Primer frame o entorno falso
            return 3                                         # Correr
        estado = leer_estado(ram)                            # RAM -> datos legibles
        if not estado["en_suelo"]:                           # En el aire
            return 4                                         # Mantener correr + saltar
        for en in estado["enemigos"]:
            if 0 < en["distancia"] <= self.dist_salto:       # Enemigo delante y cerca
                return 4                                     # Iniciar salto
        return 3                                             # Correr


def vector_entrada(estado, terreno):
    """Convierte el estado de la RAM en 10 números (terreno v1) o 12 (terreno v2)."""
    delante = sorted([e for e in estado["enemigos"] if e["distancia"] > 0],
                     key=lambda e: e["distancia"])[:2]        # 2 enemigos delante más cercanos
    v = [min(estado["velocidad"] / 48.0, 1.0),               # Velocidad
         1.0 if estado["en_suelo"] else 0.0]                 # Suelo o aire
    for i in range(2):
        if i < len(delante):
            v.append(min(delante[i]["distancia"] / 256.0, 1.0))        # Distancia
            v.append(min(max(delante[i]["y"] - 100, 0) / 100.0, 1.0))  # Altura
        else:
            v.append(1.0)                                    # Sin enemigo
            v.append(0.0)
    v += [float(t) for t in terreno]                         # Terreno: 4 (v1) o 6 (v2) valores
    return v                                                 # 10 (v1) o 12 (v2) valores


class AgenteNEAT:
    FRAMES_ATASCADO = 5
    FRAMES_A_EN_SUELO = 4

    def __init__(self, red, liberar_salto=False):
        self.red = red
        self.liberar_salto = liberar_salto
        # Si la red tiene 12 entradas usa el terreno v2; si tiene 10, el v1 (modelos viejos)
        self.usa_v2 = len(red.input_nodes) == 12
        self.reset()

    def reset(self):
        self.accion_previa = 1
        self.x_previa = None
        self.frames_sin_avanzar = 0
        self.frames_a_en_suelo = 0

    def act(self, obs, info):
        ram = info.get("ram")
        if ram is None:
            return 3
        estado = leer_estado(ram)
        if estado["x"] == self.x_previa:
            self.frames_sin_avanzar += 1
        else:
            self.frames_sin_avanzar = 0
        self.x_previa = estado["x"]
        if estado["en_suelo"] and self.accion_previa in (2, 4):
            self.frames_a_en_suelo += 1
        else:
            self.frames_a_en_suelo = 0
        terreno = leer_terreno_v2(ram) if self.usa_v2 else leer_terreno(ram)
        s = self.red.activate(vector_entrada(estado, terreno))
        corre, salta = s[0] > 0.5, s[1] > 0.5
        if salta and corre:
            accion = 4
        elif salta:
            accion = 2
        elif corre:
            accion = 3
        else:
            accion = 1
        if (self.liberar_salto and self.frames_sin_avanzar >= self.FRAMES_ATASCADO
                and self.frames_a_en_suelo >= self.FRAMES_A_EN_SUELO and accion in (2, 4)):
            accion = 3 if accion == 4 else 1
        self.accion_previa = accion
        return accion