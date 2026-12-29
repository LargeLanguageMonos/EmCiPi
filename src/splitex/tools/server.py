from datetime import date

from fastmcp import FastMCP

from splitex.core.balances import calcular_saldos, liquidar
from splitex.core.models import Gasto, Grupo, Persona, Tipo
from splitex.tools.utils import (
    buscar_grupo,
    gasto_a_dict,
    grupo_a_dict,
    limpiar_nombres,
    nombres_por_id,
    nuevo_id,
    store,
    validar_gasto,
)

mcp = FastMCP("SplitEx")


@mcp.tool
def crear_grupo(nombre: str, participantes: list[str]) -> dict:
    """Crea un grupo de gastos con las personas indicadas.

    Recibe los nombres de los participantes. Devuelve el id del grupo y el id
    de cada persona, necesarios para las demás herramientas.
    """
    nombre = nombre.strip()
    if nombre == "":
        raise ValueError("El grupo necesita un nombre.")

    ids = {}
    for nombre_persona in limpiar_nombres(participantes):
        persona = Persona(nuevo_id(), nombre_persona)
        store.anadir_persona(persona)
        ids[nombre_persona] = persona.id

    grupo = Grupo(nuevo_id(), nombre, list(ids.values()))
    store.anadir_grupo(grupo)

    return {"grupo_id": grupo.id, "personas": ids}


@mcp.tool
def listar_grupos() -> list[dict]:
    """Lista los grupos existentes, con el id y el nombre de cada persona."""
    nombres = nombres_por_id()

    resultado = []
    for grupo in store.listar_grupos():
        resultado.append(grupo_a_dict(grupo, nombres))

    return resultado


@mcp.tool
def listar_gastos(grupo_id: str) -> list[dict]:
    """Lista los gastos de un grupo. Las cantidades están en céntimos."""
    buscar_grupo(grupo_id)
    nombres = nombres_por_id()

    resultado = []
    for gasto in store.listar_gastos(grupo_id):
        resultado.append(gasto_a_dict(gasto, nombres))

    return resultado


@mcp.tool
def anadir_gasto(grupo_id: str, descripcion: str, cantidad: int, tipo: Tipo,
                 pagador_id: str, participantes: list[str],
                 pesos: dict[str, int] | None = None) -> str:
    """Anade un gasto a un grupo y devuelve su id.

    La cantidad va en céntimos (3000 = 30,00 €). El pagador y los participantes
    son ids de personas del grupo. Si el reparto no es a partes iguales, pesos
    indica la proporción de cada participante, con su id como clave.
    """
    grupo = buscar_grupo(grupo_id)
    validar_gasto(grupo, cantidad, pagador_id, participantes, pesos)

    gasto = Gasto(
        nuevo_id(), descripcion, cantidad, tipo, date.today(),
        grupo_id, pagador_id, participantes, pesos or {},
    )
    store.anadir_gasto(gasto)

    return gasto.id


@mcp.tool
def borrar_gasto(gasto_id: str) -> bool:
    """Borra un gasto por su id. Devuelve True si se borró, False si no existía."""
    return store.borrar_gasto(gasto_id)


@mcp.tool
def consultar_saldos(grupo_id: str) -> dict[str, int]:
    """Saldo de cada persona del grupo, en céntimos.

    Positivo significa que le deben dinero; negativo, que debe.
    """
    buscar_grupo(grupo_id)
    nombres = nombres_por_id()
    saldos = calcular_saldos(store.listar_gastos(grupo_id))

    resultado = {}
    for persona_id, saldo in saldos.items():
        resultado[nombres[persona_id]] = saldo

    return resultado


@mcp.tool
def liquidar_grupo(grupo_id: str) -> list[dict]:
    """Indica quién debe pagar a quién, en céntimos, para saldar el grupo."""
    pagos = liquidar(consultar_saldos(grupo_id))

    resultado = []
    for deudor, acreedor, cantidad in pagos:
        resultado.append({"paga": deudor, "recibe": acreedor, "cantidad": cantidad})

    return resultado


if __name__ == "__main__":
    mcp.run()
