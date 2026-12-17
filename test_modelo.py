"""Pruebas del modelo de binaria gravitacional (pytest o directo)."""

import math

from modelo import (condiciones_iniciales, energia_total, excentricidad,
                    periodo_kepler, simular)


def test_periodo_kepler_orden_de_magnitud():
    """1+2 masas solares a 1 pársec: periodo de decenas de millones de años."""
    p = periodo_kepler(3.0, 1.0)
    assert 50e6 < p < 58e6


def test_centro_de_masas_en_reposo():
    """El momento total inicial es cero y el centro de masas, el origen."""
    pos, vel = condiciones_iniciales(1.0, 2.0, 1.0)
    assert abs(1.0 * pos[0][0] + 2.0 * pos[1][0]) < 1e-12
    assert abs(1.0 * vel[0][1] + 2.0 * vel[1][1]) < 1e-9


def test_excentricidad_inicial_circular():
    """Con velocidad circular la excentricidad inicial es ~0."""
    pos, vel = condiciones_iniciales(1.0, 2.0, 1.0)
    assert excentricidad(pos, vel, [1.0, 2.0]) < 1e-9


def test_energia_negativa_sistema_ligado():
    """La energía total inicial es negativa: el sistema está ligado."""
    pos, vel = condiciones_iniciales(1.0, 2.0, 1.0)
    assert energia_total(pos, vel, [1.0, 2.0]) < 0.0


def test_periodo_medido_contra_kepler():
    """El periodo medido en la integración coincide con Kepler (<0,1 %)."""
    r = simular(1.0, 2.0, vueltas=1.05, pasos_por_vuelta=4000)
    assert r["periodo_medido_anios"] is not None
    assert r["diferencia_relativa"] < 1e-3


def test_deriva_de_energia_pequena():
    """La deriva relativa de energía se mantiene por debajo de 1e-6."""
    r = simular(1.0, 2.0, vueltas=1.05, pasos_por_vuelta=4000)
    assert r["deriva_energia_relativa"] < 1e-6


def test_masas_iguales_periodo_mayor():
    """Con 1+1 el periodo es mayor que con 1+2 a igual separación."""
    assert periodo_kepler(2.0, 1.0) > periodo_kepler(3.0, 1.0)
    razon = periodo_kepler(2.0, 1.0) / periodo_kepler(3.0, 1.0)
    assert abs(razon - math.sqrt(3.0 / 2.0)) < 1e-12


def test_velocidades_decenas_de_ms():
    """Las estrellas se mueven a decenas de m/s, no a km/s."""
    r = simular(1.0, 2.0, vueltas=0.01, pasos_por_vuelta=100)
    assert 50.0 < r["velocidades_ms"][0] < 100.0
    assert 20.0 < r["velocidades_ms"][1] < 60.0


if __name__ == "__main__":
    # Ejecución directa sin pytest: corre cada prueba y reporta.
    pruebas = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for prueba in pruebas:
        prueba()
        print("ok", prueba.__name__)
    print(len(pruebas), "pruebas en verde")
