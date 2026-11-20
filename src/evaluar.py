# evaluar.py
# Corre episodios, clasifica su fin y guarda métricas.

import time                                                  # Límite de 60 fps

from entorno import crear_entorno                            # Entorno
from config_a_ram.agentes_ram import AgenteRAMBasico         # Agente
from metricas import RegistroCSV                             # Registro en CSV

MAX_FRAMES = 3000                                            # Límite por episodio
MAX_SIN_PROGRESO = 120                                       # Frames sin avanzar antes de cortar
N_EPISODIOS = 3                                              # Episodios a correr
MOSTRAR = False                                              # True = ventana a 60 fps
REINICIO_MANUAL = False                                      # True = espera Enter entre episodios
DURACION_FRAME = 1.0 / 60                                    # Segundos por frame a 60 fps


def leer_ram(env):
    base = getattr(env, "unwrapped", None)                   # El entorno falso no lo tiene
    return getattr(base, "ram", None)                        # RAM o None


def correr_episodio(env, agente, mostrar=False):
    obs = env.reset()                                        # Reinicia el nivel
    agente.reset()                                           # Reinicia el agente
    info = {"ram": leer_ram(env)}                            # RAM inicial
    x_max = 0
    sin_progreso = 0
    motivo = "limite"
    frames = 0
    quieto = 0                                               # Frames sin superar x_max
    recompensa = 0.0

    while frames < MAX_FRAMES:
        inicio = time.perf_counter()

        accion = agente.act(obs, info)                       # El agente decide
        obs, reward, done, info = env.step(accion)           # El entorno ejecuta
        info["ram"] = leer_ram(env)                          # RAM actual para el agente
        frames += 1
        recompensa += reward

        if mostrar:
            env.render()
            espera = DURACION_FRAME - (time.perf_counter() - inicio)
            if espera > 0:
                time.sleep(espera)

        if info["x_pos"] > x_max:
            x_max = info["x_pos"]
            sin_progreso = 0
        else:
            sin_progreso += 1
            quieto += 1                                      # Cuenta frame sin avance

        if info["flag_get"]:                                 # Primero la bandera
            motivo = "bandera"
            break
        if done:
            motivo = "tiempo" if info["time"] == 0 else "muerte"
            break
        if sin_progreso >= MAX_SIN_PROGRESO:
            motivo = "estancado"
            break

    return {"frames": frames, "time_juego": info.get("time"),
            "x_max": x_max, "recompensa": recompensa,
            "bandera": bool(info.get("flag_get")), "motivo": motivo,
            "frames_quieto": quieto}


def main():
    env = crear_entorno()
    agente = AgenteRAMBasico(dist_salto=60)
    registro = RegistroCSV(prefijo="ram")
    try:
        for i in range(1, N_EPISODIOS + 1):
            r = correr_episodio(env, agente, MOSTRAR)
            r["episodio"] = i
            registro.escribir(r)
            print("Episodio", i, r)

            if REINICIO_MANUAL and i < N_EPISODIOS:
                resp = input("Enter = siguiente episodio, q = salir: ")
                if resp.strip().lower() == "q":
                    break
    except KeyboardInterrupt:
        print("Detenido por el usuario.")
    finally:
        registro.cerrar()
        env.close()
    print("Guardado en:", registro.ruta)


if __name__ == "__main__":
    main()