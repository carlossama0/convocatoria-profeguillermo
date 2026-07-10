class DomainError(Exception):
    """Clase base para todas las excepciones del dominio."""
    pass

class ClienteInvalidoError(DomainError):
    """Se lanza cuando los datos de un cliente no son válidos."""
    pass

class ApiCaidaError(DomainError):
    """Se lanza cuando no se puede establecer comunicación con el servidor central/API."""
    pass

class DatosNoEncontradosError(DomainError):
    """Se lanza cuando no se encuentra un registro en el repositorio."""
    pass

class BaseDatosError(DomainError):
    """Se lanza cuando hay un error persistiendo o leyendo de la base de datos local SQLite."""
    pass
