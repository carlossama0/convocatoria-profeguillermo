from abc import ABC, abstractmethod
from typing import List
from src.domain.entities import Cliente

class ClienteRepository(ABC):
    """
    Puerto (Interfaz) que define cómo interactuar con el almacenamiento de clientes.
    """
    
    @abstractmethod
    def guardar(self, cliente: Cliente) -> Cliente:
        """Guarda un cliente en el almacenamiento. Si ya existe, lo actualiza."""
        pass
        
    @abstractmethod
    def obtener_todos(self) -> List[Cliente]:
        """Recupera la lista de todos los clientes registrados."""
        pass
        
    @abstractmethod
    def obtener_por_id(self, id_cliente: str) -> Cliente:
        """Recupera un cliente específico por su ID. Lanza DatosNoEncontradosError si no existe."""
        pass

    @abstractmethod
    def eliminar(self, id_cliente: str) -> None:
        """Elimina un cliente específico por su ID. Lanza DatosNoEncontradosError si no existe."""
        pass
