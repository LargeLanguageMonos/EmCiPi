from enum import Enum
from dataclasses import dataclass, field
from datetime import date
    
class Tipo(str, Enum):
    COMIDA = "comida"
    ALQUILER = "alquiler"
    FACTURA = "factura"
    OCIO = "ocio"
    TRANSPORTE = "transporte"
    OTROS = "otros"

@dataclass
class Persona:
    id: str
    nombre: str

@dataclass
class Grupo:
    id: str
    nombre: str
    personas: list[str]

@dataclass
class Gasto:
    id: str
    descripcion: str
    cantidad: int
    tipo: Tipo
    fecha: date
    grupo_id: str
    pagador_id: str
    participantes: list[str]
    pesos: dict[str, int] = field(default_factory=dict)