# percepcion_ram.py
# Convierte la RAM del NES en datos legibles. Solo direcciones verificadas.


def leer_estado(ram):
    """Recibe ram (2048 bytes) y devuelve un diccionario con el estado."""
    x_mario = int(ram[0x6D]) * 256 + int(ram[0x86])          # Verificada vs info["x_pos"]
    y_mario = 255 - int(ram[0x03B8])                         # Verificada: suma 255 con y_pos
    en_suelo = int(ram[0x1D]) == 0                           # 0 = suelo, 1 = aire (valores vistos)
    velocidad = int(ram[0x57])                               # Probable: velocidad x (sin confirmar)

    enemigos = []
    for i in range(5):                                       # 5 espacios de enemigos
        if int(ram[0x0F + i]) != 0:                          # Solo los activos
            x_en = int(ram[0x6E + i]) * 256 + int(ram[0x87 + i])
            enemigos.append({
                "tipo": int(ram[0x16 + i]),                  # Visto: 6 en el primer enemigo
                "x": x_en,
                "y": int(ram[0xCF + i]),
                "distancia": x_en - x_mario,                 # Negativa = ya quedó atrás
            })

    return {"x": x_mario, "y": y_mario, "en_suelo": en_suelo,
            "velocidad": velocidad, "enemigos": enemigos}



# Leer terreno , convertir mapa en entradas para la red
def bloque(ram, col, fila):
    """Valor del bloque en la columna absoluta col y fila 0-12 (0 = vacío)."""
    pagina = (col // 16) % 2                       # Solo hay 2 páginas en RAM
    return int(ram[0x0500 + pagina * 208 + fila * 16 + col % 16])


def leer_terreno(ram):
    # VERSIÓN 1 (original, 4 valores). La usan los modelos ya entrenados (10 entradas).
    x = int(ram[0x6D]) * 256 + int(ram[0x86])
    col = x // 16
    obst = [1 if bloque(ram, col + d, 10) != 0 else 0 for d in (1, 2, 3)]
    hueco = 1 if (bloque(ram, col + 1, 11) == 0 or bloque(ram, col + 2, 11) == 0) else 0
    return obst + [hueco]


def leer_terreno_v2(ram):
    # VERSIÓN 2 (6 valores): la v1 + distancia al hueco (hasta 6 columnas) + altura del escalón.
    x = int(ram[0x6D]) * 256 + int(ram[0x86])
    col = x // 16
    dist_hueco = 0.0
    for d in range(1, 7):
        if bloque(ram, col + d, 11) == 0:
            dist_hueco = (7 - d) / 6
            break
    n = 0
    for fila in range(10, -1, -1):
        if bloque(ram, col + 1, fila) == 0:
            break
        n += 1
    altura = min(n, 4) / 4
    return leer_terreno(ram) + [dist_hueco, altura]