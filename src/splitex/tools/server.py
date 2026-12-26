from datetime import date
from uuid import uuid4

from fastmcp import FastMCP

from splitex.config import RUTA_DATOS
from splitex.core.balances import calcular_saldos, liquidar
from splitex.core.models import Gasto, Grupo, Persona, Tipo
from splitex.storage.json_store import JsonStore

mcp = FastMCP("SplitEx")
store = JsonStore(RUTA_DATOS)


def nuevo_id() -> str:
    return uuid4().hex[:8]


def nombres_por_id() -> dict[str, str]:
    nombres = {}
    for persona in store.listar_personas():
        nombres[persona.id] = persona.nombre
    return nombres


def buscar_grupo(grupo_id: str) -> Grupo:
    for grupo in store.listar_grupos():
        if grupo.id == grupo_id:
            return grupo
    raise ValueError("El grupo no existe.")


@mcp.tool
def crear_grupo(nombre: str, participantes: list[str]) -> dict:
    """Crea un grupo de gastos con las personas indicadas.

    Recibe los nombres de los participantes. Devuelve el id del grupo y el id
    de cada persona, necesarios para las demás herramientas.
    """
    nombre = nombre.strip()
    if nombre == "":
        raise ValueError("El grupo necesita un nombre.")
    if len(participantes) == 0:
        raise ValueError("El grupo necesita al menos un participante.")

    nombres = []
    en_minusculas = []
    for participante in participantes:
        participante = participante.strip()
        if participante == "":
            raise ValueError("Hay un nombre vacío.")
        if participante.lower() in en_minusculas:
            raise ValueError("Hay nombres repetidos en el grupo.")
        nombres.append(participante)
        en_minusculas.append(participante.lower())

    ids = {}
    for nombre_persona in nombres:
        persona = Persona(nuevo_id(), nombre_persona)
        store.añadir_persona(persona)
        ids[nombre_persona] = persona.id

    grupo = Grupo(nuevo_id(), nombre, list(ids.values()))
    store.añadir_grupo(grupo)

    return {"grupo_id": grupo.id, "personas": ids}


@mcp.tool
def listar_grupos() -> list[dict]:
    """Lista los grupos existentes, con el id y el nombre de cada persona."""
    nombres = nombres_por_id()

    resultado = []
    for grupo in store.listar_grupos():
        personas = {}
        for persona_id in grupo.personas:
            personas[persona_id] = nombres[persona_id]

        resultado.append({
            "grupo_id": grupo.id,
            "nombre": grupo.nombre,
            "personas": personas,
        })

    return resultado


@mcp.tool
def listar_gastos(grupo_id: str) -> list[dict]:
    """Lista los gastos de un grupo. Las cantidades están en céntimos."""
    buscar_grupo(grupo_id)
    nombres = nombres_por_id()

    resultado = []
    for gasto in store.listar_gastos(grupo_id):
        participantes = {}
        for persona_id in gasto.participantes:
            participantes[persona_id] = nombres[persona_id]

        resultado.append({
            "id": gasto.id,
            "descripcion": gasto.descripcion,
            "cantidad": gasto.cantidad,
            "tipo": gasto.tipo.value,
            "fecha": gasto.fecha.isoformat(),
            "pagador_id": gasto.pagador_id,
            "pagador": nombres[gasto.pagador_id],
            "participantes": participantes,
            "pesos": gasto.pesos,
        })

    return resultado


@mcp.tool
def añadir_gasto(grupo_id: str, descripcion: str, cantidad: int, tipo: Tipo,
                 pagador_id: str, participantes: list[str],
                 pesos: dict[str, int] | None = None) -> str:
    """Añade un gasto a un grupo y devuelve su id.

    La cantidad va en céntimos (3000 = 30,00 €). El pagador y los participantes
    son ids de personas del grupo. Si el reparto no es a partes iguales, pesos
    indica la proporción de cada participante, con su id como clave.
    """
    grupo = buscar_grupo(grupo_id)

    if cantidad <= 0:
        raise ValueError("La cantidad debe ser mayor que 0.")
    if pagador_id not in grupo.personas:
        raise ValueError("El pagador no pertenece al grupo.")
    if len(participantes) == 0:
        raise ValueError("Debe haber al menos un participante.")

    vistos = []
    for persona_id in participantes:
        if persona_id not in grupo.personas:
            raise ValueError("Algún participante no pertenece al grupo.")
        if persona_id in vistos:
            raise ValueError("Hay participantes repetidos.")
        vistos.append(persona_id)

    if pesos is None:
        pesos = {}
    else:
        for persona_id in participantes:
            if pesos.get(persona_id, 0) <= 0:
                raise ValueError("Falta un peso o no es mayor que 0.")

    gasto = Gasto(
        nuevo_id(), descripcion, cantidad, tipo, date.today(),
        grupo_id, pagador_id, participantes, pesos,
    )
    store.añadir_gasto(gasto)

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
