"""Modelo de binaria gravitacional para el vídeo Reox Lab.

Dos estrellas puntuales integradas con salto de rana (leapfrog KDK) en
unidades SI, con posiciones expresadas en pársecs y velocidades en m/s.
Condiciones iniciales declaradas: separación inicial de 1 pársec,
órbita circular alrededor del centro de masas común (velocidad relativa
tangencial igual a la circular, sqrt(G*M/d)) y centro de masas en reposo.
Se mide el periodo por el cruce de ángulo relativo 2*pi, la
excentricidad por el vector de excentricidad y la deriva de energía.
"""

import json
import math

# Constantes SI y astronómicas declaradas.
G = 6.67430e-11            # m^3 kg^-1 s^-2
MASA_SOLAR = 1.98847e30    # kg
PARSEC = 3.0856775814913673e16  # m (definición IAU, 648000/pi au)
ANIO = 365.25 * 86400.0    # s (año juliano)


def periodo_kepler(masa_total_msol, semieje_pc):
    """Periodo de Kepler en años.

    Parámetros: masa_total_msol (masas solares), semieje_pc (pársecs).
    Devuelve el periodo en años según P = 2*pi*sqrt(a^3/(G*M)).
    """
    a_m = semieje_pc * PARSEC
    m_kg = masa_total_msol * MASA_SOLAR
    return 2.0 * math.pi * math.sqrt(a_m ** 3 / (G * m_kg)) / ANIO


def condiciones_iniciales(m1, m2, separacion_pc):
    """Estado inicial circular alrededor del centro de masas.

    Parámetros: m1, m2 (masas solares), separacion_pc (pársecs).
    Devuelve (pos, vel): listas [x, y] en pársecs y [vx, vy] en m/s,
    con el centro de masas en el origen y en reposo. La estrella 1
    queda a la izquierda y la 2 a la derecha; el giro es antihorario.
    """
    masa_total = m1 + m2
    v_rel = math.sqrt(G * masa_total * MASA_SOLAR / (separacion_pc * PARSEC))
    pos = [[-separacion_pc * m2 / masa_total, 0.0],
           [separacion_pc * m1 / masa_total, 0.0]]
    vel = [[0.0, -v_rel * m2 / masa_total],
           [0.0, v_rel * m1 / masa_total]]
    return pos, vel


def aceleraciones(pos, masas):
    """Aceleración gravitatoria de cada estrella, en m/s^2.

    Parámetros: pos (posiciones en pársecs), masas (masas solares).
    Devuelve la lista de aceleraciones [ax, ay] en m/s^2.
    """
    acel = [[0.0, 0.0], [0.0, 0.0]]
    for i in range(2):
        j = 1 - i
        r = [(pos[j][k] - pos[i][k]) * PARSEC for k in range(2)]
        dist = math.hypot(r[0], r[1])
        factor = G * masas[j] * MASA_SOLAR / dist ** 3
        acel[i] = [factor * r[0], factor * r[1]]
    return acel


def energia_total(pos, vel, masas):
    """Energía mecánica total del sistema, en julios.

    Parámetros: pos (pársecs), vel (m/s), masas (masas solares).
    Devuelve cinética más potencial gravitatoria.
    """
    cinetica = sum(0.5 * masas[i] * MASA_SOLAR *
                   (vel[i][0] ** 2 + vel[i][1] ** 2) for i in range(2))
    dist = math.hypot(pos[1][0] - pos[0][0], pos[1][1] - pos[0][1]) * PARSEC
    potencial = -G * masas[0] * masas[1] * MASA_SOLAR ** 2 / dist
    return cinetica + potencial


def excentricidad(pos, vel, masas):
    """Excentricidad de la órbita relativa por su vector e.

    Parámetros: pos (pársecs), vel (m/s), masas (masas solares).
    Devuelve |e|, adimensional: 0 es círculo, <1 es elipse ligada.
    """
    r = [(pos[1][k] - pos[0][k]) * PARSEC for k in range(2)]
    v = [vel[1][k] - vel[0][k] for k in range(2)]
    dist = math.hypot(r[0], r[1])
    mu = G * (masas[0] + masas[1]) * MASA_SOLAR
    # e = (v x h)/mu - r/|r|, con h = r x v (solo componente z en 2D).
    h = r[0] * v[1] - r[1] * v[0]
    ex = (v[1] * h) / mu - r[0] / dist
    ey = (-v[0] * h) / mu - r[1] / dist
    return math.hypot(ex, ey)


