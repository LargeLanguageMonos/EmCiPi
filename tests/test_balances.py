from datetime import date

from splitex.core.balances import calcular_saldos, liquidar
from splitex.core.models import Gasto, Tipo


def crear_gasto(cantidad, pagador_id, participantes, pesos=None):
    return Gasto("g1", "Cena", cantidad, Tipo.COMIDA,
                 date(2026, 12, 26), "grupo1", pagador_id, participantes,
                 pesos or {})


def test_reparto_entre_dos():
    gastos = [crear_gasto(3000, "ana", ["ana", "luis"])]

    assert calcular_saldos(gastos) == {"ana": 1500, "luis": -1500}


def test_reparto_entre_tres():
    gastos = [crear_gasto(3000, "ana", ["ana", "luis", "juan"])]

    assert calcular_saldos(gastos) == {"ana": 2000, "luis": -1000, "juan": -1000}


def test_reparto_con_centimos_sobrantes():
    gastos = [crear_gasto(1000, "ana", ["ana", "luis", "juan"])]

    saldos = calcular_saldos(gastos)

    assert saldos == {"ana": 666, "luis": -333, "juan": -333}
    assert sum(saldos.values()) == 0


def test_reparto_con_pesos():
    gastos = [crear_gasto(3000, "ana", ["ana", "luis"], {"ana": 2})]

    assert calcular_saldos(gastos) == {"ana": 1000, "luis": -1000}


def test_pesos_con_centimos_sobrantes():
    gastos = [crear_gasto(1000, "ana", ["ana", "luis"], {"ana": 2})]

    assert calcular_saldos(gastos) == {"ana": 333, "luis": -333}


def test_pagador_no_participa():
    gastos = [crear_gasto(3000, "ana", ["luis"])]

    assert calcular_saldos(gastos) == {"ana": 3000, "luis": -3000}


def test_gastos_que_se_compensan():
    gastos = [
        crear_gasto(3000, "ana", ["ana", "luis"]),
        crear_gasto(3000, "luis", ["ana", "luis"]),
    ]

    assert calcular_saldos(gastos) == {"ana": 0, "luis": 0}


def test_lista_vacia():
    assert calcular_saldos([]) == {}


def test_liquidar():
    saldos = {"ana": 1500, "luis": -1000, "juan": -500}

    assert liquidar(saldos) == [("luis", "ana", 1000), ("juan", "ana", 500)]


def test_liquidar_sin_deudas():
    assert liquidar({"ana": 0, "luis": 0}) == []