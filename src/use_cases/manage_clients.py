from typing import List, Optional
from datetime import datetime
import uuid
from src.domain.entities import Cliente
from src.domain.ports import ClienteRepository

class RegistrarClienteUseCase:
    def __init__(self, repo: ClienteRepository):
        self.repo = repo

    def ejecutar(self, nombre: str, email: str, telefono: str, servicio: str, presupuesto: float, empresa: Optional[str] = None, notas: Optional[str] = None) -> Cliente:
        # Generar un ID único y la fecha de registro antes de guardar
        cliente_id = str(uuid.uuid4())
        fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # El constructor de Pydantic ejecutará automáticamente las validaciones definidas en entities.py
        nuevo_cliente = Cliente(
            id=cliente_id,
            nombre=nombre,
            empresa=empresa,
            email=email,
            telefono=telefono,
            servicio=servicio,
            presupuesto=presupuesto,
            notas=notas,
            estado="Pendiente",
            fecha_registro=fecha_actual
        )
        
        return self.repo.guardar(nuevo_cliente)


class ListarClientesUseCase:
    def __init__(self, repo: ClienteRepository):
        self.repo = repo

    def ejecutar(self) -> List[Cliente]:
        return self.repo.obtener_todos()


class ObtenerClienteUseCase:
    def __init__(self, repo: ClienteRepository):
        self.repo = repo

    def ejecutar(self, id_cliente: str) -> Cliente:
        return self.repo.obtener_por_id(id_cliente)


class EliminarClienteUseCase:
    def __init__(self, repo: ClienteRepository):
        self.repo = repo

    def ejecutar(self, id_cliente: str) -> None:
        self.repo.eliminar(id_cliente)