def simular(m1, m2, separacion_pc=1.0, vueltas=1.35, pasos_por_vuelta=20000):
    """Integra la binaria y mide periodo, excentricidad y deriva.

    Parámetros: m1, m2 (masas solares), separacion_pc (pársecs),
    vueltas (duración en periodos de Kepler), pasos_por_vuelta (pasos
    de salto de rana por periodo). Devuelve un dict con la trayectoria
    muestreada (tiempos en años, posiciones en pársecs) y las cifras
    medidas: periodo por cruce de ángulo, excentricidad máxima, deriva
    relativa de energía y velocidades de cada estrella en m/s.
    """
    masas = [m1, m2]
    pos, vel = condiciones_iniciales(m1, m2, separacion_pc)
    p_kep = periodo_kepler(m1 + m2, separacion_pc)
    dt_anios = p_kep / pasos_por_vuelta
    dt_s = dt_anios * ANIO
    n_pasos = int(vueltas * pasos_por_vuelta)
    e0 = energia_total(pos, vel, masas)
    deriva_max = 0.0
    exc_max = 0.0
    angulo_prev = math.atan2(pos[1][1] - pos[0][1], pos[1][0] - pos[0][0])
    angulo_acum = 0.0
    periodo_medido = None
    tiempos = [0.0]
    trayectoria = [[tuple(pos[0]), tuple(pos[1])]]
    acel = aceleraciones(pos, masas)
    for paso in range(1, n_pasos + 1):
        # Salto de rana KDK: medio paso de velocidad, paso de posición,
        # medio paso de velocidad con la aceleración nueva.
        for i in range(2):
            for k in range(2):
                vel[i][k] += 0.5 * acel[i][k] * dt_s
                pos[i][k] += vel[i][k] * dt_s / PARSEC
        acel = aceleraciones(pos, masas)
        for i in range(2):
            for k in range(2):
                vel[i][k] += 0.5 * acel[i][k] * dt_s
        t = paso * dt_anios
        angulo = math.atan2(pos[1][1] - pos[0][1], pos[1][0] - pos[0][0])
        delta = (angulo - angulo_prev + math.pi) % (2.0 * math.pi) - math.pi
        if periodo_medido is None and angulo_acum + delta >= 2.0 * math.pi:
            # Interpolación lineal del cruce de la vuelta completa.
            frac = (2.0 * math.pi - angulo_acum) / delta
            periodo_medido = t - dt_anios + frac * dt_anios
        angulo_acum += delta
        angulo_prev = angulo
        if paso % 10 == 0:
            tiempos.append(t)
            trayectoria.append([tuple(pos[0]), tuple(pos[1])])
            deriva_max = max(deriva_max,
                             abs(energia_total(pos, vel, masas) - e0) / abs(e0))
            exc_max = max(exc_max, excentricidad(pos, vel, masas))
    _, vel_ini = condiciones_iniciales(m1, m2, separacion_pc)
    return {
        "m1": m1, "m2": m2, "separacion_pc": separacion_pc,
        "periodo_kepler_anios": p_kep,
        "periodo_medido_anios": periodo_medido,
        "diferencia_relativa": (abs(periodo_medido - p_kep) / p_kep
                                if periodo_medido is not None else None),
        "excentricidad_max": exc_max,
        "deriva_energia_relativa": deriva_max,
        "velocidades_ms": [math.hypot(*vel_ini[0]), math.hypot(*vel_ini[1])],
        "tiempos": tiempos,
        "trayectoria": trayectoria,
    }


def resumen(resultado):
    """Extrae las cifras publicables de una simulación, sin trayectoria.

    Parámetro: resultado (dict de simular). Devuelve un dict serializable
    en JSON con periodo medido/Kepler, diferencia, excentricidad, deriva
    de energía y velocidades.
    """
    return {k: v for k, v in resultado.items()
            if k not in ("tiempos", "trayectoria")}


def main():
    """Corre el caso principal (1+2) y el contraste (1+1) y guarda JSON.

    Sin parámetros. Escribe resultados.json junto a este archivo y
    devuelve el dict con ambos resúmenes.
    """
    principal = simular(1.0, 2.0)
    contraste = simular(1.0, 1.0)
    datos = {"principal_1_mas_2": resumen(principal),
             "contraste_1_mas_1": resumen(contraste)}
    with open("resultados.json", "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
    print(json.dumps(datos, ensure_ascii=False, indent=2))
    return datos


if __name__ == "__main__":
    main()
