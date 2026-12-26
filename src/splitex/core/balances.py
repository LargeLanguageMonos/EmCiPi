from collections import defaultdict

from splitex.core.models import Gasto


def calcular_saldos(gastos: list[Gasto]) -> dict[str, int]:
    """Saldo de cada persona en céntimos. Positivo: le deben. Negativo: debe."""
    saldos = defaultdict(int)

    for gasto in gastos:
        saldos[gasto.pagador_id] += gasto.cantidad

        suma_pesos = 0
        for persona in gasto.participantes:
            suma_pesos += gasto.pesos.get(persona, 1)

        resto = gasto.cantidad
        for persona in gasto.participantes:
            parte = gasto.cantidad * gasto.pesos.get(persona, 1) // suma_pesos
            saldos[persona] -= parte
            resto -= parte

        for persona in gasto.participantes[:resto]:
            saldos[persona] -= 1

    return dict(saldos)


def liquidar(saldos: dict[str, int]) -> list[tuple[str, str, int]]:
    """Pagos (quién paga, quién recibe, céntimos) que dejan los saldos a cero."""
    pendientes = dict(saldos)
    pagos = []

    while any(pendientes.values()):
        deudor = min(pendientes, key=pendientes.get)
        acreedor = max(pendientes, key=pendientes.get)
        cantidad = min(-pendientes[deudor], pendientes[acreedor])

        pagos.append((deudor, acreedor, cantidad))
        pendientes[deudor] += cantidad
        pendientes[acreedor] -= cantidad

    return pagos
