import json
from dataclasses import asdict
from datetime import date
from pathlib import Path

from splitex.core.models import Gasto, Grupo, Persona, Tipo


class JsonStore:
    def __init__(self, file_path: str | Path):
        self.file_path = Path(file_path)

    def _leer(self) -> dict:
        if not self.file_path.exists():
            return {"personas": [], "grupos": [], "gastos": []}

        with open(self.file_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _escribir(self, datos: dict) -> None:
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=4)

    def añadir_gasto(self, gasto: Gasto) -> None:
        datos = self._leer()

        gasto_dict = asdict(gasto)
        gasto_dict["fecha"] = gasto.fecha.isoformat()
        datos["gastos"].append(gasto_dict)

        self._escribir(datos)

    def listar_gastos(self, grupo_id: str) -> list[Gasto]:
        gastos = []

        for gasto_dict in self._leer()["gastos"]:
            if gasto_dict["grupo_id"] != grupo_id:
                continue

            gasto_dict["fecha"] = date.fromisoformat(gasto_dict["fecha"])
            gasto_dict["tipo"] = Tipo(gasto_dict["tipo"])
            gastos.append(Gasto(**gasto_dict))

        return gastos

    def borrar_gasto(self, gasto_id: str) -> bool:
        datos = self._leer()
        antes = len(datos["gastos"])
        datos["gastos"] = [g for g in datos["gastos"] if g["id"] != gasto_id]

        if len(datos["gastos"]) == antes:
            return False

        self._escribir(datos)
        return True

    def añadir_persona(self, persona: Persona) -> None:
        datos = self._leer()
        datos["personas"].append(asdict(persona))
        self._escribir(datos)

    def listar_personas(self) -> list[Persona]:
        return [Persona(**persona) for persona in self._leer()["personas"]]

    def añadir_grupo(self, grupo: Grupo) -> None:
        datos = self._leer()
        datos["grupos"].append(asdict(grupo))
        self._escribir(datos)

    def listar_grupos(self) -> list[Grupo]:
        return [Grupo(**grupo) for grupo in self._leer()["grupos"]]

    def añadir_persona_a_grupo(self, grupo_id: str, persona_id: str) -> bool:
        datos = self._leer()

        for grupo in datos["grupos"]:
            if grupo["id"] == grupo_id:
                if persona_id not in grupo["personas"]:
                    grupo["personas"].append(persona_id)
                    self._escribir(datos)
                return True

        return False
