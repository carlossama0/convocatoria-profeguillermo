import sqlite3
from typing import List
from src.domain.entities import Cliente
from src.domain.ports import ClienteRepository
from src.domain.exceptions import BaseDatosError, DatosNoEncontradosError

class SqliteClienteRepository(ClienteRepository):
    def __init__(self, db_path: str = "clientes_local.db"):
        self.db_path = db_path
        self._inicializar_db()

    def _inicializar_db(self):
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS clientes (
                        id TEXT PRIMARY KEY,
                        nombre TEXT NOT NULL,
                        empresa TEXT,
                        email TEXT NOT NULL,
                        telefono TEXT NOT NULL,
                        servicio TEXT NOT NULL,
                        presupuesto REAL NOT NULL,
                        notas TEXT,
                        estado TEXT NOT NULL,
                        fecha_registro TEXT NOT NULL
                    )
                """)
                conn.commit()
        except sqlite3.Error as e:
            raise BaseDatosError(f"No se pudo inicializar la base de datos SQLite: {e}")

    def guardar(self, cliente: Cliente) -> Cliente:
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO clientes (id, nombre, empresa, email, telefono, servicio, presupuesto, notas, estado, fecha_registro)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        nombre=excluded.nombre,
                        empresa=excluded.empresa,
                        email=excluded.email,
                        telefono=excluded.telefono,
                        servicio=excluded.servicio,
                        presupuesto=excluded.presupuesto,
                        notas=excluded.notas,
                        estado=excluded.estado,
                        fecha_registro=excluded.fecha_registro
                """, (
                    cliente.id,
                    cliente.nombre,
                    cliente.empresa,
                    cliente.email,
                    cliente.telefono,
                    cliente.servicio,
                    cliente.presupuesto,
                    cliente.notas,
                    cliente.estado,
                    cliente.fecha_registro
                ))
                conn.commit()
            return cliente
        except sqlite3.Error as e:
            raise BaseDatosError(f"Error al guardar cliente en SQLite: {e}")

    def obtener_todos(self) -> List[Cliente]:
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM clientes ORDER BY fecha_registro DESC")
                rows = cursor.fetchall()
                
                clientes = []
                for row in rows:
                    clientes.append(Cliente(
                        id=row["id"],
                        nombre=row["nombre"],
                        empresa=row["empresa"],
                        email=row["email"],
                        telefono=row["telefono"],
                        servicio=row["servicio"],
                        presupuesto=row["presupuesto"],
                        notas=row["notas"],
                        estado=row["estado"],
                        fecha_registro=row["fecha_registro"]
                    ))
                return clientes
        except sqlite3.Error as e:
            raise BaseDatosError(f"Error al obtener clientes desde SQLite: {e}")

    def obtener_por_id(self, id_cliente: str) -> Cliente:
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM clientes WHERE id = ?", (id_cliente,))
                row = cursor.fetchone()
                
                if not row:
                    raise DatosNoEncontradosError(f"Cliente con ID '{id_cliente}' no encontrado en SQLite.")
                
                return Cliente(
                    id=row["id"],
                    nombre=row["nombre"],
                    empresa=row["empresa"],
                    email=row["email"],
                    telefono=row["telefono"],
                    servicio=row["servicio"],
                    presupuesto=row["presupuesto"],
                    notas=row["notas"],
                    estado=row["estado"],
                    fecha_registro=row["fecha_registro"]
                )
        except sqlite3.Error as e:
            raise BaseDatosError(f"Error al buscar cliente en SQLite: {e}")

    def eliminar(self, id_cliente: str) -> None:
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT id FROM clientes WHERE id = ?", (id_cliente,))
                if not cursor.fetchone():
                    raise DatosNoEncontradosError(f"Cliente con ID '{id_cliente}' no encontrado para eliminar.")
                
                cursor.execute("DELETE FROM clientes WHERE id = ?", (id_cliente,))
                conn.commit()
        except sqlite3.Error as e:
            if not isinstance(e, DatosNoEncontradosError):
                raise BaseDatosError(f"Error al eliminar cliente de SQLite: {e}")
            raise e
