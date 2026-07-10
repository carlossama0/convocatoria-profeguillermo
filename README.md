# 📺 TeleSistema Central: Control de Contratos de Televisión

Este es un sistema para una televisora diseñado para gestionar la información de los clientes que desean contratar servicios de publicidad, patrocinios y cobertura. La aplicación está estructurada bajo los principios de la **Arquitectura Hexagonal (Puertos y Adaptadores)** y cuenta con un **mecanismo de fallback automático y transparente** de API centralizada a una base de datos local SQLite ante problemas de red.

---

## 🏛️ Arquitectura del Sistema

La arquitectura está dividida estrictamente en tres capas para separar las reglas de negocio de los detalles tecnológicos:

```mermaid
graph TD
    %% Definición de Estilos
    classDef domain fill:#a2d2ff,stroke:#003049,stroke-width:2px,color:#003049;
    classDef usecase fill:#ffafcc,stroke:#5c0d2f,stroke-width:2px,color:#5c0d2f;
    classDef adapter fill:#ccff33,stroke:#38b000,stroke-width:2px,color:#1b4301;
    classDef infra fill:#fdf0d5,stroke:#780000,stroke-width:2px,color:#780000;

    subgraph Capa_UI [Capa Externa / Adaptador de Entrada]
        StreamlitApp[App Streamlit: src/ui/app.py]
    end

    subgraph Capa_Casos_Uso [Casos de Uso]
        RegistrarUC[RegistrarClienteUseCase]:::usecase
        ListarUC[ListarClientesUseCase]:::usecase
        EliminarUC[EliminarClienteUseCase]:::usecase
    end

    subgraph Capa_Dominio [Capa de Dominio Pura]
        ClienteEntity[Entidad: Cliente]:::domain
        DomainExceptions[Excepciones del Dominio]:::domain
        RepoPort[Puerto/Interfaz: ClienteRepository]:::domain
    end

    subgraph Capa_Adaptadores_Salida [Adaptadores de Salida]
        FallbackRepo[Adaptador Híbrido: FallbackClienteRepository]:::adapter
        ApiRepo[Adaptador de Red: ApiClienteRepository]:::adapter
        SqliteRepo[Adaptador Local: SqliteClienteRepository]:::adapter
    end

    subgraph Infraestructura_Real [Detalles de Infraestructura]
        CentralAPI[Servidor Central: src/mock_api.py]:::infra
        LocalDB[(Base de Datos: clientes_local.db)]:::infra
    end

    %% Relaciones
    StreamlitApp -->|Llama| RegistrarUC
    StreamlitApp -->|Llama| ListarUC
    StreamlitApp -->|Llama| EliminarUC

    RegistrarUC -->|Usa| ClienteEntity
    RegistrarUC -->|Invoca| RepoPort
    ListarUC -->|Invoca| RepoPort
    EliminarUC -->|Invoca| RepoPort

    FallbackRepo -.->|Implementa| RepoPort
    FallbackRepo -->|1. Intenta consulta primaria| ApiRepo
    FallbackRepo -->|2. Fallback ante ApiCaidaError| SqliteRepo

    ApiRepo -.->|Implementa| RepoPort
    ApiRepo -->|Llamadas HTTP| CentralAPI

    SqliteRepo -.->|Implementa| RepoPort
    SqliteRepo -->|Operaciones SQL| LocalDB
```

### 1. Capa de Dominio (`src/domain/`)
* **`entities.py`**: Contiene la entidad pura `Cliente` implementada usando Pydantic, encargada de la lógica de validación del dominio (formato de correo, presupuestos mayores a cero, nombres no vacíos y servicios permitidos).
* **`exceptions.py`**: Define excepciones explícitas y de semántica rica del negocio como `ApiCaidaError` y `DatosNoEncontradosError`.
* **`ports.py`**: Interfaz abstracta `ClienteRepository` que actúa como puerto y define el contrato de almacenamiento que los adaptadores deben cumplir.

### 2. Capa de Casos de Uso (`src/use_cases/`)
* **`manage_clients.py`**: Orquesta el registro, listado y eliminación de contratos sin conocer cómo ni dónde se guardan (independencia del puerto).

### 3. Capa de Adaptadores (`src/adapters/` / `src/ui/`)
* **`api_repository.py`**: Adaptador de salida que se conecta vía HTTP al servidor de la televisora. Lanza `ApiCaidaError` si la red falla.
* **`sqlite_repository.py`**: Adaptador de salida que usa SQLite localmente en la PC.
* **`fallback_repository.py`**: Adaptador inteligente. Almacena réplicas localmente cuando la API funciona. Si la API se cae, redirige la persistencia a SQLite de manera imperceptible para el usuario. Al reconectarse, sincroniza los cambios pendientes automáticamente hacia el servidor central.
* **`app.py`**: Interfaz gráfica en Streamlit (Adaptador de Entrada) que expone los datos, KPIs e interactividad de forma premium y limpia.

---

## 🔄 Flujo de Fallback Automático

```
[Usuario interactúa] -> [UI Streamlit] -> [Caso de Uso] -> [FallbackClienteRepository]
                                                                    │
                                       ┌────────────────────────────┴────────────────────────────┐
                             (API Online / Caso Exitoso)                               (API Offline / Fallback)
                                       ▼                                                         ▼
                             [ApiClienteRepository]                                   [SqliteClienteRepository]
                             ├─ Envía HTTP a Mock API Server                          └─ Escribe/Lee de clientes_local.db
                             └─ Espejea copia a SQLite local                             (Muestra advertencia en UI: ⚠️)
```

---

## 🛠️ Instrucciones de Instalación y Uso

### 1. Iniciar el Servidor API Central (Simulado)
Para simular el backend de la televisora, inicia el servidor en segundo plano:
```bash
python3 src/mock_api.py
```
Este iniciará en `http://localhost:8000`.

### 2. Iniciar la Interfaz Streamlit
En otra terminal, ejecuta la interfaz gráfica:
```bash
streamlit run src/ui/app.py
```
Se abrirá automáticamente tu navegador web con el dashboard.

### 3. Realizar Prueba del Fallback
1. Con la API levantada, registra un nuevo cliente en la UI. Podrás ver que aparece la etiqueta verde 🟢 **Servidor Central (API) - Conexión Activa**.
2. Detén el servidor de la API (`Ctrl+C` en la terminal de `mock_api.py`).
3. Vuelve a registrar un cliente en la UI de Streamlit o refresca la lista. Verás cómo cambia automáticamente al estado amarillo ⚠️ **Modo Contingencia (SQLite Local) - Desconectado**.
4. La aplicación no fallará: guardará y listará los datos leyendo del archivo local `clientes_local.db`.
5. Vuelve a levantar la API (`python3 src/mock_api.py`). Al hacer cualquier acción o guardar un nuevo cliente en la app, esta sincronizará todos los registros hechos sin conexión y regresará automáticamente al estado verde 🟢.