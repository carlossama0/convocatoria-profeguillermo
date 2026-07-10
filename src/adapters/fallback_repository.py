import logging
from typing import List
from src.domain.entities import Cliente
from src.domain.ports import ClienteRepository
from src.domain.exceptions import ApiCaidaError, DatosNoEncontradosError, BaseDatosError

logger = logging.getLogger(__name__)

class FallbackClienteRepository(ClienteRepository):
    """
    Adaptador compuesto que gestiona la lógica de fallback automático.
    Intenta interactuar primero con el API (Servidor Central). Si falla por problemas de
    conexión, redirige la petición a SQLite (Base de datos local) de forma transparente.
    Además, sincroniza los datos cuando la conexión se restablece.
    """
    
    def __init__(self, api_repo: ClienteRepository, sqlite_repo: ClienteRepository):
        self.api_repo = api_repo
        self.sqlite_repo = sqlite_repo
        self._api_online = True

    @property
    def api_online(self) -> bool:
        return self._api_online

    def _sincronizar_local_a_api(self):
        """Intenta enviar todos los datos locales a la API (upsert)."""
        try:
            clientes_locales = self.sqlite_repo.obtener_todos()
            for cliente in clientes_locales:
                self.api_repo.guardar(cliente)
            logger.info("Sincronización local -> API completada con éxito.")
        except ApiCaidaError:
            logger.warning("Fallo al intentar sincronizar datos locales con la API. Sigue sin conexión.")
            raise

    def _verificar_conexion_y_recuperar(self):
        """
        Si la API estaba marcada como caída, intentamos realizar una operación de lectura sencilla
        o sincronización. Si tiene éxito, restablecemos el estado a online.
        """
        if not self._api_online:
            try:
                # Intentamos sincronizar los datos pendientes
                self._sincronizar_local_a_api()
                self._api_online = True
            except ApiCaidaError:
                # Sigue caída, mantenemos offline
                pass

    def guardar(self, cliente: Cliente) -> Cliente:
        # 1. Intentar recuperar conexión si estaba caída
        self._verificar_conexion_y_recuperar()

        if self._api_online:
            try:
                # Guardamos en la API central
                cliente_guardado = self.api_repo.guardar(cliente)
                self._api_online = True
                
                # Sincronizamos con SQLite local para tener respaldo de este nuevo registro
                try:
                    self.sqlite_repo.guardar(cliente_guardado)
                except BaseDatosError as db_err:
                    logger.error(f"No se pudo respaldar en la base de datos local SQLite: {db_err}")
                
                return cliente_guardado
            except ApiCaidaError:
                # Se detecta caída del API en este momento
                self._api_online = False
                logger.warning("Fallo de conexión al guardar. Activando fallback a SQLite.")
                # Procedemos a guardar en SQLite local
                return self.sqlite_repo.guardar(cliente)
        else:
            # Si ya sabemos que está offline, guardamos directo en SQLite
            return self.sqlite_repo.guardar(cliente)

    def obtener_todos(self) -> List[Cliente]:
        # Intentar recuperar conexión si estaba caída
        self._verificar_conexion_y_recuperar()

        if self._api_online:
            try:
                clientes_api = self.api_repo.obtener_todos()
                self._api_online = True
                
                # Sincronizar en lote a SQLite (caché local rápida)
                for cliente in clientes_api:
                    try:
                        self.sqlite_repo.guardar(cliente)
                    except BaseDatosError:
                        pass
                        
                return clientes_api
            except ApiCaidaError:
                self._api_online = False
                logger.warning("Fallo de conexión al obtener todos. Activando fallback a SQLite.")
                return self.sqlite_repo.obtener_todos()
        else:
            return self.sqlite_repo.obtener_todos()

    def obtener_por_id(self, id_cliente: str) -> Cliente:
        # Intentar recuperar conexión si estaba caída
        self._verificar_conexion_y_recuperar()

        if self._api_online:
            try:
                cliente_api = self.api_repo.obtener_por_id(id_cliente)
                self._api_online = True
                
                # Guardamos copia local
                try:
                    self.sqlite_repo.guardar(cliente_api)
                except BaseDatosError:
                    pass
                    
                return cliente_api
            except ApiCaidaError:
                self._api_online = False
                logger.warning(f"Fallo de conexión al obtener cliente {id_cliente}. Activando fallback a SQLite.")
                return self.sqlite_repo.obtener_por_id(id_cliente)
        else:
            return self.sqlite_repo.obtener_por_id(id_cliente)

    def eliminar(self, id_cliente: str) -> None:
        # Intentar recuperar conexión si estaba caída
        self._verificar_conexion_y_recuperar()

        if self._api_online:
            try:
                self.api_repo.eliminar(id_cliente)
                self._api_online = True
                
                # También borramos de SQLite local
                try:
                    self.sqlite_repo.eliminar(id_cliente)
                except DatosNoEncontradosError:
                    pass
            except ApiCaidaError:
                self._api_online = False
                logger.warning(f"Fallo de conexión al eliminar cliente {id_cliente}. Eliminando solo localmente.")
                self.sqlite_repo.eliminar(id_cliente)
        else:
            self.sqlite_repo.eliminar(id_cliente)
