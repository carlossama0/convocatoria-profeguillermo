from src.adapters.api_repository import ApiClienteRepository
from src.adapters.sqlite_repository import SqliteClienteRepository
from src.adapters.fallback_repository import FallbackClienteRepository
from src.use_cases.manage_clients import (
    RegistrarClienteUseCase,
    ListarClientesUseCase,
    ObtenerClienteUseCase,
    EliminarClienteUseCase,
)

class AppContainer:
    """
    Contenedor de Inyección de Dependencias (Composition Root).
    Aquí se instancian los adaptadores de salida y se inyectan en los casos de uso.
    El dominio no conoce a los adaptadores, solo conoce el puerto (ClienteRepository).
    """
    def __init__(self, api_url: str = "http://localhost:8000", db_path: str = "clientes_local.db"):
        # 1. Crear adaptadores de infraestructura
        self.api_repo = ApiClienteRepository(base_url=api_url)
        self.sqlite_repo = SqliteClienteRepository(db_path=db_path)
        
        # 2. Componer el repositorio de Fallback que une ambos adaptadores
        self.fallback_repo = FallbackClienteRepository(
            api_repo=self.api_repo,
            sqlite_repo=self.sqlite_repo
        )
        
        # 3. Crear casos de uso inyectando el adaptador como dependencia (Polimorfismo del puerto)
        self.registrar_cliente_use_case = RegistrarClienteUseCase(repo=self.fallback_repo)
        self.listar_clientes_use_case = ListarClientesUseCase(repo=self.fallback_repo)
        self.obtener_cliente_use_case = ObtenerClienteUseCase(repo=self.fallback_repo)
        self.eliminar_cliente_use_case = EliminarClienteUseCase(repo=self.fallback_repo)

def bootstrap(api_url: str = "http://localhost:8000", db_path: str = "clientes_local.db") -> AppContainer:
    """Fábrica para componer dependencias."""
    return AppContainer(api_url=api_url, db_path=db_path)
