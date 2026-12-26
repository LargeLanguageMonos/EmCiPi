from collections import defaultdict

from splitex.core.models import Gasto


def calcular_saldos(gastos: list[Gasto]) -> dict[str, int]:
    saldos = defaultdict(int)

    for gasto in gastos:
        saldos[gasto.pagador_id] += gasto.cantidad

        parte, resto = divmod(gasto.cantidad, len(gasto.participantes))

        for i, participante in enumerate(gasto.participantes):
            saldos[participante] -= parte + (1 if i < resto else 0)

    return dict(saldos)