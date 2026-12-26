from datetime import date

from splitex.core.balances import calcular_saldos
from splitex.core.models import Gasto, Tipo


def crear_gasto(cantidad, pagador_id, participantes):
    return Gasto("g1", "Cena", cantidad, Tipo.COMIDA,
                 date(2026, 12, 26), "grupo1", pagador_id, participantes)


def test_reparto_entre_dos():
    gastos = [crear_gasto(3000, "ana", ["ana", "luis"])]

    saldos = calcular_saldos(gastos)

    assert saldos == {"ana": 1500, "luis": -1500}


def test_reparto_entre_tres():
    gastos = [crear_gasto(3000, "ana", ["ana", "luis", "juan"])]

    saldos = calcular_saldos(gastos)

    assert saldos == {"ana": 2000, "luis": -1000, "juan": -1000}


def test_reparto_con_centimos_sobrantes():
    gastos = [crear_gasto(1000, "ana", ["ana", "luis", "juan"])]

    saldos = calcular_saldos(gastos)

    assert saldos == {"ana": 666, "luis": -333, "juan": -333}
    assert sum(saldos.values()) == 0


def test_lista_vacia():
    gastos = []

    saldos = calcular_saldos(gastos)

    assert saldos == {}