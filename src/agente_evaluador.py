# agente_evaluador.py - Agente final con la interfaz del evaluador: reset(), step(obs), close().
# Carga modelos/agente_final.pkl. Solo LEE la RAM (nunca la modifica).
# La RAM se busca, en este orden: info["ram"], obs["ram"], obs si es un vector de 2048, env.unwrapped.ram.

import os
import pickle
import sys

import neat
import numpy as np

SRC = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SRC)  # para que funcione importado desde otra carpeta

from config_a_ram.agentes_ram import AgenteNEAT

RAIZ = os.path.dirname(SRC)
RUTA_MODELO = os.path.join(RAIZ, "modelos", "agente_final.pkl")
RUTA_CFG = os.path.join(SRC, "config_a_ram", "config_final.cfg")


class AgenteMario:
    def __init__(self, env=None, ruta_modelo=RUTA_MODELO, ruta_cfg=RUTA_CFG):
        self._env = env                                   # Opcional: para leer env.unwrapped.ram
        config = neat.Config(neat.DefaultGenome, neat.DefaultReproduction,
                             neat.DefaultSpeciesSet, neat.DefaultStagnation, ruta_cfg)
        with open(ruta_modelo, "rb") as f:
            genoma = pickle.load(f)                       # Política fija: solo se carga, nunca se entrena
        red = neat.nn.FeedForwardNetwork.create(genoma, config)
        self._agente = AgenteNEAT(red, liberar_salto=True)

    def reset(self, env=None):
        """Reinicia el estado interno. Si recibe el entorno, lo guarda para leer la RAM."""
        if env is not None:
            self._env = env
        self._agente.reset()

    def _leer_ram(self, obs, info):
        ram = None
        if isinstance(info, dict) and info.get("ram") is not None:
            ram = info["ram"]
        elif isinstance(obs, dict) and obs.get("ram") is not None:
            ram = obs["ram"]
        elif getattr(obs, "ndim", 0) == 1 and getattr(obs, "size", 0) == 2048:
            ram = obs                                     # La observación ya es la RAM
        elif self._env is not None:
            ram = self._env.unwrapped.ram
        if ram is None:
            raise RuntimeError("No encontré la RAM: pasa info['ram'], o el entorno en el constructor o en reset(env).")
        vista = np.asarray(ram, dtype=np.uint8).view()
        vista.flags.writeable = False                     # Solo lectura
        return vista

    def step(self, obs, info=None):
        """Recibe la observación y devuelve una acción (0-6 de SIMPLE_MOVEMENT)."""
        ram = self._leer_ram(obs, info)
        return int(self._agente.act(obs, {"ram": ram}))

    def close(self):
        self._env = None                                  # Cierre ordenado