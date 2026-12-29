from uuid import uuid4

from splitex.config import RUTA_DATOS
from splitex.core.models import Gasto, Grupo
from splitex.storage.json_store import JsonStore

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


def limpiar_nombres(participantes: list[str]) -> list[str]:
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

    return nombres


def validar_gasto(grupo: Grupo, cantidad: int, pagador_id: str,
                  participantes: list[str], pesos: dict[str, int] | None):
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

    if pesos is not None:
        for persona_id in participantes:
            if pesos.get(persona_id, 0) <= 0:
                raise ValueError("Falta un peso o no es mayor que 0.")


def grupo_a_dict(grupo: Grupo, nombres: dict[str, str]) -> dict:
    personas = {}
    for persona_id in grupo.personas:
        personas[persona_id] = nombres[persona_id]

    return {
        "grupo_id": grupo.id,
        "nombre": grupo.nombre,
        "personas": personas,
    }


def gasto_a_dict(gasto: Gasto, nombres: dict[str, str]) -> dict:
    participantes = {}
    for persona_id in gasto.participantes:
        participantes[persona_id] = nombres[persona_id]

    return {
        "id": gasto.id,
        "descripcion": gasto.descripcion,
        "cantidad": gasto.cantidad,
        "tipo": gasto.tipo.value,
        "fecha": gasto.fecha.isoformat(),
        "pagador_id": gasto.pagador_id,
        "pagador": nombres[gasto.pagador_id],
        "participantes": participantes,
        "pesos": gasto.pesos,
    }
