from datetime import date

from splitex.core.models import Gasto, Grupo, Persona, Tipo
from splitex.storage.json_store import JsonStore


def crear_gasto(gasto_id="g1", grupo_id="piso"):
    return Gasto(gasto_id, "Cena", 3000, Tipo.COMIDA,
                 date(2026, 12, 26), grupo_id, "ana", ["ana", "luis"],
                 {"ana": 2, "luis": 1})


def test_sin_fichero_no_hay_gastos(tmp_path):
    store = JsonStore(tmp_path / "datos.json")

    assert store.listar_gastos("piso") == []


def test_crea_la_carpeta_al_guardar(tmp_path):
    ruta = tmp_path / "data" / "datos.json"

    JsonStore(ruta).añadir_gasto(crear_gasto())

    assert ruta.exists()


def test_el_gasto_se_lee_igual_que_se_guardo(tmp_path):
    ruta = tmp_path / "datos.json"
    gasto = crear_gasto()

    JsonStore(ruta).añadir_gasto(gasto)

    assert JsonStore(ruta).listar_gastos("piso") == [gasto]


def test_listar_solo_los_gastos_del_grupo(tmp_path):
    store = JsonStore(tmp_path / "datos.json")
    del_piso = crear_gasto("g1", "piso")
    del_viaje = crear_gasto("g2", "viaje")

    store.añadir_gasto(del_piso)
    store.añadir_gasto(del_viaje)

    assert store.listar_gastos("piso") == [del_piso]
    assert store.listar_gastos("viaje") == [del_viaje]


def test_borrar_gasto(tmp_path):
    store = JsonStore(tmp_path / "datos.json")
    primero = crear_gasto("g1")
    segundo = crear_gasto("g2")
    store.añadir_gasto(primero)
    store.añadir_gasto(segundo)

    assert store.borrar_gasto("g1") is True
    assert store.listar_gastos("piso") == [segundo]


def test_borrar_gasto_que_no_existe(tmp_path):
    store = JsonStore(tmp_path / "datos.json")

    assert store.borrar_gasto("no-existe") is False

def test_guardar_personas_y_grupos(tmp_path):
    store = JsonStore(tmp_path / "datos.json")
    ana = Persona("ana", "Ana")
    piso = Grupo("piso", "Piso", ["ana"])

    store.añadir_persona(ana)
    store.añadir_grupo(piso)

    assert store.listar_personas() == [ana]
    assert store.listar_grupos() == [piso]