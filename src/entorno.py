# entorno.py
# Crea el entorno de Mario. Un solo lugar para cambiar el nivel o las acciones.

from nes_py.wrappers import JoypadSpace                      # Traductor de números a botones
from gym_super_mario_bros import SuperMarioBrosEnv           # El juego
from gym_super_mario_bros.actions import SIMPLE_MOVEMENT     # 7 acciones simples


def crear_entorno():
    env = SuperMarioBrosEnv(target=(1, 1))                   # Mundo 1-1, sin gym.make()
    return JoypadSpace(env, SIMPLE_MOVEMENT)                 # Acciones numéricas 0-6