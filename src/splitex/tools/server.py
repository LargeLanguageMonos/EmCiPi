from uuid import uuid4

from fastmcp import FastMCP

from splitex.config import RUTA_DATOS
from splitex.core.models import Grupo, Persona
from splitex.storage.json_store import JsonStore

mcp = FastMCP("SplitEx")
store = JsonStore(RUTA_DATOS)


def nuevo_id() -> str:
    return uuid4().hex[:8]


@mcp.tool
def crear_grupo(nombre: str, participantes: list[str]) -> dict:
    """Crea un grupo de gastos con las personas indicadas.

    Recibe los nombres de los participantes. Devuelve el id del grupo y el id
    de cada persona, necesarios para las demás herramientas.
    """
    nombre = nombre.strip()
    nombres = [n.strip() for n in participantes if n.strip()]

    if not nombre:
        raise ValueError("El grupo necesita un nombre.")
    if not nombres:
        raise ValueError("El grupo necesita al menos un participante.")
    if len({n.lower() for n in nombres}) != len(nombres):
        raise ValueError("Hay nombres repetidos en el grupo.")

    ids = {}
    for nombre_persona in nombres:
        persona = Persona(nuevo_id(), nombre_persona)
        store.añadir_persona(persona)
        ids[nombre_persona] = persona.id

    grupo = Grupo(nuevo_id(), nombre, list(ids.values()))
    store.añadir_grupo(grupo)

    return {"grupo_id": grupo.id, "personas": ids}


if __name__ == "__main__":
    mcp.run()