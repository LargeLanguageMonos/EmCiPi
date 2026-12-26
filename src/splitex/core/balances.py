from collections import defaultdict

from splitex.core.models import Gasto


def calcular_saldos(gastos: list[Gasto]) -> dict[str, int]:
    saldos = defaultdict(int)

    for gasto in gastos:
        saldos[gasto.pagador_id] += gasto.cantidad

        pesos = [gasto.pesos.get(p, 1) for p in gasto.participantes]
        suma_pesos = sum(pesos)
        partes = [gasto.cantidad * peso // suma_pesos for peso in pesos]
        resto = gasto.cantidad - sum(partes)

        for i, (participante, parte) in enumerate(zip(gasto.participantes, partes)):
            saldos[participante] -= parte + (1 if i < resto else 0)

    return dict(saldos)