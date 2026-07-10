import requests
from typing import List
from src.domain.entities import Cliente
from src.domain.ports import ClienteRepository
from src.domain.exceptions import ApiCaidaError, DatosNoEncontradosError

class ApiClienteRepository(ClienteRepository):
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip("/")

    def guardar(self, cliente: Cliente) -> Cliente:
        url = f"{self.base_url}/clientes"
        try:
            # Enviar el cliente serializado como JSON (Pydantic model_dump o dict)
            response = requests.post(url, json=cliente.model_dump(), timeout=2.0)
            if response.status_code in (200, 201):
                data = response.json()
                return Cliente(**data)
            else:
                raise ApiCaidaError(f"El servidor API respondió con código {response.status_code}: {response.text}")
        except requests.RequestException as e:
            raise ApiCaidaError(f"Error de conexión con el Servidor Central (API): {e}")

    def obtener_todos(self) -> List[Cliente]:
        url = f"{self.base_url}/clientes"
        try:
            response = requests.get(url, timeout=2.0)
            if response.status_code == 200:
                data = response.json()
                return [Cliente(**item) for item in data]
            else:
                raise ApiCaidaError(f"El servidor API respondió con código {response.status_code}: {response.text}")
        except requests.RequestException as e:
            raise ApiCaidaError(f"Error de conexión con el Servidor Central (API): {e}")

    def obtener_por_id(self, id_cliente: str) -> Cliente:
        url = f"{self.base_url}/clientes/{id_cliente}"
        try:
            response = requests.get(url, timeout=2.0)
            if response.status_code == 200:
                return Cliente(**response.json())
            elif response.status_code == 404:
                raise DatosNoEncontradosError(f"Cliente con ID '{id_cliente}' no encontrado en la API.")
            else:
                raise ApiCaidaError(f"El servidor API respondió con código {response.status_code}")
        except requests.RequestException as e:
            raise ApiCaidaError(f"Error de conexión con el Servidor Central (API): {e}")

    def eliminar(self, id_cliente: str) -> None:
        url = f"{self.base_url}/clientes/{id_cliente}"
        try:
            response = requests.delete(url, timeout=2.0)
            if response.status_code == 200:
                return
            elif response.status_code == 404:
                raise DatosNoEncontradosError(f"Cliente con ID '{id_cliente}' no encontrado para eliminar en la API.")
            else:
                raise ApiCaidaError(f"El servidor API respondió con código {response.status_code}")
        except requests.RequestException as e:
            raise ApiCaidaError(f"Error de conexión con el Servidor Central (API): {e}")
