import re
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator
from src.domain.exceptions import ClienteInvalidoError

class Cliente(BaseModel):
    id: Optional[str] = None
    nombre: str = Field(..., min_length=2)
    empresa: Optional[str] = None
    email: str
    telefono: str
    servicio: str
    presupuesto: float
    notas: Optional[str] = None
    estado: str = "Pendiente"
    fecha_registro: Optional[str] = None

    @field_validator("email")
    @classmethod
    def validar_email(cls, v: str) -> str:
        v = v.strip()
        patron = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        if not re.match(patron, v):
            raise ClienteInvalidoError(f"El correo electrónico '{v}' no tiene un formato válido.")
        return v

    @field_validator("nombre")
    @classmethod
    def validar_nombre(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 2:
            raise ClienteInvalidoError("El nombre del cliente debe tener al menos 2 caracteres.")
        return v

    @field_validator("presupuesto")
    @classmethod
    def validar_presupuesto(cls, v: float) -> float:
        if v <= 0:
            raise ClienteInvalidoError("El presupuesto debe ser mayor a cero.")
        return v

    @field_validator("servicio")
    @classmethod
    def validar_servicio(cls, v: str) -> str:
        servicios_validos = [
            "Publicidad Primetime",
            "Patrocinio de Noticiero",
            "Producción de Spot",
            "Cobertura de Evento",
            "Menciones en Vivo"
        ]
        if v not in servicios_validos:
            raise ClienteInvalidoError(
                f"El servicio '{v}' no es válido. Servicios permitidos: {', '.join(servicios_validos)}"
            )
        return v

    @field_validator("estado")
    @classmethod
    def validar_estado(cls, v: str) -> str:
        estados_validos = ["Pendiente", "Bajo Revisión", "Aprobado", "Rechazado"]
        if v not in estados_validos:
            raise ClienteInvalidoError(
                f"El estado '{v}' no es válido. Estados permitidos: {', '.join(estados_validos)}"
            )
        return v
